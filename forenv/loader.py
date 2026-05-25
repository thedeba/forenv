"""Environment variable loader"""

import os
from pathlib import Path
from typing import Optional, Dict, Any, Union
from dotenv import load_dotenv

from .exceptions import ValidationError
from .validators.env_validator import validate_required_vars
from .utils.file import read_env_file
from .utils.logger import get_logger

logger = get_logger(__name__)


class EnvLoader:
    """Environment variable loader with validation support"""
    
    def __init__(self, env_file: Optional[Union[str, Path]] = None):
        self.env_file = Path(env_file) if env_file else None
        self.loaded = False
        
    def load(self, override: bool = True, required_vars: Optional[list] = None) -> bool:
        """
        Load environment variables from .env file
        
        Args:
            override: Whether to override existing environment variables
            required_vars: List of required variable names
            
        Returns:
            bool: True if successful
            
        Raises:
            ValidationError: If required variables are missing
        """
        if self.env_file and self.env_file.exists():
            result = load_dotenv(self.env_file, override=override)
            if result:
                self.loaded = True
                logger.info(f"Loaded environment from {self.env_file}")
            else:
                logger.warning(f"Failed to load environment from {self.env_file}")
                
        # Validate required variables
        if required_vars:
            validate_required_vars(required_vars)
            
        return self.loaded
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get environment variable value"""
        return os.getenv(key, default)
    
    def set(self, key: str, value: str) -> None:
        """Set environment variable"""
        os.environ[key] = str(value)
        logger.debug(f"Set environment variable: {key}")
    
    def has(self, key: str) -> bool:
        """Check if environment variable exists"""
        return key in os.environ


# Global loader instance
_global_loader: Optional[EnvLoader] = None


def get_loader() -> EnvLoader:
    """Get global loader instance"""
    global _global_loader
    if _global_loader is None:
        _global_loader = EnvLoader()
    return _global_loader


def load_env(env_file: Optional[Union[str, Path]] = None, 
             required_vars: Optional[list] = None,
             override: bool = True) -> bool:
    """
    Load environment variables from .env file
    
    Args:
        env_file: Path to .env file
        required_vars: List of required environment variables
        override: Override existing variables
        
    Returns:
        bool: True if successful
    """
    loader = get_loader()
    if env_file:
        loader.env_file = Path(env_file)
    return loader.load(override=override, required_vars=required_vars)


def get_env(key: str, default: Any = None) -> Any:
    """Get environment variable"""
    return get_loader().get(key, default)


def set_env(key: str, value: str) -> None:
    """Set environment variable"""
    get_loader().set(key, value)


def has_env(key: str) -> bool:
    """Check if environment variable exists"""
    return get_loader().has(key)