"""Davlat va xarita sxemalari."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.common import ContentBlocks, ORMModel, SafeText
from app.schemas.content import (
    ArticleSummary,
    EventRead,
    FigureRead,
    ImageRead,
    PeriodRead,
    SourceRead,
)


class MapCountry(ORMModel):
    """Xarita uchun minimal yuk — 200+ davlat uchun tez yuklanadi."""

    id: int
    map_id: str
    name: str
    name_en: str | None = None
    iso3: str | None = None
    continent: str | None = None
    has_content: bool = False


class CountrySummary(ORMModel):
    id: int
    map_id: str
    name: str
    name_en: str | None = None
    official_name: str | None = None
    capital: str | None = None
    currency: str | None = None
    currency_code: str | None = None
    iso2: str | None = None
    iso3: str | None = None
    flag_emoji: str | None = None
    flag_url: str | None = None
    continent: str | None = None
    region: str | None = None
    short_description: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    is_published: bool = True
    has_content: bool = False


class CountryDetail(ORMModel):
    """Davlat paneli uchun to'liq ma'lumot."""

    id: int
    map_id: str
    name: str
    name_en: str | None = None
    official_name: str | None = None
    capital: str | None = None
    currency: str | None = None
    currency_code: str | None = None
    iso2: str | None = None
    iso3: str | None = None
    iso_numeric: str | None = None
    flag_emoji: str | None = None
    flag_url: str | None = None
    continent: str | None = None
    region: str | None = None
    population: int | None = None
    area_km2: int | None = None
    languages: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    short_description: str | None = None
    content: list[dict] = []
    is_published: bool = True

    periods: list[PeriodRead] = []
    events: list[EventRead] = []
    figures: list[FigureRead] = []
    articles: list[ArticleSummary] = []
    sources: list[SourceRead] = []
    images: list[ImageRead] = []


class CountryCreate(BaseModel):
    map_id: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=160)
    name_en: SafeText = None
    official_name: SafeText = None
    capital: SafeText = None
    currency: SafeText = None
    currency_code: str | None = Field(default=None, max_length=8)
    iso2: str | None = Field(default=None, max_length=2)
    iso3: str | None = Field(default=None, max_length=3)
    iso_numeric: str | None = Field(default=None, max_length=3)
    flag_emoji: str | None = Field(default=None, max_length=16)
    flag_url: str | None = Field(default=None, max_length=512)
    continent: SafeText = None
    region: SafeText = None
    population: int | None = Field(default=None, ge=0)
    area_km2: int | None = Field(default=None, ge=0)
    languages: SafeText = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    short_description: SafeText = None
    content: ContentBlocks = []
    is_published: bool = True
    sort_order: int = 0


class CountryUpdate(BaseModel):
    map_id: str | None = Field(default=None, min_length=1, max_length=32)
    name: str | None = Field(default=None, min_length=1, max_length=160)
    name_en: SafeText = None
    official_name: SafeText = None
    capital: SafeText = None
    currency: SafeText = None
    currency_code: str | None = Field(default=None, max_length=8)
    iso2: str | None = Field(default=None, max_length=2)
    iso3: str | None = Field(default=None, max_length=3)
    iso_numeric: str | None = Field(default=None, max_length=3)
    flag_emoji: str | None = Field(default=None, max_length=16)
    flag_url: str | None = Field(default=None, max_length=512)
    continent: SafeText = None
    region: SafeText = None
    population: int | None = Field(default=None, ge=0)
    area_km2: int | None = Field(default=None, ge=0)
    languages: SafeText = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    short_description: SafeText = None
    content: ContentBlocks | None = None
    is_published: bool | None = None
    sort_order: int | None = None


class MapSnapshotSummary(ORMModel):
    id: int
    name: str
    year: int
    description: str | None = None
    attribution: str | None = None
    is_published: bool = False
    #: Geometriya mavjudligi — ro'yxatda og'ir GeoJSON'ni yubormaslik uchun.
    has_geometry: bool = False


class MapSnapshotRead(MapSnapshotSummary):
    geojson: dict[str, Any] | None = None


class MapSnapshotCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    year: int = Field(ge=-5000, le=3000)
    description: SafeText = None
    geojson: dict[str, Any] | None = None
    attribution: SafeText = None
    is_published: bool = False


class MapSnapshotUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    year: int | None = Field(default=None, ge=-5000, le=3000)
    description: SafeText = None
    geojson: dict[str, Any] | None = None
    attribution: SafeText = None
    is_published: bool | None = None
