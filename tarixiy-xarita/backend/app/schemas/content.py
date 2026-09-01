"""Tarixiy kontent sxemalari."""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator

from app.core.text import slugify
from app.schemas.common import ContentBlocks, ORMModel, SafeText, TagList

# --------------------------------------------------------------------------- #
# Rasm
# --------------------------------------------------------------------------- #


class ImageRead(ORMModel):
    id: int
    url: str
    filename: str | None = None
    title: str | None = None
    caption: str | None = None
    credit: str | None = None
    kind: str = "general"
    country_id: int | None = None
    width: int | None = None
    height: int | None = None


class ImageCreate(BaseModel):
    url: str = Field(max_length=1024)
    country_id: int | None = None
    title: SafeText = None
    caption: SafeText = None
    credit: SafeText = None
    kind: str = Field(default="general", max_length=40)


class ImageUpdate(BaseModel):
    url: str | None = Field(default=None, max_length=1024)
    country_id: int | None = None
    title: SafeText = None
    caption: SafeText = None
    credit: SafeText = None
    kind: str | None = Field(default=None, max_length=40)


# --------------------------------------------------------------------------- #
# Manba
# --------------------------------------------------------------------------- #


class SourceRead(ORMModel):
    id: int
    country_id: int | None = None
    title: str
    author: str | None = None
    publication: str | None = None
    year: int | None = None
    url: str | None = None
    notes: str | None = None


class SourceCreate(BaseModel):
    title: str = Field(min_length=1, max_length=400)
    country_id: int | None = None
    author: SafeText = None
    publication: SafeText = None
    year: int | None = Field(default=None, ge=-5000, le=3000)
    url: str | None = Field(default=None, max_length=1024)
    notes: SafeText = None


class SourceUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=400)
    country_id: int | None = None
    author: SafeText = None
    publication: SafeText = None
    year: int | None = Field(default=None, ge=-5000, le=3000)
    url: str | None = Field(default=None, max_length=1024)
    notes: SafeText = None


# --------------------------------------------------------------------------- #
# Tarixiy davr
# --------------------------------------------------------------------------- #


class PeriodRead(ORMModel):
    id: int
    country_id: int | None = None
    name: str
    slug: str | None = None
    start_year: int | None = None
    end_year: int | None = None
    description: str | None = None
    color: str | None = None
    sort_order: int = 0


class PeriodCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    country_id: int | None = None
    slug: str | None = Field(default=None, max_length=220)
    start_year: int | None = Field(default=None, ge=-5000, le=3000)
    end_year: int | None = Field(default=None, ge=-5000, le=3000)
    description: SafeText = None
    color: str | None = Field(default=None, max_length=24)
    sort_order: int = 0

    @model_validator(mode="after")
    def _ensure_slug(self) -> "PeriodCreate":
        if not self.slug:
            self.slug = slugify(self.name)
        return self


class PeriodUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    country_id: int | None = None
    slug: str | None = Field(default=None, max_length=220)
    start_year: int | None = Field(default=None, ge=-5000, le=3000)
    end_year: int | None = Field(default=None, ge=-5000, le=3000)
    description: SafeText = None
    color: str | None = Field(default=None, max_length=24)
    sort_order: int | None = None


# --------------------------------------------------------------------------- #
# Tarixiy voqea
# --------------------------------------------------------------------------- #


class EventRead(ORMModel):
    id: int
    country_id: int
    period_id: int | None = None
    title: str
    date_text: str | None = None
    start_year: int | None = None
    end_year: int | None = None
    summary: str | None = None
    content: list[dict] = []
    tags: list[str] = []
    importance: int = 3
    is_published: bool = True
    image: ImageRead | None = None
    sources: list[SourceRead] = []


class EventCreate(BaseModel):
    country_id: int
    title: str = Field(min_length=1, max_length=300)
    period_id: int | None = None
    image_id: int | None = None
    date_text: SafeText = None
    start_year: int | None = Field(default=None, ge=-5000, le=3000)
    end_year: int | None = Field(default=None, ge=-5000, le=3000)
    summary: SafeText = None
    content: ContentBlocks = []
    tags: TagList = []
    importance: int = Field(default=3, ge=1, le=5)
    is_published: bool = True
    source_ids: list[int] = []


