"""Strukturaviy kontent bloklari va ularni tozalash (sanitizatsiya).

Nima uchun HTML emas, blok?
--------------------------
Tarixiy kontent bazada HTML satri sifatida emas, balki **strukturaviy JSON
bloklar** ro'yxati sifatida saqlanadi. Bu:

* XSS xavfini konstruktiv ravishda yo'q qiladi — frontend hech qachon
  `dangerouslySetInnerHTML` ishlatmaydi, har bir blok o'z React komponentiga
  aylanadi;
* bir xil kontentni turli joyda (panel, projektor rejimi, chop etish) turlicha
  ko'rsatish imkonini beradi;
* kelajakda yangi blok turini qo'shish uchun faqat bitta komponent yozish
  kifoya.

Matn ichida yengil inline formatlash qo'llab-quvvatlanadi:
``**qalin**``, ``*kursiv*``, ``[matn](https://havola)``.
"""

from __future__ import annotations

import re
from typing import Any

import bleach

#: Blok turi -> ruxsat etilgan maydonlar.
BLOCK_FIELDS: dict[str, set[str]] = {
    "heading": {"text", "level"},
    "paragraph": {"text"},
    "quote": {"text", "attribution"},
    "list": {"style", "items"},
    "fact": {"title", "text"},
    "note": {"variant", "text"},
    "timeline": {"title", "items"},
    "table": {"caption", "headers", "rows"},
    "image": {"url", "alt", "caption", "credit"},
    "gallery": {"items"},
    "source": {"text", "url"},
    "divider": set(),
}

ALLOWED_BLOCK_TYPES = frozenset(BLOCK_FIELDS)

MAX_BLOCKS = 500
MAX_TEXT_LENGTH = 20_000
MAX_ITEMS = 200

_SAFE_URL = re.compile(r"^(https?://|/|data:image/(png|jpe?g|gif|webp|svg\+xml);base64,)", re.I)


class BlockValidationError(ValueError):
    """Kontent bloklari noto'g'ri tuzilganda ko'tariladi."""


def clean_text(value: Any, *, max_length: int = MAX_TEXT_LENGTH) -> str:
    """HTML teglarini butunlay olib tashlaydi va uzunlikni cheklaydi."""
    if value is None:
        return ""
    text = str(value)
    text = bleach.clean(text, tags=[], attributes={}, strip=True)
    return text[:max_length].strip()


def clean_url(value: Any) -> str:
    """Faqat http(s), ichki `/media/...` yoki data:image URL'lariga ruxsat."""
    if not value:
        return ""
    url = str(value).strip()
    if not _SAFE_URL.match(url):
        return ""
    return url[:2048]


def _clean_str_list(value: Any, limit: int = MAX_ITEMS) -> list[str]:
    if not isinstance(value, list):
        return []
    return [clean_text(item, max_length=2000) for item in value[:limit]]


