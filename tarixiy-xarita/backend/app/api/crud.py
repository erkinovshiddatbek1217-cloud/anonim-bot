"""Umumiy CRUD router generatori.

Kontent modellari (voqea, shaxs, maqola, manba, davr, rasm, kategoriya) bir xil
CRUD naqshini takrorlaydi. Har biri uchun alohida kod yozish o'rniga shu yerda
bitta generator bor: yangi model qo'shish uchun faqat sxemalarni berish kifoya.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import DbSession, EditorUser
from app.db.base import Base
from app.models import Source

ListFilter = Callable[[Any, dict[str, Any]], Any]


def _apply_source_links(db: Session, obj: Any, source_ids: Sequence[int] | None) -> None:
    """`source_ids` maydonini haqiqiy Source obyektlariga bog'laydi."""
    if source_ids is None:
        return
    if not source_ids:
        obj.sources = []
        return
    sources = list(db.scalars(select(Source).where(Source.id.in_(list(source_ids)))))
    found = {source.id for source in sources}
    missing = [sid for sid in source_ids if sid not in found]
    if missing:
        raise HTTPException(status_code=400, detail=f"Manba topilmadi: {missing}")
    obj.sources = sources


def build_crud_router(
    *,
    prefix: str,
    tags: list[str],
    model: type[Base],
    read_schema: type[BaseModel],
    create_schema: type[BaseModel],
    update_schema: type[BaseModel],
    order_by: Sequence[Any],
    entity_label: str,
    list_filters: ListFilter | None = None,
    supports_sources: bool = False,
) -> APIRouter:
    """Bitta model uchun to'liq CRUD routerini quradi.

    O'qish (GET) — ochiq; yozish (POST/PATCH/DELETE) — muharrir huquqini talab qiladi.
    """
    router = APIRouter(prefix=prefix, tags=tags)

    def _get_or_404(db: Session, item_id: int) -> Any:
        obj = db.get(model, item_id)
        if obj is None:
            raise HTTPException(status_code=404, detail=f"{entity_label} topilmadi.")
        return obj

    @router.get("", response_model=list[read_schema], summary=f"{entity_label}lar ro'yxati")
    def list_items(  # type: ignore[misc]
        db: DbSession,
        country_id: int | None = None,
        period_id: int | None = None,
        q: str | None = Query(default=None, max_length=200),
        limit: int = Query(default=200, ge=1, le=1000),
        offset: int = Query(default=0, ge=0),
    ) -> Any:
        stmt = select(model)
        params = {"country_id": country_id, "period_id": period_id, "q": q}
        if list_filters is not None:
            stmt = list_filters(stmt, params)
        return list(db.scalars(stmt.order_by(*order_by).limit(limit).offset(offset)))

    @router.get("/{item_id}", response_model=read_schema, summary=f"{entity_label} (bitta)")
    def get_item(db: DbSession, item_id: int) -> Any:  # type: ignore[misc]
        return _get_or_404(db, item_id)

    def create_item(db: DbSession, _: EditorUser, payload) -> Any:  # noqa: ANN001
        data = payload.model_dump()
        source_ids = data.pop("source_ids", None) if supports_sources else None
        obj = model(**data)
        db.add(obj)
        if supports_sources:
            _apply_source_links(db, obj, source_ids)
        db.commit()
        db.refresh(obj)
        return obj

    def update_item(db: DbSession, _: EditorUser, item_id: int, payload) -> Any:  # noqa: ANN001
        obj = _get_or_404(db, item_id)
        data = payload.model_dump(exclude_unset=True)
        source_ids = data.pop("source_ids", None) if supports_sources else None
        for field, value in data.items():
            setattr(obj, field, value)
        if supports_sources:
            _apply_source_links(db, obj, source_ids)
        db.commit()
        db.refresh(obj)
        return obj

    def delete_item(db: DbSession, _: EditorUser, item_id: int) -> None:
        db.delete(_get_or_404(db, item_id))
        db.commit()

    # Modul boshida `from __future__ import annotations` yoqilgani uchun manbadagi
    # annotatsiyalar satrga aylanadi va FastAPI lokal `create_schema` nomini
    # yechaolmaydi (natijada body query parametr sifatida talqin qilinardi).
    # Shuning uchun sxema turini annotatsiyaga bevosita obyekt sifatida yozamiz.
    create_item.__annotations__["payload"] = create_schema
    update_item.__annotations__["payload"] = update_schema

    router.post(
        "",
        response_model=read_schema,
        status_code=status.HTTP_201_CREATED,
        summary=f"{entity_label} yaratish",
    )(create_item)
    router.patch(
        "/{item_id}", response_model=read_schema, summary=f"{entity_label} tahrirlash"
    )(update_item)
    router.delete(
        "/{item_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        summary=f"{entity_label} o'chirish",
    )(delete_item)

    return router
