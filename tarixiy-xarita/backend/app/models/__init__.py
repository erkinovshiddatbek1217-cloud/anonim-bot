"""Ma'lumotlar modeli. Barcha jadvallar shu yerdan eksport qilinadi."""

from app.models.content import (
    Article,
    Category,
    HistoricalEvent,
    HistoricalFigure,
    HistoricalPeriod,
    Image,
    Source,
    article_sources,
    event_sources,
    figure_sources,
)
from app.models.geo import Country, MapSnapshot
from app.models.setting import Setting
from app.models.user import User, UserRole

__all__ = [
    "Article",
    "Category",
    "Country",
    "HistoricalEvent",
    "HistoricalFigure",
    "HistoricalPeriod",
    "Image",
    "MapSnapshot",
    "Setting",
    "Source",
    "User",
    "UserRole",
    "article_sources",
    "event_sources",
    "figure_sources",
]
