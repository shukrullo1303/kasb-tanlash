import base64

from cryptography.fernet import Fernet

from app.core.config import settings


def _fernet() -> Fernet:
    # FIELD_KEY 32-byte base64 bo'lishi kerak; amalda env orqali beriladi
    raw = settings.FIELD_KEY.encode("utf-8")[:32].ljust(32, b"_")
    key = base64.urlsafe_b64encode(raw)
    return Fernet(key)


def encrypt_text(value: str | None) -> str | None:
    if value is None:
        return None
    return _fernet().encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_text(value: str | None) -> str | None:
    if value is None:
        return None
    return _fernet().decrypt(value.encode("utf-8")).decode("utf-8")

