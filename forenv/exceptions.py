"""Custom exceptions for forenv"""


class ForenvError(Exception):
    """Base exception for forenv"""
    pass


class ValidationError(ForenvError):
    """Raised when validation fails"""
    pass


class EncryptionError(ForenvError):
    """Raised when encryption/decryption fails"""
    pass


class KeyError(ForenvError):
    """Raised when key operations fail"""
    pass


class FileNotFoundError(ForenvError):
    """Raised when required file is not found"""
    pass


class ParseError(ForenvError):
    """Raised when parsing fails"""
    pass