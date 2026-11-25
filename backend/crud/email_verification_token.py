from datetime import datetime
from sqlalchemy.orm import Session

from models.email_verification_token import EmailVerificationToken

def create_verification_token(user_id: int, token_hash: str, expires_at: datetime, db: Session) -> EmailVerificationToken:
    token = EmailVerificationToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at)

    db.add(token)

    return token
