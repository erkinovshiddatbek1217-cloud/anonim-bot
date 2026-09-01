"""TARIXIY XARITA — FastAPI ilovasi.

Muallif: Shiddat Erkinov
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.api.router import api_router
from app.core.config import settings
from app.db.init_db import init_database

logger = logging.getLogger("tarixiy_xarita")

#: `npm run build` natijasi shu papkaga tushadi (bitta serverdan tarqatish uchun).
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_database()
    yield


app = FastAPI(
    title=f"{settings.app_name} API",
    description=(
        "Interaktiv tarixiy xarita platformasining API'si. "
        f"Muallif: {settings.app_author}."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(IntegrityError)
async def integrity_error_handler(_: Request, exc: IntegrityError) -> JSONResponse:
    """Baza cheklovlari buzilganda foydalanuvchiga tushunarli xabar."""
    logger.warning("Integrity error: %s", exc)
    return JSONResponse(
        status_code=409,
        content={"detail": "Ma'lumot bazadagi cheklovga mos kelmadi (takroriy qiymat?)."},
    )


@app.exception_handler(SQLAlchemyError)
async def database_error_handler(_: Request, exc: SQLAlchemyError) -> JSONResponse:
    logger.exception("Database error", exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Ma'lumotlar bazasida xatolik yuz berdi. Keyinroq urinib ko'ring."},
    )


app.include_router(api_router, prefix=settings.api_prefix)

# Yuklangan rasmlar.
app.mount("/media", StaticFiles(directory=str(settings.media_dir)), name="media")


@app.get("/api/health", tags=["tizim"], summary="Tizim holati")
def health() -> dict[str, str]:
    return {"status": "ok", "app": settings.app_name, "author": settings.app_author}


def _mount_frontend() -> None:
    """Yig'ilgan frontend mavjud bo'lsa, uni shu serverdan tarqatamiz."""
    if not FRONTEND_DIST.is_dir():
        return

    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    data_dir = FRONTEND_DIST / "data"
    if data_dir.is_dir():
        app.mount("/data", StaticFiles(directory=str(data_dir)), name="map-data")

    index_file = FRONTEND_DIST / "index.html"

    @app.get("/{full_path:path}", include_in_schema=False, response_model=None)
    async def spa_fallback(full_path: str) -> FileResponse | JSONResponse:
        candidate = (FRONTEND_DIST / full_path).resolve()
        if (
            full_path
            and FRONTEND_DIST.resolve() in candidate.parents
            and candidate.is_file()
        ):
            return FileResponse(candidate)
        if index_file.is_file():
            return FileResponse(index_file)
        return JSONResponse(status_code=404, content={"detail": "Sahifa topilmadi."})


_mount_frontend()
