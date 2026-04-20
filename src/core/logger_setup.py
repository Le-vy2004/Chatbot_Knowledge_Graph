"""
Logging utility for KGQA system
Provides centralized logging with file and console handlers
"""

import logging
import sys
from .config import LOG_LEVEL, LOG_FORMAT, LOG_FILE


def setup_logger(name: str) -> logging.Logger:
    """Setup logger with file and console handlers"""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL))

    # Avoid duplicate handlers
    if logger.handlers:
        return logger

    # DISABLED: Console handler to avoid Unicode encoding errors in Windows cp1252 console
    # All logging goes to file only
    # console_handler = logging.StreamHandler(sys.stdout)
    # console_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    # logger.addHandler(console_handler)

    # File handler (with UTF-8 encoding to support Vietnamese)
    try:
        file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
        file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
        logger.addHandler(file_handler)
    except Exception as e:
        # Can't log this to console anyway, so just pass
        pass

    return logger
