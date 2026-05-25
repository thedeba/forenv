"""Encryption and decryption functionality"""

import os
import json
from pathlib import Path
from typing import Union, Optional, BinaryIO
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

from ..exceptions import EncryptionError
from ..constants import SALT_SIZE, NONCE_SIZE, KEY_SIZE
from .keys import load_key
from ..utils.logger import get_logger

logger = get_logger(__name__)


def encrypt_file(input_file: Union[str, Path], 
                 output_file: Optional[Union[str, Path]] = None,
                 key: Optional[bytes] = None,
                 password: Optional[str] = None) -> Path:
    """
    Encrypt a file
    
    Args:
        input_file: Path to file to encrypt
        output_file: Path for encrypted output (optional)
        key: Encryption key (32 bytes)
        password: Password to derive key from
        
    Returns:
        Path to encrypted file
    """
    input_path = Path(input_file)
    
    if not input_path.exists():
        raise EncryptionError(f"Input file not found: {input_path}")
    
    if output_file is None:
        output_path = input_path.with_suffix(input_path.suffix + '.encrypted')
    else:
        output_path = Path(output_file)
    
    # Generate salt and nonce
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    
    # Get or derive key
    if key is None and password is not None:
        from .keys import derive_key_from_password
        key = derive_key_from_password(password, salt)
    elif key is None:
        key = load_key()
    
    if len(key) != KEY_SIZE:
        raise EncryptionError(f"Invalid key size. Expected {KEY_SIZE} bytes")
    
    # Read and encrypt
    try:
        plaintext = input_path.read_bytes()
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, plaintext, None)
        
        # Write encrypted data with metadata
        with open(output_path, 'wb') as f:
            # Write salt, nonce, and ciphertext
            f.write(salt + nonce + ciphertext)
        
        logger.info(f"Encrypted {input_path} -> {output_path}")
        return output_path
        
    except Exception as e:
        raise EncryptionError(f"Encryption failed: {e}")


def decrypt_file(input_file: Union[str, Path],
                 output_file: Optional[Union[str, Path]] = None,
                 key: Optional[bytes] = None,
                 password: Optional[str] = None) -> Path:
    """
    Decrypt a file
    
    Args:
        input_file: Path to encrypted file
        output_file: Path for decrypted output (optional)
        key: Encryption key (32 bytes)
        password: Password to derive key from
        
    Returns:
        Path to decrypted file
    """
    input_path = Path(input_file)
    
    if not input_path.exists():
        raise EncryptionError(f"Input file not found: {input_path}")
    
    if output_file is None:
        # Remove .encrypted extension if present
        if input_path.suffix == '.encrypted':
            output_path = input_path.with_suffix('')
        else:
            output_path = input_path.with_suffix(input_path.suffix + '.decrypted')
    else:
        output_path = Path(output_file)
    
    try:
        encrypted_data = input_path.read_bytes()
        
        # Extract salt, nonce, and ciphertext
        salt = encrypted_data[:SALT_SIZE]
        nonce = encrypted_data[SALT_SIZE:SALT_SIZE + NONCE_SIZE]
        ciphertext = encrypted_data[SALT_SIZE + NONCE_SIZE:]
        
        # Get or derive key
        if key is None and password is not None:
            from .keys import derive_key_from_password
            key = derive_key_from_password(password, salt)
        elif key is None:
            key = load_key()
        
        # Decrypt
        aesgcm = AESGCM(key)
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        
        # Write decrypted data
        output_path.write_bytes(plaintext)
        
        logger.info(f"Decrypted {input_path} -> {output_path}")
        return output_path
        
    except Exception as e:
        raise EncryptionError(f"Decryption failed: {e}")


def encrypt_string(plaintext: str, key: bytes, encoding: str = 'utf-8') -> str:
    """Encrypt a string and return base64 encoded result"""
    nonce = os.urandom(NONCE_SIZE)
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(encoding), None)
    
    # Combine nonce and ciphertext, then encode as base64
    import base64
    combined = nonce + ciphertext
    return base64.b64encode(combined).decode('ascii')


def decrypt_string(ciphertext_b64: str, key: bytes, encoding: str = 'utf-8') -> str:
    """Decrypt a base64 encoded encrypted string"""
    import base64
    combined = base64.b64decode(ciphertext_b64.encode('ascii'))
    
    nonce = combined[:NONCE_SIZE]
    ciphertext = combined[NONCE_SIZE:]
    
    aesgcm = AESGCM(key)
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    
    return plaintext.decode(encoding)


def should_encrypt(file_path: Union[str, Path]) -> bool:
    """Check if a file should be encrypted based on extension"""
    path = Path(file_path)
    return path.suffix == '.encrypted'


def is_encrypted(file_path: Union[str, Path]) -> bool:
    """Check if a file appears to be encrypted"""
    path = Path(file_path)
    
    try:
        with open(path, 'rb') as f:
            # Check for salt and nonce
            header = f.read(SALT_SIZE + NONCE_SIZE)
            return len(header) == SALT_SIZE + NONCE_SIZE
    except:
        return False