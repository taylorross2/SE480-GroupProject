from sqlalchemy.orm import Session
from sqlalchemy import select

from datetime import datetime

from models.email_verification_token import EmailVerificationToken

def create_verification_token(user_id: int, token_hash: str, expires_at: datetime, db: Session) -> EmailVerificationToken:
    token = EmailVerificationToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at)

    db.add(token)

    return token

def get_verification_token_by_hash(token_hash: str, db: Session) -> EmailVerificationToken | None:
    query = select(EmailVerificationToken).where(EmailVerificationToken.token_hash == token_hash).with_for_update() # the final method locks the row until the token is commited.

    token = db.scalar(query)

    return token
