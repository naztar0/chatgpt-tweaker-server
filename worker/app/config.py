from dotenv import dotenv_values

_truthy = ('true', '1', 't', 'y', 'yes')
_values = dotenv_values()


DEBUG = _values['DEBUG'].lower() in _truthy

TARGET_URL = _values['TARGET_URL']
UPDATE_INTERVAL = int(_values['UPDATE_INTERVAL'])
SCRIPTS_TTL = int(_values['SCRIPTS_TTL'])
TELEGRAM_BOT_TOKEN = _values['TELEGRAM_BOT_TOKEN']
TELEGRAM_CHAT_ID = int(_values['TELEGRAM_CHAT_ID'])
TELEGRAM_MESSAGE_THREAD_ID = int(_values['TELEGRAM_MESSAGE_THREAD_ID'])
