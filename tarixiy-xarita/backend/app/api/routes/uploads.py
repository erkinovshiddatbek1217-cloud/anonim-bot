"""Rasm yuklash endpointi."""

from __future__ import annotations

import secrets
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.api.deps import DbSession, EditorUser
from app.core.blocks import clean_text
from app.core.config import settings
from app.models import Image
from app.schemas.content import ImageRead

router = APIRouter(prefix="/uploads", tags=["yuklash"])

#: Faqat rastr rasm formatlari. Kengaytma content-type bo'yicha belgilanadi —
#: foydalanuvchi yuborgan fayl nomiga ishonmaymiz (path traversal xavfi).
#: SVG ataylab qo'llab-quvvatlanmaydi: u ichida skript bo'lishi va bir xil
#: domendan berilganda XSS'ga olib kelishi mumkin.
ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}

#: Fayl imzosi (magic bytes) — content-type sarlavhasini qo'shimcha tekshirish.
_SIGNATURES: dict[str, tuple[bytes, ...]] = {
    ".jpg": (b"\xff\xd8\xff",),
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".gif": (b"GIF87a", b"GIF89a"),
    ".webp": (b"RIFF",),
}


@router.post(
    "/image",
    response_model=ImageRead,
    status_code=status.HTTP_201_CREATED,
    summary="Rasm yuklash",
)
async def upload_image(
    db: DbSession,
    _: EditorUser,
    file: UploadFile = File(...),
    country_id: int | None = Form(default=None),
    title: str | None = Form(default=None),
    caption: str | None = Form(default=None),
    credit: str | None = Form(default=None),
    kind: str = Form(default="general"),
) -> Image:
    extension = ALLOWED_TYPES.get((file.content_type or "").lower())
    if extension is None:
        raise HTTPException(
            status_code=415,
            detail="Faqat JPEG, PNG, WEBP yoki GIF formatidagi rasmlar qabul qilinadi.",
        )

    payload = await file.read(settings.max_upload_bytes + 1)
    if len(payload) > settings.max_upload_bytes:
        limit_mb = settings.max_upload_bytes // (1024 * 1024)
        raise HTTPException(status_code=413, detail=f"Fayl hajmi {limit_mb} MB dan oshmasligi kerak.")
    if not payload:
        raise HTTPException(status_code=400, detail="Bo'sh fayl yuborildi.")
    if not any(payload.startswith(prefix) for prefix in _SIGNATURES[extension]):
        raise HTTPException(status_code=415, detail="Fayl mazmuni rasm formatiga mos emas.")

    stored_name = f"{secrets.token_hex(16)}{extension}"
    destination: Path = settings.media_dir / stored_name
    destination.write_bytes(payload)

    image = Image(
        url=f"/media/{stored_name}",
        filename=stored_name,
        country_id=country_id,
        title=clean_text(title, max_length=255) or None,
        caption=clean_text(caption, max_length=2000) or None,
        credit=clean_text(credit, max_length=255) or None,
        kind=clean_text(kind, max_length=40) or "general",
    )
    db.add(image)
    db.commit()
    db.refresh(image)
    return image
