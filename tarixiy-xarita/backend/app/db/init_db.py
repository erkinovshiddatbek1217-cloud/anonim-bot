"""Bazani yaratish va boshlang'ich ma'lumotlarni joylash."""

from __future__ import annotations

import logging

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import Country, User, UserRole

logger = logging.getLogger("tarixiy_xarita.init")


def create_tables() -> None:
    # `app.models` import qilinganda barcha jadvallar metadata'ga ro'yxatdan o'tadi.
    Base.metadata.create_all(bind=engine)


def ensure_first_admin(db: Session) -> User | None:
    """Birinchi ishga tushirishda administrator yaratadi."""
    existing = db.scalar(select(func.count()).select_from(User))
    if existing:
        return None
    admin = User(
        username=settings.first_admin_username,
        email=settings.first_admin_email,
        full_name="Administrator",
        role=UserRole.ADMIN,
        hashed_password=hash_password(settings.first_admin_password),
    )
    db.add(admin)
    db.commit()
    logger.info("Administrator yaratildi: %s", admin.username)
    return admin


def init_database(*, seed: bool = True) -> None:
    """Jadvallarni yaratadi, administrator va demo ma'lumotlarni joylaydi.

    Idempotent: qayta chaqirilganda mavjud ma'lumotlarni buzmaydi.
    """
    create_tables()
    with SessionLocal() as db:
        ensure_first_admin(db)
        if seed and not db.scalar(select(func.count()).select_from(Country)):
            from app.db.seed import seed_all

            seed_all(db)
