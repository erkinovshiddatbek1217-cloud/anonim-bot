"""Tarixiy xarita qatlamlari (vaqt slayderi arxitekturasi)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select

from app.api.deps import DbSession, EditorUser
from app.models import MapSnapshot
from app.schemas.geo import (
    MapSnapshotCreate,
    MapSnapshotRead,
    MapSnapshotSummary,
    MapSnapshotUpdate,
)

router = APIRouter(prefix="/map-snapshots", tags=["tarixiy xarita qatlamlari"])


@router.get("", response_model=list[MapSnapshotSummary], summary="Qatlamlar ro'yxati")
def list_snapshots(db: DbSession, published_only: bool = True) -> list[MapSnapshotSummary]:
    """Og'ir GeoJSON'siz ro'yxat — vaqt slayderi shu ro'yxatga tayanadi.

    GeoJSON ustuni o'qilmaydi; uning mavjudligi bazada `IS NOT NULL` orqali
    hisoblanadi, shuning uchun katta qatlamlar ham ro'yxatni sekinlashtirmaydi.
    """
    stmt = (
        select(
            MapSnapshot.id,
            MapSnapshot.name,
            MapSnapshot.year,
            MapSnapshot.description,
            MapSnapshot.attribution,
            MapSnapshot.is_published,
            MapSnapshot.geojson.isnot(None).label("has_geometry"),
        )
        .order_by(MapSnapshot.year)
    )
    if published_only:
        stmt = stmt.where(MapSnapshot.is_published.is_(True))
    return [MapSnapshotSummary.model_validate(row, from_attributes=True) for row in db.execute(stmt)]


@router.get("/at", response_model=MapSnapshotRead | None, summary="Yilga mos qatlam")
def snapshot_at_year(
    db: DbSession, year: int = Query(ge=-5000, le=3000)
) -> MapSnapshot | None:
    """Berilgan yildan oshmaydigan eng yaqin e'lon qilingan qatlamni qaytaradi.

    Qatlam topilmasa `null` qaytadi — frontend zamonaviy chegaralarni ko'rsatadi.
    """
    return db.scalars(
        select(MapSnapshot)
        .where(MapSnapshot.is_published.is_(True), MapSnapshot.year <= year)
        .order_by(MapSnapshot.year.desc())
        .limit(1)
    ).one_or_none()


@router.get("/{snapshot_id}", response_model=MapSnapshotRead, summary="Qatlam (to'liq)")
def get_snapshot(db: DbSession, snapshot_id: int) -> MapSnapshot:
    snapshot = db.get(MapSnapshot, snapshot_id)
    if snapshot is None:
        raise HTTPException(status_code=404, detail="Xarita qatlami topilmadi.")
    return snapshot


@router.post(
    "",
    response_model=MapSnapshotRead,
    status_code=status.HTTP_201_CREATED,
    summary="Qatlam yaratish",
)
def create_snapshot(db: DbSession, _: EditorUser, payload: MapSnapshotCreate) -> MapSnapshot:
    snapshot = MapSnapshot(**payload.model_dump())
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    return snapshot


@router.patch("/{snapshot_id}", response_model=MapSnapshotRead, summary="Qatlamni tahrirlash")
def update_snapshot(
    db: DbSession, _: EditorUser, snapshot_id: int, payload: MapSnapshotUpdate
) -> MapSnapshot:
    snapshot = db.get(MapSnapshot, snapshot_id)
    if snapshot is None:
        raise HTTPException(status_code=404, detail="Xarita qatlami topilmadi.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(snapshot, field, value)
    db.commit()
    db.refresh(snapshot)
    return snapshot


@router.delete(
    "/{snapshot_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Qatlamni o'chirish"
)
def delete_snapshot(db: DbSession, _: EditorUser, snapshot_id: int) -> None:
    snapshot = db.get(MapSnapshot, snapshot_id)
    if snapshot is None:
        raise HTTPException(status_code=404, detail="Xarita qatlami topilmadi.")
    db.delete(snapshot)
    db.commit()
