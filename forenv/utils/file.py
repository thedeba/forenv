"""File handling utilities"""

import os
import shutil
from pathlib import Path
from typing import Optional, Union
from datetime import datetime

from ..exceptions import FileNotFoundError
from ..constants import BACKUP_EXTENSION
from .logger import get_logger

logger = get_logger(__name__)


def read_env_file(file_path: Union[str, Path]) -> str:
    """Read environment file content"""
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    
    try:
        return path.read_text(encoding='utf-8')
    except Exception as e:
        raise FileNotFoundError(f"Failed to read file {path}: {e}")


def write_env_file(file_path: Union[str, Path], content: str) -> None:
    """Write content to environment file"""
    path = Path(file_path)
    
    try:
        # Create parent directories if needed
        path.parent.mkdir(parents=True, exist_ok=True)
        
        path.write_text(content, encoding='utf-8')
        logger.debug(f"Written to {path}")
        
    except Exception as e:
        raise FileNotFoundError(f"Failed to write to {path}: {e}")


def backup_file(file_path: Union[str, Path]) -> Path:
    """Create a backup of a file"""
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Cannot backup non-existent file: {path}")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = path.with_suffix(f"{path.suffix}{BACKUP_EXTENSION}.{timestamp}")
    
    shutil.copy2(path, backup_path)
    logger.info(f"Backed up {path} -> {backup_path}")
    
    return backup_path


def restore_backup(backup_path: Union[str, Path], target_path: Optional[Union[str, Path]] = None) -> None:
    """Restore from a backup file"""
    backup_path = Path(backup_path)
    
    if not backup_path.exists():
        raise FileNotFoundError(f"Backup file not found: {backup_path}")
    
    target = Path(target_path) if target_path else backup_path.with_suffix('')
    
    shutil.copy2(backup_path, target)
    logger.info(f"Restored {backup_path} -> {target}")


def file_exists(file_path: Union[str, Path]) -> bool:
    """Check if file exists"""
    return Path(file_path).exists()


def get_file_size(file_path: Union[str, Path]) -> int:
    """Get file size in bytes"""
    return Path(file_path).stat().st_size


def is_hidden_file(file_path: Union[str, Path]) -> bool:
    """Check if file is hidden"""
    path = Path(file_path)
    return path.name.startswith('.')