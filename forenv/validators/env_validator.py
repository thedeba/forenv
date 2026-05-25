"""Environment variable validation"""

import os
import re
from typing import List, Dict, Any, Optional
from pathlib import Path

from ..exceptions import ValidationError
from ..constants import URL_PATTERN, EMAIL_PATTERN, API_KEY_PATTERN
from ..utils.logger import get_logger

logger = get_logger(__name__)


def validate_required_vars(required_vars: List[str], silent: bool = False) -> List[str]:
    """
    Validate that all required environment variables are present
    
    Args:
        required_vars: List of required variable names
        silent: If True, don't raise exception
        
    Returns:
        List of missing variables
        
    Raises:
        ValidationError: If silent is False and variables are missing
    """
    missing = [var for var in required_vars if not os.getenv(var)]
    
    if missing and not silent:
        raise ValidationError(f"Missing required environment variables: {', '.join(missing)}")
    
    return missing


def validate_env(variables: Dict[str, str], 
                schema: Optional[Dict[str, Any]] = None) -> Dict[str, List[str]]:
    """
    Validate environment variables against a schema
    
    Args:
        variables: Dictionary of variables to validate
        schema: Validation schema
        
    Returns:
        Dictionary of validation errors
    """
    errors = {}
    
    if schema is None:
        schema = {}
    
    for key, value in variables.items():
        if key in schema:
            validators = schema[key]
            
            if isinstance(validators, dict):
                for validator_type, validator_value in validators.items():
                    if not _run_validator(validator_type, value, validator_value):
                        errors.setdefault(key, []).append(f"Failed {validator_type} validation")
            elif callable(validators):
                if not validators(value):
                    errors.setdefault(key, []).append("Failed custom validation")
    
    if errors:
        logger.warning(f"Validation errors: {errors}")
    
    return errors


def _run_validator(validator_type: str, value: str, validator_value: Any) -> bool:
    """Run a specific validator"""
    if validator_type == 'type':
        return _validate_type(value, validator_value)
    elif validator_type == 'pattern':
        return bool(re.match(validator_value, value))
    elif validator_type == 'min_length':
        return len(value) >= validator_value
    elif validator_type == 'max_length':
        return len(value) <= validator_value
    elif validator_type == 'choices':
        return value in validator_value
    elif validator_type == 'url':
        return bool(re.match(URL_PATTERN, value))
    elif validator_type == 'email':
        return bool(re.match(EMAIL_PATTERN, value))
    elif validator_type == 'api_key':
        return bool(re.match(API_KEY_PATTERN, value))
    
    return True


def _validate_type(value: str, expected_type: str) -> bool:
    """Validate value type"""
    try:
        if expected_type == 'int':
            int(value)
        elif expected_type == 'float':
            float(value)
        elif expected_type == 'bool':
            value.lower() in ('true', 'false', '1', '0', 'yes', 'no')
        elif expected_type == 'path':
            Path(value).exists()
        elif expected_type == 'url':
            return bool(re.match(URL_PATTERN, value))
        
        return True
    except (ValueError, TypeError):
        return False


def validate_url(url: str) -> bool:
    """Validate URL format"""
    return bool(re.match(URL_PATTERN, url))


def validate_email(email: str) -> bool:
    """Validate email format"""
    return bool(re.match(EMAIL_PATTERN, email))


def validate_api_key(api_key: str) -> bool:
    """Validate API key format"""
    return bool(re.match(API_KEY_PATTERN, api_key))