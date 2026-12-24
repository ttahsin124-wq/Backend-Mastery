"""All settings in one place (lesson 21)."""

from functools import lru_cache
from pathlib import Path
from typing import Literal, Self

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CERT_", env_file=".env", extra="ignore")

    environment: Literal["dev", "test", "prod"] = "dev"
    database_url: str = "sqlite:///certificates.db"
    storage_dir: Path = Path("storage")
    public_url: str = "http://127.0.0.1:8000"

    jwt_secret: SecretStr = Field(min_length=32)  # required: there is no default on purpose
    token_minutes: int = Field(default=30, gt=0)

    # "console" prints messages, so development costs nothing
    sms_provider: Literal["console", "twilio", "http"] = "console"
    sms_sender: str = ""
    twilio_account_sid: str = ""
    twilio_auth_token: SecretStr = SecretStr("")
    sms_http_url: str = ""
    sms_http_key: SecretStr = SecretStr("")

    smtp_host: str = ""  # empty = print the email
    smtp_port: int = 1025
    email_from: str = "certificates@example.com"

    ai_api_key: SecretStr = SecretStr("")  # empty = use a normal template
    ai_model: str = "claude-haiku-5-5"

    @model_validator(mode="after")
    def check_production(self) -> Self:
        if self.environment == "prod" and self.database_url.startswith("sqlite"):
            raise ValueError("use PostgreSQL in production")
        if self.sms_provider == "twilio" and not self.twilio_account_sid:
            raise ValueError("twilio needs CERT_TWILIO_ACCOUNT_SID")
        if self.sms_provider == "http" and not self.sms_http_url.startswith("https://"):
            raise ValueError("the HTTP gateway needs an https CERT_SMS_HTTP_URL")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
