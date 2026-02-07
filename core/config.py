# core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True)

    APP_NAME: str = "secureocr"
    DATABASE_URL: str = "postgresql+psycopg2://secureocr:secureocr@localhost:5432/secureocr"
    # en dev puedes empezar con sqlite:
    # DATABASE_URL: str = "sqlite:///./secureocr.db"

settings = Settings()
