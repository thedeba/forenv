"""Encryption module for forenv"""

from .encrypt import (
    encrypt_file,
    decrypt_file,
    encrypt_string,
    decrypt_string,
    should_encrypt,
    is_encrypted
)
from .keys import (
    generate_key,
    load_key,
    save_key,
    derive_key_from_password
)

__all__ = [
    "encrypt_file",
    "decrypt_file", 
    "encrypt_string",
    "decrypt_string",
    "should_encrypt",
    "is_encrypted",
    "generate_key",
    "load_key", 
    "save_key",
    "derive_key_from_password",
]