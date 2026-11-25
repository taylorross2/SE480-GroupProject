from pwdlib import PasswordHash
import secrets
import hashlib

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
