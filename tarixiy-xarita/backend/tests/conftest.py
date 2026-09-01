"""Test muhiti: har bir sinov sessiyasi uchun alohida vaqtinchalik baza."""

from __future__ import annotations

import os
import tempfile
from collections.abc import Iterator
from pathlib import Path

# MUHIM: sozlamalar `app` paketini import qilishdan oldin belgilanishi kerak,
# chunki `Settings` obyekti modul yuklanganda bir marta yaratiladi.
_TMP_DIR = Path(tempfile.mkdtemp(prefix="tarixiy-xarita-test-"))
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP_DIR / 'test.db'}"
os.environ["SECRET_KEY"] = "test-secret-key-for-pytest-only"
os.environ["FIRST_ADMIN_USERNAME"] = "admin"
os.environ["FIRST_ADMIN_PASSWORD"] = "TestParol12345"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "TestParol12345"


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    """Ilova mijozi. `with` bloki lifespan'ni ishga tushiradi (baza + demo data)."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def admin_headers(client: TestClient) -> dict[str, str]:
    response = client.post(
        "/api/auth/login", data={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD}
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture()
def uzbekistan(client: TestClient) -> dict:
    response = client.get("/api/countries/by-map-id/860")
    assert response.status_code == 200
    return response.json()
