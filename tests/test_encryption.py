"""Tests for encryption functionality"""

import pytest
from pathlib import Path
from forenv.encryption import encrypt_file, decrypt_file, generate_key, encrypt_string, decrypt_string


def test_encrypt_decrypt_file(tmp_path):
    """Test file encryption and decryption"""
    original_file = tmp_path / "test.txt"
    original_file.write_text("Hello, World!")
    
    key = generate_key()
    
    # Encrypt
    encrypted = encrypt_file(original_file, key=key)
    assert encrypted.exists()
    assert encrypted.read_bytes() != original_file.read_bytes()
    
    # Decrypt
    decrypted = decrypt_file(encrypted, key=key)
    assert decrypted.read_text() == "Hello, World!"


def test_encrypt_decrypt_string():
    """Test string encryption and decryption"""
    key = generate_key()
    original = "Super secret message"
    
    encrypted = encrypt_string(original, key)
    assert encrypted != original
    
    decrypted = decrypt_string(encrypted, key)
    assert decrypted == original


def test_password_derivation(tmp_path):
    """Test password-based encryption"""
    original_file = tmp_path / "test.txt"
    original_file.write_text("Secret data")
    
    password = "my_secure_password"
    
    # Encrypt with password
    encrypted = encrypt_file(original_file, password=password)
    
    # Decrypt with same password
    decrypted = decrypt_file(encrypted, password=password)
    
    assert decrypted.read_text() == "Secret data"


def test_encryption_without_key(tmp_path):
    """Test encryption without providing key (should look for key file)"""
    # This test would need a key file to exist
    pass  # Implementation depends on key file handling