"""RNF-SEG: cifrado AES-256-GCM para datos sensibles en reposo."""
import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.config import settings


def _key() -> bytes:
    k = settings.AES_KEY.encode()
    if len(k) != 32:
        raise ValueError("AES_KEY debe tener exactamente 32 bytes (AES-256)")
    return k


def encrypt(plain: str | None) -> str | None:
    if plain is None:
        return None
    nonce = os.urandom(12)
    ct = AESGCM(_key()).encrypt(nonce, plain.encode(), None)
    return base64.b64encode(nonce + ct).decode()


def decrypt(token: str | None) -> str | None:
    if token is None:
        return None
    raw = base64.b64decode(token)
    return AESGCM(_key()).decrypt(raw[:12], raw[12:], None).decode()