def sanitize_block(raw: Any) -> dict[str, Any] | None:
    """Bitta blokni tekshiradi va tozalaydi. Yaroqsiz bo'lsa `None` qaytaradi."""
    if not isinstance(raw, dict):
        return None
    block_type = str(raw.get("type", "")).strip().lower()
    if block_type not in ALLOWED_BLOCK_TYPES:
        return None

    block: dict[str, Any] = {"type": block_type}

    if block_type == "heading":
        block["text"] = clean_text(raw.get("text"), max_length=300)
        try:
            level = int(raw.get("level", 2))
        except (TypeError, ValueError):
            level = 2
        block["level"] = min(max(level, 2), 4)
        if not block["text"]:
            return None

    elif block_type in ("paragraph", "quote", "fact", "note", "source"):
        block["text"] = clean_text(raw.get("text"))
        if block_type == "quote":
            block["attribution"] = clean_text(raw.get("attribution"), max_length=300)
        elif block_type == "fact":
            block["title"] = clean_text(raw.get("title"), max_length=200) or "Muhim fakt"
        elif block_type == "note":
            variant = str(raw.get("variant", "info")).lower()
            block["variant"] = variant if variant in ("info", "warning", "success") else "info"
        elif block_type == "source":
            block["url"] = clean_url(raw.get("url"))
        if not block["text"]:
            return None

    elif block_type == "list":
        style = str(raw.get("style", "bullet")).lower()
        block["style"] = style if style in ("bullet", "number") else "bullet"
        block["items"] = [item for item in _clean_str_list(raw.get("items")) if item]
        if not block["items"]:
            return None

    elif block_type == "timeline":
        block["title"] = clean_text(raw.get("title"), max_length=200)
        items: list[dict[str, str]] = []
        for item in raw.get("items", [])[:MAX_ITEMS] if isinstance(raw.get("items"), list) else []:
            if not isinstance(item, dict):
                continue
            entry = {
                "year": clean_text(item.get("year"), max_length=80),
                "title": clean_text(item.get("title"), max_length=300),
                "text": clean_text(item.get("text"), max_length=4000),
            }
            if entry["title"] or entry["text"]:
                items.append(entry)
        block["items"] = items
        if not items:
            return None

    elif block_type == "table":
        block["caption"] = clean_text(raw.get("caption"), max_length=300)
        block["headers"] = _clean_str_list(raw.get("headers"), limit=30)
        rows_raw = raw.get("rows") if isinstance(raw.get("rows"), list) else []
        block["rows"] = [_clean_str_list(row, limit=30) for row in rows_raw[:MAX_ITEMS]]
        if not block["headers"] and not block["rows"]:
            return None

    elif block_type == "image":
        block["url"] = clean_url(raw.get("url"))
        block["alt"] = clean_text(raw.get("alt"), max_length=300)
        block["caption"] = clean_text(raw.get("caption"), max_length=600)
        block["credit"] = clean_text(raw.get("credit"), max_length=300)
        if not block["url"]:
            return None

    elif block_type == "gallery":
        items = []
        raw_items = raw.get("items") if isinstance(raw.get("items"), list) else []
        for item in raw_items[:MAX_ITEMS]:
            if not isinstance(item, dict):
                continue
            url = clean_url(item.get("url"))
            if not url:
                continue
            items.append(
                {
                    "url": url,
                    "caption": clean_text(item.get("caption"), max_length=600),
                    "credit": clean_text(item.get("credit"), max_length=300),
                }
            )
        block["items"] = items
        if not items:
            return None

    return block


def sanitize_blocks(raw: Any) -> list[dict[str, Any]]:
    """Bloklar ro'yxatini tozalaydi. Yaroqsiz bloklar tashlab yuboriladi."""
    if raw in (None, ""):
        return []
    if not isinstance(raw, list):
        raise BlockValidationError("Kontent bloklari ro'yxat ko'rinishida bo'lishi kerak.")
    if len(raw) > MAX_BLOCKS:
        raise BlockValidationError(f"Bloklar soni {MAX_BLOCKS} tadan oshmasligi kerak.")
    cleaned = [sanitize_block(item) for item in raw]
    return [block for block in cleaned if block is not None]


def blocks_to_plain_text(blocks: Any, limit: int = 4000) -> str:
    """Qidiruv indeksi va qisqa tavsif uchun bloklardan sof matn ajratadi."""
    if not isinstance(blocks, list):
        return ""
    parts: list[str] = []
    for block in blocks:
        if not isinstance(block, dict):
            continue
        for key in ("title", "text", "caption", "attribution"):
            value = block.get(key)
            if isinstance(value, str) and value:
                parts.append(value)
        items = block.get("items")
        if isinstance(items, list):
            for item in items:
                if isinstance(item, str):
                    parts.append(item)
                elif isinstance(item, dict):
                    parts.extend(
                        str(item[key]) for key in ("year", "title", "text", "caption") if item.get(key)
                    )
        rows = block.get("rows")
        if isinstance(rows, list):
            for row in rows:
                if isinstance(row, list):
                    parts.extend(str(cell) for cell in row)
    return " ".join(parts)[:limit]
