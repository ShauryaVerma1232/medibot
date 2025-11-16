from cryptography.fernet import Fernet

# Simple wrapper for symmetric encryption for placeholders

def generate_key() -> bytes:
    return Fernet.generate_key()

def encrypt(key: bytes, data: bytes) -> bytes:
    f = Fernet(key)
    return f.encrypt(data)

def decrypt(key: bytes, token: bytes) -> bytes:
    f = Fernet(key)
    return f.decrypt(token)
