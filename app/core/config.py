from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    APP_NAME: str = "Automatic Essay Scoring API"
    APP_VERSION: str = "1.1.0"
    API_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "sqlite:///./test.db"
    MODEL_PATH: str = "model/cc.id.300.vec"
    MODEL_LIMIT: int = 30000

    # Required for all protected endpoints.
    API_KEY: str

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


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()