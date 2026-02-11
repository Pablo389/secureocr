# core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        env_prefix="SECUREOCR_",
    )

    APP_NAME: str = "secureocr"
    ENV: str = "dev"  # dev | test | prod
    DATABASE_URL: str = "postgresql+psycopg2://secureocr:secureocr@localhost:5432/secureocr"

settings = Settings()
