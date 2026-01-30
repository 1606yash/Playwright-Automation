"""
Logging configuration for JD Toyota Playwright tests.
Handles setup of loggers with file and console handlers.
"""
import sys
import os
import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler


def setup_logger(name: str = "JD_Toyota_Tests", log_level: str = None) -> logging.Logger:
    """
    Setup and return a logger instance with file and console handlers.
    
    Args:
        name: Logger name (default: "JD_Toyota_Tests")
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL). 
                   If None, uses environment variable LOG_LEVEL or defaults to INFO.
    
    Returns:
        Configured logger instance
    
    Example:
        from config.logger import setup_logger
        logger = setup_logger()
        logger.info("Test started")
        logger.error("Test failed")
    """
    # Get project root directory
    _project_root = Path(__file__).parent.parent
    
    # Create logs directory
    LOG_DIR = _project_root / "logs"
    LOG_DIR.mkdir(exist_ok=True)
    LOG_FILE = LOG_DIR / "test_execution.log"
    
    logger = logging.getLogger(name)
    
    # Don't add handlers if logger already has them (avoid duplicates)
    if logger.handlers:
        return logger
    
    # Set log level
    level = log_level or os.getenv("LOG_LEVEL", "INFO")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s() - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # Console handler (stdout) - shows INFO and above
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    logger.addHandler(console_handler)
    
    # File handler with rotation (max 10MB, keep 5 backup files) - shows DEBUG and above
    file_handler = RotatingFileHandler(
        str(LOG_FILE),
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    logger.addHandler(file_handler)
    
    return logger


# Create default logger instance that can be imported
logger = setup_logger()

