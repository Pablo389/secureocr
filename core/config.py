# core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        env_prefix="SECUREOCR_",
    )

    APP_NAME: str
    ENV: str  # dev | test | prod
    DATABASE_URL: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str

    S3_ENDPOINT: str
    S3_ACCESS_KEY: str
    S3_SECRET_KEY: str
    S3_BUCKET: str
    S3_REGION: str
    S3_SECURE: bool

    REDIS_BROKER_URL: str
    WORKER_ROLE: str  = "general" # "general" or "ocr"

settings = Settings()
