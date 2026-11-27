from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean, false
from sqlalchemy import Enum as SqlEnum

from enum import Enum

from database import Base

class UserRole(str, Enum):
    USER = "user"
    MODERATOR = "moderator"

class User(Base):
    __tablename__="users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String, nullable=False)
    last_name: Mapped[str] = mapped_column(String, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=false())
    role: Mapped[UserRole] = mapped_column(SqlEnum(UserRole, name="user_role"), nullable=False, default=UserRole.USER, server_default="USER")
