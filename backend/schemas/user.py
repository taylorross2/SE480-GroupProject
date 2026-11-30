from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict

from models.user import UserRole

class UserCreate(BaseModel):
    email: EmailStr
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=64)

    model_config = ConfigDict(extra="forbid")

    @field_validator("first_name", "last_name", mode="before")
    @classmethod
    def trim_names(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("email", mode="after")
    @classmethod
    def validate_email(cls, value: str) -> str:
        split_email = value.split("@")

        if split_email[1] == "go.stcloudstate.edu":
            return value
        raise ValueError("Use your student email ending in @go.stcloudstate.edu")

class RegistrationResponse(BaseModel):
    message: str

class EmailVerificationRequest(BaseModel):
    token: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")

class EmailVerificationResponse(BaseModel):
    message: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)

    model_config = ConfigDict(extra="forbid")

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    first_name: str
    last_name: str
    is_verified: bool
    role: UserRole

    model_config = ConfigDict(from_attributes=True)
