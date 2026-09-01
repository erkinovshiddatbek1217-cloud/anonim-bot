"""Matn yordamchilari."""

from __future__ import annotations

import re
import unicodedata

#: Lotin yozuvidagi o'zbek harflarini ASCII'ga o'girish jadvali.
_TRANSLIT = {
    "ʻ": "", "ʼ": "", "'": "", "`": "", "‘": "", "’": "",
    "ў": "o", "Ў": "O", "қ": "q", "Қ": "Q", "ғ": "g", "Ғ": "G", "ҳ": "h", "Ҳ": "H",
}


def slugify(value: str, *, max_length: int = 120) -> str:
    """URL uchun xavfsiz slug hosil qiladi."""
    text = "".join(_TRANSLIT.get(char, char) for char in value)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:max_length] or "element"
