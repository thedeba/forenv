"""Key management for encryption"""

import os
import base64
from pathlib import Path
from typing import Optional, Union
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

from ..exceptions import KeyError
from ..constants import KEY_SIZE, SALT_SIZE
from ..utils.logger import get_logger

logger = get_logger(__name__)

DEFAULT_KEY_FILE = ".env.key"


def generate_key(key_file: Optional[Union[str, Path]] = None) -> bytes:
    """
    Generate a new encryption key
    
    Args:
        key_file: Path to save the key (optional)
        
    Returns:
        Generated key as bytes
    """
    key = os.urandom(KEY_SIZE)
    
    if key_file:
        save_key(key, key_file)
    
    logger.info("Generated new encryption key")
    return key


def save_key(key: bytes, key_file: Union[str, Path]) -> None:
    """Save key to file"""
    key_path = Path(key_file)
    
    # Encode key as base64 for storage
    encoded_key = base64.b64encode(key).decode('ascii')
    
    with open(key_path, 'w') as f:
        f.write(encoded_key)
    
    # Set restrictive permissions
    os.chmod(key_path, 0o600)
    
    logger.info(f"Saved key to {key_path}")


def load_key(key_file: Optional[Union[str, Path]] = None) -> bytes:
    """Load key from file"""
    if key_file is None:
        key_file = DEFAULT_KEY_FILE
    
    key_path = Path(key_file)
    
    if not key_path.exists():
        raise KeyError(f"Key file not found: {key_path}")
    
    try:
        with open(key_path, 'r') as f:
            encoded_key = f.read().strip()
        
        key = base64.b64decode(encoded_key)
        
        if len(key) != KEY_SIZE:
            raise KeyError(f"Invalid key size: expected {KEY_SIZE} bytes")
        
        return key
        
    except Exception as e:
        raise KeyError(f"Failed to load key: {e}")


def derive_key_from_password(password: str, 
                            salt: Optional[bytes] = None,
                            iterations: int = 100000) -> bytes:
    """
    Derive encryption key from password
    
    Args:
        password: Password to derive from
        salt: Salt for key derivation
        iterations: PBKDF2 iterations
        
    Returns:
        Derived key
    """
    if salt is None:
        salt = os.urandom(SALT_SIZE)
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_SIZE,
        salt=salt,
        iterations=iterations,
        backend=default_backend()
    )
    
    key = kdf.derive(password.encode('utf-8'))
    return key