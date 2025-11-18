"""
Logger Configuration Module
Centralized logging setup for the application
"""

import logging
import logging.handlers
from pathlib import Path
from src.config import LOGS_DIR, LOG_LEVEL, APP_NAME

# Create logs directory if it doesn't exist
LOGS_DIR.mkdir(parents=True, exist_ok=True)


def setup_logger(name: str, level: str = LOG_LEVEL) -> logging.Logger:
    """
    Setup and return a configured logger instance

    Args:
        name: Logger name (typically __name__)
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level))

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level))

    # File handler with rotation
    log_file = LOGS_DIR / f"{APP_NAME.lower().replace(' ', '_')}.log"
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10485760,  # 10MB
        backupCount=5,
    )
    file_handler.setLevel(getattr(logging, level))

    # Formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    # Add handlers to logger
    if not logger.handlers:
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger


# Application logger
app_logger = setup_logger(__name__)
