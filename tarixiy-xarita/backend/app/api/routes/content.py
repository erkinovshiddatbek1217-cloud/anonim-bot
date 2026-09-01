"""Tarixiy kontent routerlari (CRUD generatoridan qurilgan)."""

from __future__ import annotations

from typing import Any

from sqlalchemy import or_

from app.api.crud import build_crud_router
from app.models import (
    Article,
    Category,
    HistoricalEvent,
    HistoricalFigure,
    HistoricalPeriod,
    Image,
    Source,
)
from app.schemas.content import (
    ArticleCreate,
    ArticleRead,
    ArticleUpdate,
    CategoryCreate,
    CategoryRead,
    CategoryUpdate,
    EventCreate,
    EventRead,
    EventUpdate,
    FigureCreate,
    FigureRead,
    FigureUpdate,
    ImageCreate,
    ImageRead,
    ImageUpdate,
    PeriodCreate,
    PeriodRead,
    PeriodUpdate,
    SourceCreate,
    SourceRead,
    SourceUpdate,
)


def _country_period_filter(stmt: Any, params: dict[str, Any]) -> Any:
    model = stmt.column_descriptions[0]["entity"]
    if params.get("country_id") is not None:
        stmt = stmt.where(model.country_id == params["country_id"])
    if params.get("period_id") is not None:
        stmt = stmt.where(model.period_id == params["period_id"])
    return stmt


def _event_filter(stmt: Any, params: dict[str, Any]) -> Any:
    stmt = _country_period_filter(stmt, params)
    if params.get("q"):
        term = f"%{params['q']}%"
        stmt = stmt.where(
            or_(HistoricalEvent.title.ilike(term), HistoricalEvent.summary.ilike(term))
        )
    return stmt


def _figure_filter(stmt: Any, params: dict[str, Any]) -> Any:
    stmt = _country_period_filter(stmt, params)
    if params.get("q"):
        term = f"%{params['q']}%"
        stmt = stmt.where(
            or_(HistoricalFigure.name.ilike(term), HistoricalFigure.summary.ilike(term))
        )
    return stmt


def _article_filter(stmt: Any, params: dict[str, Any]) -> Any:
    stmt = _country_period_filter(stmt, params)
    if params.get("q"):
        stmt = stmt.where(Article.title.ilike(f"%{params['q']}%"))
    return stmt


def _period_filter(stmt: Any, params: dict[str, Any]) -> Any:
    if params.get("country_id") is not None:
        stmt = stmt.where(HistoricalPeriod.country_id == params["country_id"])
    if params.get("q"):
        stmt = stmt.where(HistoricalPeriod.name.ilike(f"%{params['q']}%"))
    return stmt


def _source_filter(stmt: Any, params: dict[str, Any]) -> Any:
    if params.get("country_id") is not None:
        stmt = stmt.where(Source.country_id == params["country_id"])
    if params.get("q"):
        term = f"%{params['q']}%"
        stmt = stmt.where(or_(Source.title.ilike(term), Source.author.ilike(term)))
    return stmt


def _image_filter(stmt: Any, params: dict[str, Any]) -> Any:
    if params.get("country_id") is not None:
        stmt = stmt.where(Image.country_id == params["country_id"])
    if params.get("q"):
        stmt = stmt.where(Image.title.ilike(f"%{params['q']}%"))
    return stmt


def _category_filter(stmt: Any, params: dict[str, Any]) -> Any:
    if params.get("q"):
        stmt = stmt.where(Category.name.ilike(f"%{params['q']}%"))
    return stmt


periods_router = build_crud_router(
    prefix="/periods",
    tags=["tarixiy davrlar"],
    model=HistoricalPeriod,
    read_schema=PeriodRead,
    create_schema=PeriodCreate,
    update_schema=PeriodUpdate,
    order_by=(HistoricalPeriod.sort_order, HistoricalPeriod.start_year, HistoricalPeriod.id),
    entity_label="Tarixiy davr",
    list_filters=_period_filter,
)

events_router = build_crud_router(
    prefix="/events",
    tags=["tarixiy voqealar"],
    model=HistoricalEvent,
    read_schema=EventRead,
    create_schema=EventCreate,
    update_schema=EventUpdate,
    order_by=(HistoricalEvent.start_year, HistoricalEvent.id),
    entity_label="Tarixiy voqea",
    list_filters=_event_filter,
    supports_sources=True,
)

figures_router = build_crud_router(
    prefix="/figures",
    tags=["tarixiy shaxslar"],
    model=HistoricalFigure,
    read_schema=FigureRead,
    create_schema=FigureCreate,
    update_schema=FigureUpdate,
    order_by=(HistoricalFigure.birth_year, HistoricalFigure.id),
    entity_label="Tarixiy shaxs",
    list_filters=_figure_filter,
    supports_sources=True,
)

articles_router = build_crud_router(
    prefix="/articles",
    tags=["maqolalar"],
    model=Article,
    read_schema=ArticleRead,
    create_schema=ArticleCreate,
    update_schema=ArticleUpdate,
    order_by=(Article.sort_order, Article.id),
    entity_label="Maqola",
    list_filters=_article_filter,
    supports_sources=True,
)

sources_router = build_crud_router(
    prefix="/sources",
    tags=["manbalar"],
    model=Source,
    read_schema=SourceRead,
    create_schema=SourceCreate,
    update_schema=SourceUpdate,
    order_by=(Source.id,),
    entity_label="Manba",
    list_filters=_source_filter,
)

images_router = build_crud_router(
    prefix="/images",
    tags=["rasmlar"],
    model=Image,
    read_schema=ImageRead,
    create_schema=ImageCreate,
    update_schema=ImageUpdate,
    order_by=(Image.id.desc(),),
    entity_label="Rasm",
    list_filters=_image_filter,
)

categories_router = build_crud_router(
    prefix="/categories",
    tags=["kategoriyalar"],
    model=Category,
    read_schema=CategoryRead,
    create_schema=CategoryCreate,
    update_schema=CategoryUpdate,
    order_by=(Category.sort_order, Category.id),
    entity_label="Kategoriya",
    list_filters=_category_filter,
)

CONTENT_ROUTERS = [
    periods_router,
    events_router,
    figures_router,
    articles_router,
    sources_router,
    images_router,
    categories_router,
]
