from pwdlib import PasswordHash
import secrets
import hashlib
from datetime import datetime, UTC, timedelta
import jwt

from config import settings

password_hasher = PasswordHash.recommended()

def hash_password(plain_password: str) -> str:
    return password_hasher.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hasher.verify(plain_password, hashed_password)

def generate_verification_token() -> str:
    return secrets.token_urlsafe(32)

def hash_verification_token(raw_token: str) -> str:
    token_bytes = raw_token.encode("utf-8")
    digest = hashlib.sha256(token_bytes)
    fingerprint = digest.hexdigest()

    return fingerprint


JWT_ALGORITHM = "HS256"

# Used for password verification work when an email doesn't exist.
DUMMY_PASSWORD_HASH = password_hasher.hash(
    "dummy-password-not-used-for-any-account"
)

def create_access_token(user_id: int) -> str:
    now = datetime.now(UTC)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.access_token_expire_minutes
        ),
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=JWT_ALGORITHM,
    )
