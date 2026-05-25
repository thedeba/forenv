"""Logging configuration"""

import logging
import sys
from typing import Optional

from ..constants import LOG_FORMAT, LOG_DATE_FORMAT

_loggers = {}


def setup_logger(name: Optional[str] = None, 
                level: int = logging.INFO,
                log_file: Optional[str] = None) -> logging.Logger:
    """
    Setup a logger with console and optional file handlers
    
    Args:
        name: Logger name
        level: Logging level
        log_file: Optional log file path
        
    Returns:
        Configured logger
    """
    logger_name = name or __name__
    
    if logger_name in _loggers:
        return _loggers[logger_name]
    
    logger = logging.getLogger(logger_name)
    logger.setLevel(level)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    
    formatter = logging.Formatter(LOG_FORMAT, LOG_DATE_FORMAT)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    _loggers[logger_name] = logger
    return logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    if name not in _loggers:
        return setup_logger(name)
    return _loggers[name]


def set_log_level(level: int) -> None:
    """Set log level for all loggers"""
    for logger in _loggers.values():
        logger.setLevel(level)
        for handler in logger.handlers:
            handler.setLevel(level)