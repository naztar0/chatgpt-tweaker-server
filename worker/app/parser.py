import logging
import re
import time
import json
import curl_cffi

from typing import List, Set
from html.parser import HTMLParser
from app.patches import scripts_patches
from app.utils import fetch_script, send_notification_via_telegram
from app.types import Link, ParserError, Config, ScriptConfig
from app.config import TARGET_URL, SCRIPTS_TTL


class HtmlPreloadLinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_head = False
        self.matches: Set[Link] = set()

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag == 'head':
            self.in_head = True
            return
        if not self.in_head or tag != 'link':
            return

        attr = {k.lower(): (v or '') for k, v in attrs}
        rel_tokens = attr.get('rel', '').lower().split()

        if 'modulepreload' not in rel_tokens:
            return

        href = attr.get('href', '')
        if href.startswith('/'):
            href = TARGET_URL + href

        try:
            self.matches.add(Link.model_validate({'href': href}))
        except Exception as e:
            logging.error(f'Error parsing html link: {e}')

    def handle_endtag(self, tag):
        if tag.lower() == 'head':
            self.in_head = False


def parse_link_http_header(header: str) -> Set[Link]:
    links = set()
    for part in header.split(','):
        part = part.strip()
        if not part.startswith('<'):
            continue

        url, *params = part.split(';')
        href = url.strip('<> ').strip()

        if href.startswith('/'):
            href = TARGET_URL + href

        param_dict = {}
        for p in params:
            p = p.strip()
            if '=' in p:
                k, v = p.split('=', 1)
                param_dict[k.strip().lower()] = v.strip('"').strip("'")
            else:
                param_dict[p.lower()] = True

        as_type = param_dict.pop('as', None)

        try:
            if as_type == 'script':
                links.add(Link.model_validate({'href': href}))
        except Exception as e:
            logging.error(f'Error parsing link header: {e}')

    return links


def parse_manifest(manifest_link: Link) -> Set[Link]:
    links = set()

    manifest_raw = fetch_script(str(manifest_link.href))
    manifest = json.loads(manifest_raw.text.split('=', 1)[1].strip('; '))
    imports = manifest['routes']['routes/_conversation']['imports']

    for href in imports:
        if href.startswith('/'):
            href = TARGET_URL + href
        links.add(Link.model_validate({'href': href}))

    return links


def check_script(contents: str) -> List[int]:
    success = []
    for i, patch in enumerate(scripts_patches, 1):
        if re.search(patch, contents):
            success.append(i)
            logging.debug(f'Matched patch #{i}')

    if len(success) > 0:
        logging.error(f'Matched {len(success)}/{len(scripts_patches)} patches')

    return success


def check_scripts(links: Set[Link]) -> tuple[List[ScriptConfig], set[int]]:
    scripts_config: List[ScriptConfig] = []
    all_matches = set()

    for link in links:
        contents = fetch_script(str(link.href))
        matches = check_script(contents.text)
        if len(matches):
            all_matches.update(matches)
            scripts_config.append(ScriptConfig(
                url=link.href,
                lastSeen=int(time.time())
            ))
            if len(all_matches) == len(scripts_patches):
                break

    if len(scripts_config) == 0:
        raise ParserError('No valid script found')

    return scripts_config, all_matches


def unite_configs(old_config: Config, new_config: Config) -> Config:
    if not old_config.ok:
        return new_config

    new_config_script_urls = {script.url for script in new_config.scripts_config}

    for old_script in old_config.scripts_config:
        if old_script.url not in new_config_script_urls and old_script.last_seen > time.time() - SCRIPTS_TTL:
            logging.info(f'Adding {old_script.url}')
            new_config.scripts_config.append(old_script)

    new_config.ok = len(new_config.scripts_config) != 0

    if new_config.ok and new_config.scripts_count == 0:
        new_config.scripts_count = old_config.scripts_count

    return new_config


class Parser:
    def __init__(self):
        self.url = TARGET_URL
        self.response: curl_cffi.Response | None = None
        self.links: Set[Link] = set()

    def get_link_header(self) -> str:
        link_header = self.response.headers.get('link')

        if not link_header:
            raise ParserError('No link header in response')

        return link_header

    def update_scripts_config(self) -> tuple[List[ScriptConfig], set[int]]:
        self.response = fetch_script(self.url)
        logging.debug(f'Response from script: {self.response}')

        http_header = self.get_link_header()
        logging.debug(f'Header from script: {http_header}')

        self.links = parse_link_http_header(http_header)
        logging.debug(f'Links found in header: {len(self.links)}')

        html_paser = HtmlPreloadLinkParser()
        html_paser.feed(self.response.text)
        html_paser.close()
        self.links.update(html_paser.matches)
        logging.debug(f'Links found in html: {len(html_paser.matches)}')

        manifest_link = next(x for x in self.links if 'manifest' in x.href.path)
        manifest_links = parse_manifest(manifest_link)
        self.links.update(manifest_links)
        logging.debug(f'Links found in manifest: {len(manifest_links)}')

        if not self.links:
            raise ParserError('No valid link header found')

        scripts_config, matches = check_scripts(self.links)
        logging.debug(f'Valid scripts found: {len(scripts_config)}')

        return scripts_config, matches

    def update_config(self, old_config: Config) -> Config:
        try:
            scripts_config, matches = self.update_scripts_config()
            new_config = Config(
                ok=True,
                remoteMatches=sorted(list(matches)),
                scriptsConfig=scripts_config,
                scriptsCount=len(scripts_config)
            )
        except ParserError as e:
            logging.error(e)
            send_notification_via_telegram(str(e))
            new_config = Config(ok=False, scriptsCount=0, remoteMatches=[])

        return unite_configs(old_config, new_config)
