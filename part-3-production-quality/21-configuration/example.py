"""Settings that are typed, checked and safe to print."""

import os
from typing import Literal, Self

from pydantic import Field, SecretStr, ValidationError, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # In a real project also add env_file=".env"
    model_config = SettingsConfigDict(env_prefix="SHOP_")

    environment: Literal["dev", "test", "prod"] = "dev"
    debug: bool = False
    page_size: int = Field(default=20, ge=1, le=100)
    database_url: str  # required
    jwt_secret: SecretStr = Field(min_length=32)  # required and long

    @model_validator(mode="after")
    def production_must_be_safe(self) -> Self:
        if self.environment == "prod" and self.debug:
            raise ValueError("debug must be off in production")
        return self


def try_to_start(**environment: str) -> Settings | None:
    for name in [name for name in os.environ if name.startswith("SHOP_")]:
        del os.environ[name]
    os.environ.update(environment)
    try:
        settings = Settings()
    except ValidationError as error:
        problems = [f"{'.'.join(map(str, p['loc'])) or 'rule'}: {p['msg']}" for p in error.errors()]
        print("REFUSED TO START ->", "; ".join(problems))
        return None
    print("started:", settings)
    return settings


good = {
    "SHOP_DATABASE_URL": "postgresql://localhost/shop",
    "SHOP_JWT_SECRET": "a-long-random-value-from-a-secret-manager",
}

settings = try_to_start(**good, SHOP_DEBUG="false", SHOP_PAGE_SIZE="50")
assert settings and settings.debug is False and settings.page_size == 50
assert "long-random" not in str(settings)  # safe to print
assert settings.jwt_secret.get_secret_value().startswith("a-long")  # must be asked for openly

assert try_to_start() is None  # both required values are missing
assert try_to_start(**good, SHOP_PAGE_SIZE="many") is None
assert try_to_start(**good, SHOP_ENVIRONMENT="prod", SHOP_DEBUG="true") is None
