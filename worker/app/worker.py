import logging
from time import sleep
from app.services import redis
from app.parser import Parser
from app.config import UPDATE_INTERVAL
from app.types import Config


def process_data(config_str: str = None) -> str:
    parser = Parser()
    config = Config.model_validate_json(config_str) if config_str else Config(ok=False, scriptsCount=0, remoteMatches=[])
    config_update = parser.update_config(config)

    return config_update.model_dump_json(by_alias=True)


def start_worker():
    logging.debug('Starting worker process')

    while True:
        last_config = redis.get('config:data')

        logging.debug('Starting processing data')
        new_config = process_data(last_config)
        logging.debug(new_config)

        redis.set('config:data', new_config)

        sleep(UPDATE_INTERVAL)
