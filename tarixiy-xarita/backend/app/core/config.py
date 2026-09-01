"""Ilova sozlamalari (environment orqali boshqariladi)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    """Barcha sozlamalar `.env` faylidan yoki muhit o'zgaruvchilaridan o'qiladi."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "TARIXIY XARITA"
    app_author: str = "Shiddat Erkinov"
    api_prefix: str = "/api"
    debug: bool = False

    # SQLite standart — hech qanday tashqi xizmat talab qilinmaydi.
    # PostgreSQL uchun: postgresql+psycopg://user:parol@host:5432/tarixiy_xarita
    database_url: str = f"sqlite:///{BACKEND_DIR / 'tarixiy_xarita.db'}"

    secret_key: str = "CHANGE-ME-tarixiy-xarita-development-secret-key"
    access_token_expire_minutes: int = 60 * 12
    algorithm: str = "HS256"

    # Birinchi ishga tushirishda yaratiladigan administrator.
    first_admin_username: str = "admin"
    first_admin_password: str = "TarixiyXarita2026!"
    first_admin_email: str = "admin@tarixiyxarita.uz"

    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]

    media_dir: Path = BACKEND_DIR / "media"
    max_upload_bytes: int = 8 * 1024 * 1024

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.media_dir.mkdir(parents=True, exist_ok=True)
    return settings


settings = get_settings()
