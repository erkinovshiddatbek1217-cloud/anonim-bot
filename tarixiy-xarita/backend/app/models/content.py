"""Tarixiy kontent modellari: davrlar, voqealar, shaxslar, maqolalar, manbalar."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    Boolean,
    Column,
    ForeignKey,
    Integer,
    JSON,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:  # pragma: no cover
    from app.models.geo import Country


event_sources = Table(
    "event_sources",
    Base.metadata,
    Column("event_id", ForeignKey("historical_events.id", ondelete="CASCADE"), primary_key=True),
    Column("source_id", ForeignKey("sources.id", ondelete="CASCADE"), primary_key=True),
)

figure_sources = Table(
    "figure_sources",
    Base.metadata,
    Column("figure_id", ForeignKey("historical_figures.id", ondelete="CASCADE"), primary_key=True),
    Column("source_id", ForeignKey("sources.id", ondelete="CASCADE"), primary_key=True),
)

article_sources = Table(
    "article_sources",
    Base.metadata,
    Column("article_id", ForeignKey("articles.id", ondelete="CASCADE"), primary_key=True),
    Column("source_id", ForeignKey("sources.id", ondelete="CASCADE"), primary_key=True),
)


class Category(TimestampMixin, Base):
    """Erkin taksonomiya — nomlari kodda qotirilmagan.

    `kind` orqali kategoriya nima uchun ishlatilishi belgilanadi
    (masalan "event", "figure", "article", "period").
    """

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(180), unique=True, index=True, nullable=False)
    kind: Mapped[str] = mapped_column(String(40), default="general", nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    color: Mapped[str | None] = mapped_column(String(24))
    icon: Mapped[str | None] = mapped_column(String(40))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class HistoricalPeriod(TimestampMixin, Base):
    """Tarixiy davr.

    `country_id` bo'sh bo'lsa — davr global (barcha davlatlar uchun),
    aks holda faqat shu davlatga tegishli (masalan "Buxoro xonligi").
    """

    __tablename__ = "historical_periods"

    id: Mapped[int] = mapped_column(primary_key=True)
    country_id: Mapped[int | None] = mapped_column(
        ForeignKey("countries.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    slug: Mapped[str | None] = mapped_column(String(220), index=True)
    start_year: Mapped[int | None] = mapped_column(Integer, index=True)
    end_year: Mapped[int | None] = mapped_column(Integer, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    color: Mapped[str | None] = mapped_column(String(24))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    country: Mapped["Country | None"] = relationship(back_populates="periods")
    events: Mapped[list["HistoricalEvent"]] = relationship(back_populates="period")
    figures: Mapped[list["HistoricalFigure"]] = relationship(back_populates="period")
    articles: Mapped[list["Article"]] = relationship(back_populates="period")


class Image(TimestampMixin, Base):
    """Rasm — yuklangan fayl yoki tashqi URL."""

    __tablename__ = "images"

    id: Mapped[int] = mapped_column(primary_key=True)
    country_id: Mapped[int | None] = mapped_column(
        ForeignKey("countries.id", ondelete="SET NULL"), index=True
    )
    url: Mapped[str] = mapped_column(String(1024), nullable=False)
    filename: Mapped[str | None] = mapped_column(String(255))
    title: Mapped[str | None] = mapped_column(String(255))
    caption: Mapped[str | None] = mapped_column(Text)
    credit: Mapped[str | None] = mapped_column(String(255))
    kind: Mapped[str] = mapped_column(String(40), default="general", nullable=False)
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)

    country: Mapped["Country | None"] = relationship(back_populates="images")


class Source(TimestampMixin, Base):
    """Manba (bibliografik yozuv)."""

    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(primary_key=True)
    country_id: Mapped[int | None] = mapped_column(
        ForeignKey("countries.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(400), nullable=False, index=True)
    author: Mapped[str | None] = mapped_column(String(255))
    publication: Mapped[str | None] = mapped_column(String(255))
    year: Mapped[int | None] = mapped_column(Integer)
    url: Mapped[str | None] = mapped_column(String(1024))
    notes: Mapped[str | None] = mapped_column(Text)

    country: Mapped["Country | None"] = relationship(back_populates="sources")


class HistoricalEvent(TimestampMixin, Base):
    """Tarixiy voqea."""

    __tablename__ = "historical_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    country_id: Mapped[int] = mapped_column(
        ForeignKey("countries.id", ondelete="CASCADE"), index=True, nullable=False
    )
    period_id: Mapped[int | None] = mapped_column(
        ForeignKey("historical_periods.id", ondelete="SET NULL"), index=True
    )
    image_id: Mapped[int | None] = mapped_column(ForeignKey("images.id", ondelete="SET NULL"))

    title: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    #: Foydalanuvchiga ko'rinadigan sana matni: "1370-yil", "mil.avv. 329-yil".
    date_text: Mapped[str | None] = mapped_column(String(160))
    start_year: Mapped[int | None] = mapped_column(Integer, index=True)
    end_year: Mapped[int | None] = mapped_column(Integer, index=True)
    summary: Mapped[str | None] = mapped_column(Text)
    content: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    tags: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    #: 1..5 — xronologiyada vizual og'irlik.
    importance: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    country: Mapped["Country"] = relationship(back_populates="events")
    period: Mapped["HistoricalPeriod | None"] = relationship(back_populates="events")
    image: Mapped["Image | None"] = relationship()
    sources: Mapped[list["Source"]] = relationship(secondary=event_sources)


class HistoricalFigure(TimestampMixin, Base):
    """Tarixiy shaxs."""

    __tablename__ = "historical_figures"

    id: Mapped[int] = mapped_column(primary_key=True)
    country_id: Mapped[int] = mapped_column(
        ForeignKey("countries.id", ondelete="CASCADE"), index=True, nullable=False
    )
    period_id: Mapped[int | None] = mapped_column(
        ForeignKey("historical_periods.id", ondelete="SET NULL"), index=True
    )
    image_id: Mapped[int | None] = mapped_column(ForeignKey("images.id", ondelete="SET NULL"))

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    role: Mapped[str | None] = mapped_column(String(255))
    birth_date_text: Mapped[str | None] = mapped_column(String(120))
    death_date_text: Mapped[str | None] = mapped_column(String(120))
    birth_year: Mapped[int | None] = mapped_column(Integer, index=True)
    death_year: Mapped[int | None] = mapped_column(Integer, index=True)
    summary: Mapped[str | None] = mapped_column(Text)
    biography: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    tags: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    country: Mapped["Country"] = relationship(back_populates="figures")
    period: Mapped["HistoricalPeriod | None"] = relationship(back_populates="figures")
    image: Mapped["Image | None"] = relationship()
    sources: Mapped[list["Source"]] = relationship(secondary=figure_sources)


class Article(TimestampMixin, Base):
    """Katta hajmli tarixiy maqola."""

    __tablename__ = "articles"

    id: Mapped[int] = mapped_column(primary_key=True)
    country_id: Mapped[int] = mapped_column(
        ForeignKey("countries.id", ondelete="CASCADE"), index=True, nullable=False
    )
    period_id: Mapped[int | None] = mapped_column(
        ForeignKey("historical_periods.id", ondelete="SET NULL"), index=True
    )
    cover_image_id: Mapped[int | None] = mapped_column(ForeignKey("images.id", ondelete="SET NULL"))

    title: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    slug: Mapped[str | None] = mapped_column(String(320), index=True)
    summary: Mapped[str | None] = mapped_column(Text)
    content: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    tags: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    country: Mapped["Country"] = relationship(back_populates="articles")
    period: Mapped["HistoricalPeriod | None"] = relationship(back_populates="articles")
    cover_image: Mapped["Image | None"] = relationship()
    sources: Mapped[list["Source"]] = relationship(secondary=article_sources)
