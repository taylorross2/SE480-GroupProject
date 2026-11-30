from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from psycopg.errors import UniqueViolation

from datetime import datetime, UTC, timedelta

from database import get_db
from schemas.user import UserCreate, RegistrationResponse, EmailVerificationRequest, EmailVerificationResponse, LoginRequest, TokenResponse, UserResponse
from crud.user import get_user_by_email, create_user, get_user_by_id
from crud.email_verification_token import create_verification_token, get_verification_token_by_hash
from security import hash_password, generate_verification_token, hash_verification_token
from config import settings
from email_service import send_verification_email
from dependencies import get_current_user
from models.user import User
from security import DUMMY_PASSWORD_HASH, create_access_token, verify_password


router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post(path="/register", response_model=RegistrationResponse, status_code=201)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    existing_user = get_user_by_email(user_data.email, db)

    if existing_user is not None:
        raise HTTPException(status_code=409, detail="An account with that email already exists")
    
    hashed_password = hash_password(user_data.password)

    try:
        new_user = create_user(user_data.email, user_data.first_name, user_data.last_name, hashed_password, db)
        db.flush()

        raw_token = generate_verification_token()
        hashed_token = hash_verification_token(raw_token)
        expires_at = datetime.now(UTC) + timedelta(minutes=settings.email_verification_expire_minutes)

        create_verification_token(new_user.id, hashed_token, expires_at, db)

        db.commit()

    except IntegrityError as error:
        db.rollback()
        if isinstance(error.orig, UniqueViolation):
            if error.orig.diag.constraint_name == "users_email_key":
                raise HTTPException(status_code=409, detail="An account with that email already exists")       
        raise

    except SQLAlchemyError:
        db.rollback()
        raise

    verification_url = f"{settings.frontend_base_url}/verify-email.html?token={raw_token}"

    try:
        send_verification_email(user_data.email, verification_url)

    except OSError:
        raise HTTPException(status_code=503, detail="Your account was created, but we could not send the verification email. Please contact the project team.")

    return RegistrationResponse(message="Account created. Check your email to verify your account before logging in.")

@router.post(path="/verify-email", response_model=EmailVerificationResponse, status_code=200)
def verify_email(email_verification_request: EmailVerificationRequest, db: Session = Depends(get_db)):
    hashed_token = hash_verification_token(email_verification_request.token)

    try:
        token_record = get_verification_token_by_hash(hashed_token, db)

        if token_record is None:
            raise HTTPException(status_code=400, detail="Invalid verification link")

        if token_record.expires_at <= datetime.now(UTC):
            raise HTTPException(status_code=400, detail="This verification link is expired")

        if token_record.been_used:
            raise HTTPException(status_code=400, detail="This verification link has already been used")

        user_record = get_user_by_id(token_record.user_id, db)

        if user_record is None:
            raise HTTPException(status_code=400, detail="Invalid verification link")

    
        user_record.is_verified = True
        token_record.been_used = True

        db.commit()

    except SQLAlchemyError:
        db.rollback()
        raise

    return EmailVerificationResponse(message="Your account has been verified, you may close this page")

@router.post("/login", response_model=TokenResponse)
def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db),
):
    user = get_user_by_email(login_data.email, db)

    stored_hash = (
        user.hashed_password
        if user is not None
        else DUMMY_PASSWORD_HASH
    )

    password_matches = verify_password(
        login_data.password,
        stored_hash,
    )

    if user is None or not password_matches:
        raise HTTPException(
            status_code=401,
            detail="Email or password is incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=403,
            detail="Please verify your email before logging in",
        )

    return TokenResponse(
        access_token=create_access_token(user.id),
    )


@router.get("/me", response_model=UserResponse)
def read_current_user(
    current_user: User = Depends(get_current_user),
):
    return current_user
