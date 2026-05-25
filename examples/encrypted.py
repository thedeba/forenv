"""Example of using encrypted environment files"""

import os
from pathlib import Path
from forenv.encryption import generate_key, encrypt_file, decrypt_file
from forenv.loader import load_env, get_env

def setup_encrypted_env():
    """Setup and use encrypted .env file"""
    
    # Generate encryption key (do this once)
    key_file = Path('.env.key')
    if not key_file.exists():
        print("Generating encryption key...")
        generate_key(key_file)
    
    # Create a sample .env file
    env_content = """
DATABASE_URL=postgresql://user:pass@localhost:5432/mydb
API_KEY=sk-1234567890abcdef
SECRET_KEY=my-super-secret-key-123
"""
    
    env_file = Path('.env')
    env_file.write_text(env_content)
    print("Created .env file")
    
    # Encrypt the .env file
    encrypted_file = encrypt_file('.env', key=load_key())
    print(f"Encrypted to: {encrypted_file}")
    
    # Remove original .env (optional)
    env_file.unlink()
    print("Removed original .env")
    
    # Decrypt and load environment variables
    decrypted = decrypt_file(encrypted_file)
    load_env(decrypted)
    
    # Use the variables
    print(f"\nLoaded environment variables:")
    print(f"Database URL: {get_env('DATABASE_URL')}")
    print(f"API Key: {get_env('API_KEY')[:15]}...")
    print(f"Secret Key: {'*' * len(get_env('SECRET_KEY', ''))}")
    
    # Clean up (optional)
    decrypted.unlink()
    print(f"\nCleaned up decrypted file: {decrypted}")

def load_key():
    """Load encryption key from file"""
    from forenv.encryption.keys import load_key as load_key_file
    return load_key_file('.env.key')

if __name__ == '__main__':
    setup_encrypted_env()