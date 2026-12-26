
import os

from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()


def get_encryption_engine():
    """Create a Fernet encryption engine using the configured secret key."""

    key = os.getenv("SESSION_ENCRYPTION_KEY")

    if not key:
        raise ValueError("Session encryption key is missing.")

    return Fernet(key.encode())


def encrypt_token(token: str) -> str:
    """Encrypt an authentication token before database storage."""

    engine = get_encryption_engine()
    return engine.encrypt(token.encode()).decode()


def decrypt_token(encrypted_token: str) -> str:
    """Decrypt an authentication token retrieved from the database."""

    engine = get_encryption_engine()
    return engine.decrypt(encrypted_token.encode()).decode()
