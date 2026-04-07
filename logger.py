"""
logger.py
---------
Centralised logging configuration for the automation framework.
Each module can import `get_logger(__name__)` for consistent,
timestamped output across the test suite.
"""

import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR  = "reports"
LOG_FILE = os.path.join(LOG_DIR, "automation.log")

os.makedirs(LOG_DIR, exist_ok=True)

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FMT   = "%Y-%m-%d %H:%M:%S"


def get_logger(name: str = "saucedemo") -> logging.Logger:
    """
    Return a named logger configured with both console and rotating-file handlers.

    Args:
        name: Logger name (typically __name__ of the calling module).

    Returns:
        logging.Logger: Configured logger instance.
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger  # already configured – reuse

    logger.setLevel(logging.DEBUG)

    # Console handler – INFO level
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FMT))

    # File handler – DEBUG level, max 5 MB × 3 backups
    fh = RotatingFileHandler(LOG_FILE, maxBytes=5_000_000, backupCount=3, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FMT))

    logger.addHandler(ch)
    logger.addHandler(fh)
    return logger
