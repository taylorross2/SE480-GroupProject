from sqlalchemy import Integer, String, Boolean, DateTime, ForeignKey, false
from sqlalchemy.orm import Mapped, mapped_column

from datetime import datetime

from database import Base

class EmailVerificationToken(Base):
    __tablename__="email_verification_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    token_hash: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    been_used: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false(), nullable=False)
