"""Environment file parser"""

import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from .models import EnvVar
from .exceptions import ValidationError
from .utils.logger import get_logger

logger = get_logger(__name__)


class EnvParser:
    """Parse and dump .env files"""
    
    # Regex for valid variable names
    VAR_NAME_PATTERN = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
    
    @classmethod
    def parse(cls, content: str) -> List[EnvVar]:
        """
        Parse .env file content
        
        Args:
            content: Raw content of .env file
            
        Returns:
            List of EnvVar objects
        """
        variables = []
        lines = content.splitlines()
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            
            try:
                key, value = cls._parse_line(line)
                var = EnvVar(key=key, value=value, line_number=line_num, raw_line=line)
                variables.append(var)
            except ValidationError as e:
                logger.warning(f"Line {line_num}: {e}")
                continue
                
        return variables
    
    @classmethod
    def _parse_line(cls, line: str) -> Tuple[str, str]:
        """Parse a single line into key and value"""
        # Split on first '='
        if '=' not in line:
            raise ValidationError(f"Invalid format: missing '='")
            
        key, value = line.split('=', 1)
        key = key.strip()
        
        # Validate key name
        if not cls.VAR_NAME_PATTERN.match(key):
            raise ValidationError(f"Invalid variable name: {key}")
        
        # Parse value (handle quotes)
        value = cls._parse_value(value.strip())
        
        return key, value
    
    @classmethod
    def _parse_value(cls, value: str) -> str:
        """Parse value with quote handling"""
        if not value:
            return ""
        
        # Handle single quotes
        if value.startswith("'") and value.endswith("'"):
            return value[1:-1]
        
        # Handle double quotes
        if value.startswith('"') and value.endswith('"'):
            return value[1:-1]
        
        return value
    
    @classmethod
    def dump(cls, variables: Dict[str, str]) -> str:
        """
        Convert dictionary to .env format
        
        Args:
            variables: Dictionary of environment variables
            
        Returns:
            String in .env format
        """
        lines = []
        for key, value in variables.items():
            # Quote values with spaces
            if ' ' in value or any(c in value for c in "#'\""):
                escaped_value = value.replace('"', '\\"')
                lines.append(f'{key}="{escaped_value}"')
            else:
                lines.append(f'{key}={value}')
        
        return '\n'.join(lines)


def parse_env_file(file_path: Path) -> List[EnvVar]:
    """Parse an existing .env file"""
    if not file_path.exists():
        raise ValidationError(f"File not found: {file_path}")
    
    content = file_path.read_text(encoding='utf-8')
    return EnvParser.parse(content)


def dump_env_file(file_path: Path, variables: Dict[str, str]) -> None:
    """Write environment variables to .env file"""
    content = EnvParser.dump(variables)
    file_path.write_text(content, encoding='utf-8')
    logger.info(f"Written to {file_path}")