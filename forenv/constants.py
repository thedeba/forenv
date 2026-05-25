"""Constants used across the package"""

DEFAULT_ENV_FILE = ".env"
ENCRYPTED_EXTENSION = ".encrypted"
KEY_FILE = ".env.key"
BACKUP_EXTENSION = ".bak"

# Validation patterns
URL_PATTERN = r'^https?://[^\s]+$'
EMAIL_PATTERN = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
API_KEY_PATTERN = r'^[A-Za-z0-9\-_]+$'

# Encryption constants
ENCRYPTION_CHUNK_SIZE = 64 * 1024  # 64KB
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32  # 256 bits

# Logging
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'