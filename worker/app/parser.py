import logging
import re
import time
import curl_cffi

from app.patches import scripts_patches
from app.utils import fetch_script, send_notification_via_telegram
from app.types import List, Link, ParserError, Config, ScriptConfig
from app.config import TARGET_URL, SCRIPTS_TTL


def parse_link_header(header: str) -> List[Link]:
    links = []
    for part in header.split(','):
        part = part.strip()
        if not part.startswith('<'):
            continue

        url, *params = part.split(';')
        href = url.strip('<> ').strip()

        param_dict = {}
        for p in params:
            p = p.strip()
            if '=' in p:
                k, v = p.split('=', 1)
                param_dict[k.strip().lower()] = v.strip('"').strip("'")
            else:
                param_dict[p.lower()] = True

        rel = param_dict.pop('rel', '').split() if 'rel' in param_dict else []
        as_type = param_dict.pop('as', None)
        crossorigin = param_dict.pop('crossorigin', None)

        try:
            links.append(Link.model_validate({
                'href': href,
                'rel': rel,
                'as': as_type,
                'crossorigin': crossorigin,
                'params': param_dict,
            }))
        except Exception as e:
            logging.error(f'Error parsing link header: {e}')

    if not links:
        raise ParserError('No valid link header found')

    return links


def check_script(contents: str) -> tuple[str | None, int]:
    for script_alias, script_patches in scripts_patches.items():
        success = 0
        for i, patch in enumerate(script_patches, 1):
            if re.search(patch, contents):
                success += 1
                logging.debug(f'Script {script_alias} applied patch #{i}')
        if success == 0:
            continue
        if success == len(script_patches):
            return script_alias, success

        logging.error(f'Script {script_alias} matched {success}/{len(script_patches)} patches')

        return script_alias, success

    return None, 0


def check_scripts(links: List[Link]) -> List[ScriptConfig]:
    scripts_config: List[ScriptConfig] = []
    total_patches = sum(len(v) for v in scripts_patches.values())
    total_matches = 0

    for link in links:
        if link.as_type != 'script':
            continue
        contents = fetch_script(str(link.href))
        alias, matches = check_script(contents.text)
        if alias is not None:
            total_matches += matches
            scripts_config.append(ScriptConfig(
                url=link.href,
                alias=alias,
                lastSeen=int(time.time())
            ))
            if total_matches == total_patches:
                break

    if len(scripts_config) == 0:
        raise ParserError('No valid script found')

    return scripts_config


def unite_configs(old_config: Config, new_config: Config) -> Config:
    if not old_config.ok:
        return new_config

    new_config_script_urls = {script.url for script in new_config.scripts_config}

    for script in old_config.scripts_config:
        if script.url not in new_config_script_urls and script.last_seen > time.time() - SCRIPTS_TTL:
            logging.info(f'Adding {script.alias}: {script.url}')
            new_config.scripts_config.append(script)

    new_config.ok = len(new_config.scripts_config) != 0

    return new_config


class Parser:
    def __init__(self):
        self.url = TARGET_URL
        self.response: curl_cffi.Response | None = None
        self.links: List[Link] = []

    def get_link_header(self) -> str:
        link_header = self.response.headers.get('link')

        if not link_header:
            raise ParserError('No link header in response')

        return link_header

    def update_scripts_config(self) -> List[ScriptConfig]:
        self.response = fetch_script(self.url)
        logging.debug(f'Response from script: {self.response}')

        header = self.get_link_header()
        logging.debug(f'Header from script: {header}')

        self.links = parse_link_header(header)
        logging.debug(f'Links found: {len(self.links)}')

        scripts_config = check_scripts(self.links)
        logging.debug(f'Valid scripts found: {len(scripts_config)}')

        return scripts_config

    def update_config(self, old_config: Config) -> Config:
        try:
            new_config = Config(ok=True, scriptsConfig=self.update_scripts_config())
        except ParserError as e:
            logging.error(e)
            send_notification_via_telegram(str(e))
            new_config = Config(ok=False)

        return unite_configs(old_config, new_config)
