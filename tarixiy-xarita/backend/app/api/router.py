"""Barcha API routerlarini bitta joyda yig'ish."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import auth, content, countries, maps, search, settings, uploads

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(countries.router)
api_router.include_router(maps.router)
api_router.include_router(uploads.router)
api_router.include_router(settings.router)
api_router.include_router(search.router)

for content_router in content.CONTENT_ROUTERS:
    api_router.include_router(content_router)
