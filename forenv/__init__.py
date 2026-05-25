"""Forenv - Secure Environment Variable Manager"""

from .loader import load_env, get_env, set_env, has_env
from .parser import parse_env_file, dump_env_file
from .models import EnvVar, EnvConfig
from .exceptions import ForenvError, ValidationError, EncryptionError
from .validators.env_validator import validate_env, validate_required_vars

__version__ = "1.0.0"
__all__ = [
    "load_env",
    "get_env",
    "set_env", 
    "has_env",
    "parse_env_file",
    "dump_env_file",
    "EnvVar",
    "EnvConfig",
    "ForenvError",
    "ValidationError", 
    "EncryptionError",
    "validate_env",
    "validate_required_vars",
]