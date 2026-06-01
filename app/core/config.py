from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    APP_NAME: str = "Automatic Essay Scoring API"
    APP_VERSION: str = "1.1.0"
    API_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "sqlite:///./test.db"
    MODEL_PATH: str = "model/cc.id.300.vec"
    MODEL_LIMIT: int | None = None


    @field_validator("MODEL_LIMIT", mode="before")
    def empty_string_to_none(cls, value):
        if value == "":
            return None
        return value

    # Legacy secret key retained for backward compatibility.
    API_KEY: str = ""
    JWT_SECRET_KEY: str = ""
    JWT_EXPIRE_MINUTES: int = 60
    JWT_REFRESH_EXPIRE_DAYS: int = 7

    # Comma separated list in .env, e.g. http://localhost,http://127.0.0.1:3000
    ALLOWED_ORIGINS: str = "*"

    MAX_TEXT_LENGTH: int = 2000
    MAX_BATCH_SIZE: int = 100
    SCORE_DECIMALS: int = 2

    @property
    def allowed_origins(self) -> list[str]:
        if self.ALLOWED_ORIGINS.strip() == "*":
            return ["*"]

        origins = [item.strip() for item in self.ALLOWED_ORIGINS.split(",") if item.strip()]
        return origins or ["*"]

    @property
    def jwt_secret_key(self) -> str:
        if self.JWT_SECRET_KEY.strip():
            return self.JWT_SECRET_KEY
        if self.API_KEY.strip():
            return self.API_KEY
        raise ValueError("JWT_SECRET_KEY atau API_KEY wajib diisi")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()