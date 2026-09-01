"""Global qidiruv va statistika."""

from __future__ import annotations

from fastapi import APIRouter, Query
from sqlalchemy import func, or_, select

from app.api.deps import DbSession
from app.api.routes.countries import countries_with_content_ids
from app.core.blocks import blocks_to_plain_text
from app.models import (
    Article,
    Country,
    HistoricalEvent,
    HistoricalFigure,
    HistoricalPeriod,
    Image,
    MapSnapshot,
    Source,
)
from app.schemas.search import SearchHit, SearchResponse, StatsResponse

router = APIRouter(tags=["qidiruv"])


def _year_label(start: int | None, end: int | None) -> str | None:
    """Yillarni o'zbekcha ko'rinishga o'giradi (manfiy — mil.avv.)."""

    def fmt(year: int) -> str:
        return f"mil.avv. {abs(year)}" if year < 0 else str(year)

    if start is None and end is None:
        return None
    if start is not None and end is not None and start != end:
        return f"{fmt(start)}–{fmt(end)}"
    value = start if start is not None else end
    return f"{fmt(value)}-yil" if value is not None else None


@router.get("/search", response_model=SearchResponse, summary="Global qidiruv")
def search(
    db: DbSession,
    q: str = Query(min_length=1, max_length=200),
    limit: int = Query(default=8, ge=1, le=50),
) -> SearchResponse:
    """Davlatlar, shaxslar, voqealar, maqolalar va davrlar bo'yicha qidiradi."""
    term = f"%{q.strip()}%"
    response = SearchResponse(query=q.strip(), total=0)

    countries = db.scalars(
        select(Country)
        .where(
            or_(
                Country.name.ilike(term),
                Country.name_en.ilike(term),
                Country.official_name.ilike(term),
                Country.capital.ilike(term),
            )
        )
        .order_by(Country.name)
        .limit(limit)
    ).all()
    response.countries = [
        SearchHit(
            kind="country",
            id=country.id,
            title=country.name,
            subtitle=country.capital,
            snippet=country.short_description,
            country_id=country.id,
            country_name=country.name,
            country_map_id=country.map_id,
        )
        for country in countries
    ]

    figures = db.scalars(
        select(HistoricalFigure)
        .join(Country, HistoricalFigure.country_id == Country.id)
        .where(
            HistoricalFigure.is_published.is_(True),
            or_(
                HistoricalFigure.name.ilike(term),
                HistoricalFigure.role.ilike(term),
                HistoricalFigure.summary.ilike(term),
            ),
        )
        .order_by(HistoricalFigure.birth_year)
        .limit(limit)
    ).all()
    response.figures = [
        SearchHit(
            kind="figure",
            id=figure.id,
            title=figure.name,
            subtitle=figure.role,
            snippet=figure.summary or blocks_to_plain_text(figure.biography, limit=200),
            country_id=figure.country_id,
            country_name=figure.country.name if figure.country else None,
            country_map_id=figure.country.map_id if figure.country else None,
            year_label=_year_label(figure.birth_year, figure.death_year),
        )
        for figure in figures
    ]

    events = db.scalars(
        select(HistoricalEvent)
        .where(
            HistoricalEvent.is_published.is_(True),
            or_(
                HistoricalEvent.title.ilike(term),
                HistoricalEvent.summary.ilike(term),
            ),
        )
        .order_by(HistoricalEvent.start_year)
        .limit(limit)
    ).all()
    response.events = [
        SearchHit(
            kind="event",
            id=event.id,
            title=event.title,
            subtitle=event.date_text or _year_label(event.start_year, event.end_year),
            snippet=event.summary or blocks_to_plain_text(event.content, limit=200),
            country_id=event.country_id,
            country_name=event.country.name if event.country else None,
            country_map_id=event.country.map_id if event.country else None,
            year_label=_year_label(event.start_year, event.end_year),
        )
        for event in events
    ]

    articles = db.scalars(
        select(Article)
        .where(
            Article.is_published.is_(True),
            or_(Article.title.ilike(term), Article.summary.ilike(term)),
        )
        .order_by(Article.sort_order)
        .limit(limit)
    ).all()
    response.articles = [
        SearchHit(
            kind="article",
            id=article.id,
            title=article.title,
            subtitle=article.country.name if article.country else None,
            snippet=article.summary or blocks_to_plain_text(article.content, limit=200),
            country_id=article.country_id,
            country_name=article.country.name if article.country else None,
            country_map_id=article.country.map_id if article.country else None,
        )
        for article in articles
    ]

    periods = db.scalars(
        select(HistoricalPeriod)
        .where(or_(HistoricalPeriod.name.ilike(term), HistoricalPeriod.description.ilike(term)))
        .order_by(HistoricalPeriod.start_year)
        .limit(limit)
    ).all()
    response.periods = [
        SearchHit(
            kind="period",
            id=period.id,
            title=period.name,
            subtitle=period.country.name if period.country else "Umumiy davr",
            snippet=period.description,
            country_id=period.country_id,
            country_name=period.country.name if period.country else None,
            country_map_id=period.country.map_id if period.country else None,
            year_label=_year_label(period.start_year, period.end_year),
        )
        for period in periods
    ]

    response.total = sum(
        len(group)
        for group in (
            response.countries,
            response.figures,
            response.events,
            response.articles,
            response.periods,
        )
    )
    return response


@router.get("/stats", response_model=StatsResponse, summary="Dashboard statistikasi")
def stats(db: DbSession) -> StatsResponse:
    def count(model: type) -> int:
        return int(db.scalar(select(func.count()).select_from(model)) or 0)

    return StatsResponse(
        countries=count(Country),
        countries_with_content=len(countries_with_content_ids(db)),
        periods=count(HistoricalPeriod),
        events=count(HistoricalEvent),
        figures=count(HistoricalFigure),
        articles=count(Article),
        sources=count(Source),
        images=count(Image),
        map_snapshots=count(MapSnapshot),
    )
