import logging
import sys
from logging.handlers import RotatingFileHandler

from config.config import LOG_DIR, LOG_FILE, LOG_LEVEL

LOG_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("api_test")

if not logger.handlers:
    logger.setLevel(LOG_LEVEL)
    logger.propagate = False

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-5s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    logger.addHandler(console)

    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=2 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)