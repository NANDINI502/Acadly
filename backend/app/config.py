from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./acadly.db"
    SECRET_KEY: str = "default-secret-key-for-dev"
    RESEND_API_KEY: str = ""
    OLLAMA_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "daa-llm"
    FRONTEND_URL: str = "https://acadly-tau.vercel.app"
    FAISS_INDEX_PATH: str = "data/faiss_index"
    EMAIL_API_SECRET: Optional[str] = None

    # SMTP Settings
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = "acadly.notifications@gmail.com"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
