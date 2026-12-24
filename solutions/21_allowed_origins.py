"""Lesson 21: a list in an environment variable is written as JSON."""

import os

from pydantic import HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict, SettingsError


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_")
    allowed_origins: list[str] = []


os.environ["APP_ALLOWED_ORIGINS"] = '["https://a.com", "https://b.com"]'
assert Settings().allowed_origins == ["https://a.com", "https://b.com"]

os.environ["APP_ALLOWED_ORIGINS"] = "https://a.com"  # not JSON: refused, not guessed
try:
    Settings()
    raise AssertionError("should be refused")
except SettingsError as error:
    print("refused:", error)


# Stricter: every item must be a real URL.
# Careful when you use this for CORS: HttpUrl adds "/" at the end, a browser's Origin has none.
class StrictSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_")
    allowed_origins: list[HttpUrl] = []


os.environ["APP_ALLOWED_ORIGINS"] = '["https://a.com"]'
origins = [str(url).rstrip("/") for url in StrictSettings().allowed_origins]
assert origins == ["https://a.com"]
