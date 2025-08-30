import logging
import curl_cffi
from app import config
from app.types import ParserError


def fetch_script(url: str) -> curl_cffi.Response:
    logging.debug(f'Fetching script: {url}')
    res = curl_cffi.get(url, impersonate='chrome')

    if res.status_code != 200:
        raise ParserError(f'Error fetching script, [{res.status_code}] [{url}]')

    return res


def send_notification_via_telegram(text: str):
    res = curl_cffi.post(
        f'https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage',
        json={
            'chat_id': config.TELEGRAM_CHAT_ID,
            'message_thread_id': config.TELEGRAM_MESSAGE_THREAD_ID,
            'text': text,
            'link_preview_options': { 'is_disabled': True },
        }
    )
    if res.status_code != 200:
        logging.error(f'Error sending notification, [{res.text}]')
