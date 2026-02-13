"""auth_utils.py

Utilities for hashing and verifying passwords using PBKDF2-HMAC-SHA256.
"""
import hashlib
import hmac
import os
import binascii


def hash_password(password: str, salt: bytes = None, iterations: int = 100_000) -> str:
    if salt is None:
        salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations)
    return f"{iterations}${binascii.hexlify(salt).decode()}${binascii.hexlify(dk).decode()}"


def verify_password(stored: str, provided_password: str) -> bool:
    try:
        iterations, salt_hex, dk_hex = stored.split('$')
        iterations = int(iterations)
        salt = binascii.unhexlify(salt_hex)
        dk = binascii.unhexlify(dk_hex)
        test_dk = hashlib.pbkdf2_hmac('sha256', provided_password.encode('utf-8'), salt, iterations)
        # hashlib.compare_digest may not be available in all environments; use hmac.compare_digest
        return hmac.compare_digest(dk, test_dk)
    except Exception:
        return False
