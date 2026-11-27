from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    database_url: str

    email_verification_expire_minutes: int = Field(default=1440, gt=0)

    smtp_host: str = Field(default="smtp.gmail.com")
    smtp_port: int = Field(default=587)
    smtp_username: str
    smtp_password: str

    frontend_base_url: str = Field(default="http://localhost:5500")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings() # pyright: ignore[reportCallIssue]
