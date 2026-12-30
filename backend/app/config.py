import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR.parent / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me-in-production-secret-key")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-only-change-me-in-production-jwt-key")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_MINUTES", "1440"))
    )
    JWT_ERROR_MESSAGE_KEY = "error"

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", f"sqlite:///{(BASE_DIR / 'placementor_dev.db').as_posix()}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]

    UPLOAD_FOLDER = str(BASE_DIR / os.getenv("UPLOAD_FOLDER", "uploads"))
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH_MB", "5")) * 1024 * 1024
    ALLOWED_RESUME_EXTENSIONS = {"pdf", "docx"}

    # Optional external LLM configuration
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "none").strip().lower()
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()

    @classmethod
    def llm_status(cls):
        return get_llm_status(cls.__dict__)


def get_llm_status(cfg) -> dict:
    provider = str(cfg.get("LLM_PROVIDER", "none") or "none").strip().lower()
    openai_key = str(cfg.get("OPENAI_API_KEY", "") or "").strip()
    openai_model = str(cfg.get("OPENAI_MODEL", "gpt-4o-mini") or "gpt-4o-mini").strip()
    gemini_key = str(cfg.get("GEMINI_API_KEY", "") or "").strip()
    gemini_model = str(cfg.get("GEMINI_MODEL", "gemini-2.0-flash") or "gemini-2.0-flash").strip()

    if provider == "openai" and openai_key:
        return {"configured": True, "provider": "openai", "model": openai_model}
    if provider == "gemini" and gemini_key:
        return {"configured": True, "provider": "gemini", "model": gemini_model}
    return {"configured": False, "provider": "local_fallback", "model": None}


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    JWT_SECRET_KEY = "test-jwt-secret-key-at-least-32-bytes-long"
    SECRET_KEY = "test-secret-key"
    PASSWORD_HASH_METHOD = "pbkdf2:sha256:1000"
    LLM_PROVIDER = "none"
    OPENAI_API_KEY = ""
    GEMINI_API_KEY = ""
