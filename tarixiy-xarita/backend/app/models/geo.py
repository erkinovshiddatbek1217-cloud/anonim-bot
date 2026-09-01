"""Geografik modellar: davlat va tarixiy xarita qatlamlari."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from sqlalchemy import Boolean, Float, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:  # pragma: no cover
    from app.models.content import (
        Article,
        HistoricalEvent,
        HistoricalFigure,
        HistoricalPeriod,
        Image,
        Source,
    )


class Country(TimestampMixin, Base):
    """Davlat — platformaning markaziy obyekti.

    `map_id` xaritadagi TopoJSON obyekti bilan bog'lovchi kalit (ISO 3166-1 raqamli
    kod, masalan "860"). Shu tufayli xarita geometriyasi bazadan mustaqil bo'ladi:
    geometriya lokal vektor asset ichida, kontent esa bazada saqlanadi.
    """

    __tablename__ = "countries"

    id: Mapped[int] = mapped_column(primary_key=True)
    map_id: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)

    name: Mapped[str] = mapped_column(String(160), index=True, nullable=False)
    official_name: Mapped[str | None] = mapped_column(String(255))
    name_en: Mapped[str | None] = mapped_column(String(160), index=True)

    capital: Mapped[str | None] = mapped_column(String(160))
    currency: Mapped[str | None] = mapped_column(String(160))
    currency_code: Mapped[str | None] = mapped_column(String(8))

    iso2: Mapped[str | None] = mapped_column(String(2), index=True)
    iso3: Mapped[str | None] = mapped_column(String(3), index=True)
    iso_numeric: Mapped[str | None] = mapped_column(String(3))

    flag_emoji: Mapped[str | None] = mapped_column(String(16))
    flag_url: Mapped[str | None] = mapped_column(String(512))

    continent: Mapped[str | None] = mapped_column(String(64), index=True)
    region: Mapped[str | None] = mapped_column(String(120))

    population: Mapped[int | None] = mapped_column(Integer)
    area_km2: Mapped[int | None] = mapped_column(Integer)
    languages: Mapped[str | None] = mapped_column(String(255))

    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)

    short_description: Mapped[str | None] = mapped_column(Text)
    #: Boy kontent — strukturaviy bloklar ro'yxati (`ContentBlock` sxemasiga mos).
    content: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)

    is_published: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    periods: Mapped[list["HistoricalPeriod"]] = relationship(
        back_populates="country",
        cascade="all, delete-orphan",
        order_by="HistoricalPeriod.sort_order, HistoricalPeriod.start_year",
    )
    events: Mapped[list["HistoricalEvent"]] = relationship(
        back_populates="country",
        cascade="all, delete-orphan",
        order_by="HistoricalEvent.start_year",
    )
    figures: Mapped[list["HistoricalFigure"]] = relationship(
        back_populates="country",
        cascade="all, delete-orphan",
        order_by="HistoricalFigure.birth_year",
    )
    articles: Mapped[list["Article"]] = relationship(
        back_populates="country", cascade="all, delete-orphan", order_by="Article.sort_order"
    )
    sources: Mapped[list["Source"]] = relationship(
        back_populates="country", cascade="all, delete-orphan", order_by="Source.id"
    )
    images: Mapped[list["Image"]] = relationship(
        back_populates="country", order_by="Image.id", passive_deletes=True
    )

    @property
    def has_content(self) -> bool:
        """Xaritada "ma'lumot bor" belgisini ko'rsatish uchun."""
        return bool(
            self.content
            or self.short_description
            or self.events
            or self.figures
            or self.articles
        )


class MapSnapshot(TimestampMixin, Base):
    """Ma'lum bir yil uchun tarixiy siyosiy xarita qatlami.

    Har bir snapshot — GeoJSON `FeatureCollection`. Shu model tufayli vaqt
    slayderi kelajakda zamonaviy chegaralar o'rniga tarixiy chegaralarni
    ko'rsatishga tayyor: frontend tanlangan yilga eng mos snapshotni so'raydi.
    """

    __tablename__ = "map_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    #: Manfiy qiymat — miloddan avvalgi yil (masalan -500 → mil.avv. 500-yil).
    year: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    #: GeoJSON FeatureCollection. Bo'sh bo'lsa — qatlam faqat e'lon qilingan.
    #: `none_as_null` muhim: usiz SQLAlchemy `None` ni JSON `null` matni sifatida
    #: yozadi va `IS NOT NULL` sharti doim rost bo'lib qoladi.
    geojson: Mapped[dict[str, Any] | None] = mapped_column(JSON(none_as_null=True))
    attribution: Mapped[str | None] = mapped_column(String(512))
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    @property
    def has_geometry(self) -> bool:
        """Qatlamda haqiqiy geometriya bormi (ro'yxatda og'ir maydonni yubormaslik uchun)."""
        return bool(self.geojson)
