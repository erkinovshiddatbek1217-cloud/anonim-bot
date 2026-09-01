"""Kontent bloklarini tozalash (sanitizatsiya) sinovlari."""

from __future__ import annotations

import pytest

from app.core.blocks import (
    BlockValidationError,
    blocks_to_plain_text,
    clean_url,
    sanitize_blocks,
)


def test_script_teglari_olib_tashlanadi() -> None:
    blocks = sanitize_blocks([{"type": "paragraph", "text": "Salom <script>alert(1)</script>"}])
    assert "<script>" not in blocks[0]["text"]
    assert blocks[0]["text"].startswith("Salom")


def test_notogri_blok_turi_tashlab_yuboriladi() -> None:
    blocks = sanitize_blocks(
        [
            {"type": "paragraph", "text": "Yaroqli"},
            {"type": "iframe", "src": "https://misol.uz"},
            "matn",
            None,
        ]
    )
    assert [block["type"] for block in blocks] == ["paragraph"]


def test_bosh_matnli_bloklar_saqlanmaydi() -> None:
    assert sanitize_blocks([{"type": "paragraph", "text": "   "}]) == []
    assert sanitize_blocks([{"type": "heading", "text": ""}]) == []


def test_sarlavha_darajasi_chegaralanadi() -> None:
    blocks = sanitize_blocks([{"type": "heading", "text": "Nom", "level": 9}])
    assert blocks[0]["level"] == 4
    blocks = sanitize_blocks([{"type": "heading", "text": "Nom", "level": "x"}])
    assert blocks[0]["level"] == 2


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://misol.uz/rasm.png", "https://misol.uz/rasm.png"),
        ("/media/abc.jpg", "/media/abc.jpg"),
        ("javascript:alert(1)", ""),
        ("data:text/html;base64,PHNjcmlwdD4=", ""),
        ("", ""),
    ],
)
def test_xavfli_havolalar_rad_etiladi(url: str, expected: str) -> None:
    assert clean_url(url) == expected


def test_jadval_va_xronologiya_tuzilishi() -> None:
    blocks = sanitize_blocks(
        [
            {"type": "table", "headers": ["A", "B"], "rows": [["1", "2"]], "caption": "Izoh"},
            {
                "type": "timeline",
                "title": "Bosqichlar",
                "items": [{"year": "1370", "title": "Amir Temur", "text": "Hokimiyat"}],
            },
        ]
    )
    assert blocks[0]["rows"] == [["1", "2"]]
    assert blocks[1]["items"][0]["year"] == "1370"


def test_royxat_boolmasa_xato() -> None:
    with pytest.raises(BlockValidationError):
        sanitize_blocks({"type": "paragraph"})


def test_qidiruv_uchun_sof_matn() -> None:
    text = blocks_to_plain_text(
        [
            {"type": "heading", "text": "Sarlavha"},
            {"type": "list", "items": ["birinchi", "ikkinchi"]},
            {"type": "table", "rows": [["katak"]]},
        ]
    )
    assert "Sarlavha" in text and "birinchi" in text and "katak" in text
