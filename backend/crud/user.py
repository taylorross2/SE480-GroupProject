from sqlalchemy.orm import Session 
from sqlalchemy import select

from models.user import User


def create_user(email: str, first_name: str, last_name: str, hashed_password: str, db: Session) -> User:
    user = User(email=email, first_name=first_name, last_name=last_name, hashed_password=hashed_password)

    db.add(user)

    return user

def get_user_by_email(email: str, db: Session) -> User | None:
    query = select(User).where(User.email == email)

    user = db.scalar(query) # db.scalar returns User or None

    return user

def get_user_by_id(id: int, db: Session) -> User | None:
    user = db.get(User, id) # convenient query for primary key lookups

    return user
