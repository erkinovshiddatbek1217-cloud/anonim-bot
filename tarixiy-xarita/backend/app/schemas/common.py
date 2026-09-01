"""Umumiy sxema yordamchilari."""

from __future__ import annotations

from typing import Annotated, Any, TypeVar

from pydantic import BaseModel, BeforeValidator, ConfigDict

from app.core.blocks import clean_text, sanitize_blocks

T = TypeVar("T")


def _sanitize_blocks(value: Any) -> Any:
    return sanitize_blocks(value)


def _clean_optional_text(value: Any) -> Any:
    if value is None:
        return None
    return clean_text(value)


def _clean_tags(value: Any) -> Any:
    if value is None:
        return []
    if isinstance(value, str):
        value = [part.strip() for part in value.split(",")]
    if not isinstance(value, list):
        return []
    tags = [clean_text(tag, max_length=60) for tag in value[:40]]
    return [tag for tag in tags if tag]


#: Tozalangan boy kontent bloklari.
ContentBlocks = Annotated[list[dict[str, Any]], BeforeValidator(_sanitize_blocks)]
#: HTML'dan tozalangan ixtiyoriy matn.
SafeText = Annotated[str | None, BeforeValidator(_clean_optional_text)]
#: Teglar ro'yxati.
TagList = Annotated[list[str], BeforeValidator(_clean_tags)]


class ORMModel(BaseModel):
    """ORM obyektlaridan o'qiy oladigan asosiy sxema."""

    model_config = ConfigDict(from_attributes=True)
