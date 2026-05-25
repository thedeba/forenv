"""Data models for forenv"""

from dataclasses import dataclass, field
from typing import Optional, Any, Dict
from datetime import datetime
from enum import Enum


class VarType(Enum):
    """Environment variable type"""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    PATH = "path"


@dataclass
class EnvVar:
    """Represents a single environment variable"""
    key: str
    value: str
    line_number: Optional[int] = None
    raw_line: Optional[str] = None
    comment: Optional[str] = None
    is_encrypted: bool = False
    
    def as_type(self, var_type: VarType) -> Any:
        """Convert value to specified type"""
        if var_type == VarType.STRING:
            return self.value
        elif var_type == VarType.INTEGER:
            return int(self.value)
        elif var_type == VarType.FLOAT:
            return float(self.value)
        elif var_type == VarType.BOOLEAN:
            return self.value.lower() in ('true', '1', 'yes', 'on')
        elif var_type == VarType.PATH:
            from pathlib import Path
            return Path(self.value)
        else:
            return self.value


@dataclass
class EnvConfig:
    """Configuration for environment variables"""
    env_file: Optional[str] = None
    required_vars: list = field(default_factory=list)
    optional_vars: Dict[str, Any] = field(default_factory=dict)
    validate_on_load: bool = True
    encryption_key: Optional[str] = None
    
    def add_required(self, var_name: str) -> 'EnvConfig':
        """Add required variable"""
        self.required_vars.append(var_name)
        return self
    
    def add_optional(self, var_name: str, default: Any) -> 'EnvConfig':
        """Add optional variable with default value"""
        self.optional_vars[var_name] = default
        return self


@dataclass
class EncryptionMetadata:
    """Metadata for encrypted files"""
    version: str = "1.0"
    algorithm: str = "AES-256-GCM"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    original_file: Optional[str] = None