from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from schemas.user import UserCreate, RegistrationResponse
from crud.user import get_user_by_email, create_user
from security import hash_password


router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post(path="/register", response_model=RegistrationResponse, status_code=201)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    existing_user = get_user_by_email(user_data.email, db)

    if existing_user is not None:
        raise HTTPException(status_code=409, detail="An account with that email already exists")
    
    hashed_password = hash_password(user_data.password)

    new_user = create_user(user_data.email, user_data.first_name, user_data.last_name, hashed_password, db)

    raise HTTPException(status_code=501, detail="Registration not fully implemented yet")
