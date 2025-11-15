# app/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings - loaded from .env file
    All sensitive data must be in .env, NOT here!
    """

    # ============================================================
    # PROJECT INFO
    # ============================================================
    PROJECT_NAME: str = "Blog API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = False

    # ============================================================
    # DATABASE
    # ============================================================
    DATABASE_URL: str
    DATABASE_URL_LOCAL: str | None = None

    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str

    # ============================================================
    # JWT / SECURITY
    # ============================================================
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_MINUTES:int = 10080

    # ============================================================
    # FIRST SUPERUSER
    # ============================================================
    FIRST_SUPERUSER_USERNAME: str = "admin"
    FIRST_SUPERUSER_EMAIL: str = "admin@example.com"
    FIRST_SUPERUSER_PASSWORD: str

    # ============================================================
    # CORS
    # ============================================================
    BACKEND_CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:5173"  # Vite default
    ]

    # ============================================================
    # PAGINATION
    # ============================================================
    DEFAULT_PAGE_SIZE: int = 10
    MAX_PAGE_SIZE: int = 100

    # ============================================================
    # EMAIL (Optional - gelecekte kullanılabilir)
    # ============================================================
    MAIL_USERNAME: str | None = None
    MAIL_PASSWORD: str | None = None
    MAIL_FROM: str | None = None
    MAIL_PORT: int = 587
    MAIL_SERVER: str | None = None
    MAIL_FROM_NAME: str | None = None
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    USE_CREDENTIALS: bool = True
    VALIDATE_CERTS: bool = True

    # ============================================================
    # REDIS (Optional - gelecekte caching için)
    # ============================================================
    REDIS_URL: str = "redis://localhost:6379/0"

    # ============================================================
    # DOMAIN
    # ============================================================
    DOMAIN: str = "localhost"

    # ============================================================
    # PYDANTIC CONFIG
    # ============================================================
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"  # .env'deki fazla değişkenleri yok say
    )


# ============================================================
# GLOBAL SETTINGS INSTANCE
# ============================================================
settings = Settings()


# ============================================================
# CELERY CONFIG (Optional - gelecekte background tasks için)
# ============================================================
broker_url = settings.REDIS_URL
result_backend = settings.REDIS_URL
broker_connection_retry_on_startup = True



