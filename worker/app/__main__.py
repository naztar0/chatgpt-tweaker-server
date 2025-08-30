import logging

from app.config import DEBUG
from app.worker import start_worker


logging.basicConfig(level=logging.DEBUG if DEBUG else logging.ERROR)


if __name__ == '__main__':
    start_worker()
