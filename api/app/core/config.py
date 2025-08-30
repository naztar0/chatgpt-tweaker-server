from dotenv import dotenv_values

_truthy = ('true', '1', 't', 'y', 'yes')
_values = dotenv_values()


DEBUG = _values['DEBUG'].lower() in _truthy