class EventUpdate(BaseModel):
    country_id: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=300)
    period_id: int | None = None
    image_id: int | None = None
    date_text: SafeText = None
    start_year: int | None = Field(default=None, ge=-5000, le=3000)
    end_year: int | None = Field(default=None, ge=-5000, le=3000)
    summary: SafeText = None
    content: ContentBlocks | None = None
    tags: TagList | None = None
    importance: int | None = Field(default=None, ge=1, le=5)
    is_published: bool | None = None
    source_ids: list[int] | None = None


# --------------------------------------------------------------------------- #
# Tarixiy shaxs
# --------------------------------------------------------------------------- #


class FigureRead(ORMModel):
    id: int
    country_id: int
    period_id: int | None = None
    name: str
    role: str | None = None
    birth_date_text: str | None = None
    death_date_text: str | None = None
    birth_year: int | None = None
    death_year: int | None = None
    summary: str | None = None
    biography: list[dict] = []
    tags: list[str] = []
    is_published: bool = True
    image: ImageRead | None = None
    sources: list[SourceRead] = []


class FigureCreate(BaseModel):
    country_id: int
    name: str = Field(min_length=1, max_length=255)
    period_id: int | None = None
    image_id: int | None = None
    role: SafeText = None
    birth_date_text: SafeText = None
    death_date_text: SafeText = None
    birth_year: int | None = Field(default=None, ge=-5000, le=3000)
    death_year: int | None = Field(default=None, ge=-5000, le=3000)
    summary: SafeText = None
    biography: ContentBlocks = []
    tags: TagList = []
    is_published: bool = True
    source_ids: list[int] = []


class FigureUpdate(BaseModel):
    country_id: int | None = None
    name: str | None = Field(default=None, min_length=1, max_length=255)
    period_id: int | None = None
    image_id: int | None = None
    role: SafeText = None
    birth_date_text: SafeText = None
    death_date_text: SafeText = None
    birth_year: int | None = Field(default=None, ge=-5000, le=3000)
    death_year: int | None = Field(default=None, ge=-5000, le=3000)
    summary: SafeText = None
    biography: ContentBlocks | None = None
    tags: TagList | None = None
    is_published: bool | None = None
    source_ids: list[int] | None = None


# --------------------------------------------------------------------------- #
# Maqola
# --------------------------------------------------------------------------- #


class ArticleSummary(ORMModel):
    id: int
    country_id: int
    period_id: int | None = None
    title: str
    slug: str | None = None
    summary: str | None = None
    tags: list[str] = []
    sort_order: int = 0
    is_published: bool = True
    cover_image: ImageRead | None = None


class ArticleRead(ArticleSummary):
    content: list[dict] = []
    sources: list[SourceRead] = []


class ArticleCreate(BaseModel):
    country_id: int
    title: str = Field(min_length=1, max_length=300)
    period_id: int | None = None
    cover_image_id: int | None = None
    slug: str | None = Field(default=None, max_length=320)
    summary: SafeText = None
    content: ContentBlocks = []
    tags: TagList = []
    sort_order: int = 0
    is_published: bool = True
    source_ids: list[int] = []

    @model_validator(mode="after")
    def _ensure_slug(self) -> "ArticleCreate":
        if not self.slug:
            self.slug = slugify(self.title)
        return self


class ArticleUpdate(BaseModel):
    country_id: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=300)
    period_id: int | None = None
    cover_image_id: int | None = None
    slug: str | None = Field(default=None, max_length=320)
    summary: SafeText = None
    content: ContentBlocks | None = None
    tags: TagList | None = None
    sort_order: int | None = None
    is_published: bool | None = None
    source_ids: list[int] | None = None


# --------------------------------------------------------------------------- #
# Kategoriya
# --------------------------------------------------------------------------- #


class CategoryRead(ORMModel):
    id: int
    name: str
    slug: str
    kind: str
    description: str | None = None
    color: str | None = None
    icon: str | None = None
    sort_order: int = 0


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    slug: str | None = Field(default=None, max_length=180)
    kind: str = Field(default="general", max_length=40)
    description: SafeText = None
    color: str | None = Field(default=None, max_length=24)
    icon: str | None = Field(default=None, max_length=40)
    sort_order: int = 0

    @model_validator(mode="after")
    def _ensure_slug(self) -> "CategoryCreate":
        if not self.slug:
            self.slug = slugify(self.name)
        return self


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    slug: str | None = Field(default=None, max_length=180)
    kind: str | None = Field(default=None, max_length=40)
    description: SafeText = None
    color: str | None = Field(default=None, max_length=24)
    icon: str | None = Field(default=None, max_length=40)
    sort_order: int | None = None
