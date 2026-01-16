"""
Logging configuration using Loguru.

Why Loguru?
- Beautiful, colored console output
- Automatic file rotation
- Easier than Python's standard logging
- Better error tracebacks
- Used by many modern Python projects
"""

import sys
from pathlib import Path
from loguru import logger

from config import settings


def setup_logging():
    """
    Configure logging for the application.
    
    Sets up both console and file logging with appropriate formats.
    """
    # Remove default handler
    logger.remove()
    
    # Console handler with colors
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.log_level,
        colorize=True,
    )
    
    # File handler with rotation
    log_path = Path(settings.log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    logger.add(
        log_path,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=settings.log_level,
        rotation="10 MB",  # Rotate when file reaches 10MB
        retention="30 days",  # Keep logs for 30 days
        compression="zip",  # Compress rotated logs
    )
    
    logger.info(f"Logging initialized - Level: {settings.log_level}")
    logger.info(f"Log file: {log_path}")


# Initialize logging when module is imported
setup_logging()
