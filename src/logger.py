"""
logger.py
=========
Centralized logging configuration.

Every module in the app calls:
    from src.logger import setup_logger
    logger = setup_logger(__name__)

Logs go to:
  - Terminal  : WARNING level and above (so users only see important messages)
  - File      : DEBUG level and above  (full detail for developers)
"""

import logging
import os
from datetime import datetime


# Log file location
LOG_DIR  = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
LOG_FILE = os.path.join(LOG_DIR, f"todo_{datetime.now().strftime('%Y%m%d')}.log")


def setup_logger(name: str) -> logging.Logger:
    """
    Create and return a named logger.

    Args:
        name: Usually __name__ of the calling module.

    Returns:
        Configured Logger instance.
    """
    logger = logging.getLogger(name)

    # Avoid adding duplicate handlers if called multiple times
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # ── File handler (DEBUG+) ────────────────────────
    os.makedirs(LOG_DIR, exist_ok=True)
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_format = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_format)

    # ── Console handler (WARNING+) ───────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_format = logging.Formatter("%(levelname)s: %(message)s")
    console_handler.setFormatter(console_format)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger