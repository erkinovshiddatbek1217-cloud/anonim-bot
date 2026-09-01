"""Qidiruv va statistika sxemalari."""

from __future__ import annotations

from pydantic import BaseModel


class SearchHit(BaseModel):
    """Bitta qidiruv natijasi.

    `kind` — natija turi: country | event | figure | article | period.
    `country_map_id` frontendga xaritada tegishli davlatni tanlash imkonini beradi.
    """

    kind: str
    id: int
    title: str
    subtitle: str | None = None
    snippet: str | None = None
    country_id: int | None = None
    country_name: str | None = None
    country_map_id: str | None = None
    year_label: str | None = None


class SearchResponse(BaseModel):
    query: str
    total: int
    countries: list[SearchHit] = []
    figures: list[SearchHit] = []
    events: list[SearchHit] = []
    articles: list[SearchHit] = []
    periods: list[SearchHit] = []


class StatsResponse(BaseModel):
    countries: int
    countries_with_content: int
    periods: int
    events: int
    figures: int
    articles: int
    sources: int
    images: int
    map_snapshots: int
