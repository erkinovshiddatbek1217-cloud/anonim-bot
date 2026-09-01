"""Davlatlar API'si — platformaning markaziy endpointi."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import distinct, or_, select
from sqlalchemy.orm import selectinload

from app.api.deps import DbSession, EditorUser
from app.models import (
    Article,
    Country,
    HistoricalEvent,
    HistoricalFigure,
)
from app.schemas.geo import (
    CountryCreate,
    CountryDetail,
    CountrySummary,
    CountryUpdate,
    MapCountry,
)

router = APIRouter(prefix="/countries", tags=["davlatlar"])

#: Panel uchun barcha bog'liq kontentni bitta so'rovda yuklaymiz (N+1 muammosidan qochish).
DETAIL_LOADERS = (
    selectinload(Country.periods),
    selectinload(Country.events).selectinload(HistoricalEvent.image),
    selectinload(Country.events).selectinload(HistoricalEvent.sources),
    selectinload(Country.figures).selectinload(HistoricalFigure.image),
    selectinload(Country.figures).selectinload(HistoricalFigure.sources),
    selectinload(Country.articles).selectinload(Article.cover_image),
    selectinload(Country.sources),
    selectinload(Country.images),
)


def countries_with_content_ids(db: DbSession) -> set[int]:
    """Kamida bitta kontent birligiga ega davlatlar to'plami.

    Xaritada "ma'lumot kiritilgan" davlatlarni ajratib ko'rsatish uchun ishlatiladi.
    Har bir davlat uchun alohida so'rov o'rniga to'rtta agregat so'rov bajariladi.
    """
    ids: set[int] = set()
    for stmt in (
        select(distinct(HistoricalEvent.country_id)),
        select(distinct(HistoricalFigure.country_id)),
        select(distinct(Article.country_id)),
    ):
        ids.update(value for value in db.scalars(stmt) if value is not None)
    for country_id, description, content in db.execute(
        select(Country.id, Country.short_description, Country.content)
    ).all():
        if description or content:
            ids.add(country_id)
    return ids


@router.get("/map", response_model=list[MapCountry], summary="Xarita uchun yengil ro'yxat")
def map_countries(db: DbSession) -> list[MapCountry]:
    """Xarita renderi uchun minimal ma'lumot: nom, qit'a, kontent belgisi."""
    with_content = countries_with_content_ids(db)
    rows = db.execute(
        select(
            Country.id,
            Country.map_id,
            Country.name,
            Country.name_en,
            Country.iso3,
            Country.continent,
        ).where(Country.is_published.is_(True))
    ).all()
    return [
        MapCountry(
            id=row.id,
            map_id=row.map_id,
            name=row.name,
            name_en=row.name_en,
            iso3=row.iso3,
            continent=row.continent,
            has_content=row.id in with_content,
        )
        for row in rows
    ]


@router.get("/continents", response_model=list[str], summary="Qit'alar ro'yxati")
def list_continents(db: DbSession) -> list[str]:
    values = db.scalars(
        select(distinct(Country.continent))
        .where(Country.continent.isnot(None))
        .order_by(Country.continent)
    )
    return [value for value in values if value]


@router.get("", response_model=list[CountrySummary], summary="Davlatlar ro'yxati")
def list_countries(
    db: DbSession,
    q: str | None = Query(default=None, max_length=200),
    continent: str | None = None,
    only_with_content: bool = False,
    limit: int = Query(default=300, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
) -> list[CountrySummary]:
    stmt = select(Country)
    if continent:
        stmt = stmt.where(Country.continent == continent)
    if q:
        term = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Country.name.ilike(term),
                Country.name_en.ilike(term),
                Country.capital.ilike(term),
                Country.official_name.ilike(term),
            )
        )
    rows = list(db.scalars(stmt.order_by(Country.sort_order, Country.name).limit(limit).offset(offset)))
    with_content = countries_with_content_ids(db)
    result: list[CountrySummary] = []
    for country in rows:
        if only_with_content and country.id not in with_content:
            continue
        summary = CountrySummary.model_validate(country)
        summary.has_content = country.id in with_content
        result.append(summary)
    return result


def _load_detail(db: DbSession, *, country_id: int | None = None, map_id: str | None = None) -> Country:
    stmt = select(Country).options(*DETAIL_LOADERS)
    if country_id is not None:
        stmt = stmt.where(Country.id == country_id)
    else:
        stmt = stmt.where(Country.map_id == map_id)
    country = db.scalars(stmt).unique().one_or_none()
    if country is None:
        raise HTTPException(status_code=404, detail="Ma'lumot topilmadi.")
    return country


@router.get(
    "/by-map-id/{map_id}",
    response_model=CountryDetail,
    summary="Xarita ID bo'yicha davlat",
)
def get_country_by_map_id(db: DbSession, map_id: str) -> Country:
    """Xaritadagi hududni bosganda chaqiriladigan endpoint."""
    return _load_detail(db, map_id=map_id)


@router.get("/{country_id}", response_model=CountryDetail, summary="Davlat (to'liq)")
def get_country(db: DbSession, country_id: int) -> Country:
    return _load_detail(db, country_id=country_id)


@router.post(
    "",
    response_model=CountryDetail,
    status_code=status.HTTP_201_CREATED,
    summary="Davlat yaratish",
)
def create_country(db: DbSession, _: EditorUser, payload: CountryCreate) -> Country:
    if db.scalar(select(Country).where(Country.map_id == payload.map_id)):
        raise HTTPException(
            status_code=409, detail=f"'{payload.map_id}' xarita kodli davlat allaqachon mavjud."
        )
    country = Country(**payload.model_dump())
    db.add(country)
    db.commit()
    db.refresh(country)
    return _load_detail(db, country_id=country.id)


@router.patch("/{country_id}", response_model=CountryDetail, summary="Davlatni tahrirlash")
def update_country(
    db: DbSession, _: EditorUser, country_id: int, payload: CountryUpdate
) -> Country:
    country = db.get(Country, country_id)
    if country is None:
        raise HTTPException(status_code=404, detail="Davlat topilmadi.")
    data: dict[str, Any] = payload.model_dump(exclude_unset=True)
    new_map_id = data.get("map_id")
    if new_map_id and new_map_id != country.map_id:
        clash = db.scalar(select(Country).where(Country.map_id == new_map_id))
        if clash is not None:
            raise HTTPException(status_code=409, detail="Bu xarita kodi band.")
    for field, value in data.items():
        setattr(country, field, value)
    db.commit()
    return _load_detail(db, country_id=country.id)


@router.delete(
    "/{country_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Davlatni o'chirish"
)
def delete_country(db: DbSession, _: EditorUser, country_id: int) -> None:
    country = db.get(Country, country_id)
    if country is None:
        raise HTTPException(status_code=404, detail="Davlat topilmadi.")
    db.delete(country)
    db.commit()
