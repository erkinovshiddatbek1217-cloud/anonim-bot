"""Sayt sozlamalari (kalit/qiymat)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.api.deps import DbSession, EditorUser
from app.core.config import settings as app_settings
from app.models import Setting

router = APIRouter(prefix="/settings", tags=["sozlamalar"])

#: Standart sozlamalar — baza bo'sh bo'lsa ham interfeys to'g'ri ishlaydi.
DEFAULTS: dict[str, Any] = {
    "site_title": app_settings.app_name,
    "site_subtitle": "Interaktiv tarixiy xarita platformasi",
    "author": app_settings.app_author,
    "footer_note": f"© 2026 {app_settings.app_name} · Muallif: {app_settings.app_author}",
    "default_projection": "naturalEarth",
    "default_theme": "dark",
    "timeline_enabled": True,
}


class SettingWrite(BaseModel):
    value: Any = None
    label: str | None = Field(default=None, max_length=200)


@router.get("", response_model=dict[str, Any], summary="Sozlamalar")
def read_settings(db: DbSession) -> dict[str, Any]:
    values = dict(DEFAULTS)
    for setting in db.scalars(select(Setting)):
        values[setting.key] = setting.value
    return values


@router.put("/{key}", response_model=dict[str, Any], summary="Sozlamani saqlash")
def write_setting(db: DbSession, _: EditorUser, key: str, payload: SettingWrite) -> dict[str, Any]:
    if len(key) > 80:
        raise HTTPException(status_code=400, detail="Kalit juda uzun.")
    setting = db.get(Setting, key)
    if setting is None:
        setting = Setting(key=key)
        db.add(setting)
    setting.value = payload.value
    if payload.label is not None:
        setting.label = payload.label
    db.commit()
    return {"key": key, "value": setting.value}
