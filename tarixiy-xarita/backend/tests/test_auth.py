"""Autentifikatsiya va huquqlar sinovlari."""

from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import ADMIN_PASSWORD, ADMIN_USERNAME


def test_togri_parol_bilan_kirish(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login", data={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD}
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["token_type"] == "bearer"
    assert payload["user"]["role"] == "admin"


def test_json_orqali_kirish(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login-json", json={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD}
    )
    assert response.status_code == 200


def test_notogri_parol(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login", data={"username": ADMIN_USERNAME, "password": "xato-parol"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Login yoki parol noto'g'ri."


def test_mavjud_bolmagan_foydalanuvchi_bir_xil_xabar(client: TestClient) -> None:
    """Mavjud loginlarni aniqlab olishning oldini olamiz."""
    response = client.post(
        "/api/auth/login", data={"username": "yoq-bunday-user", "password": "parol123"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Login yoki parol noto'g'ri."


def test_token_siz_yozish_taqiqlanadi(client: TestClient) -> None:
    assert client.post("/api/events", json={"country_id": 1, "title": "X"}).status_code == 401
    assert client.delete("/api/countries/1").status_code == 401
    assert client.post("/api/periods", json={"name": "X"}).status_code == 401


def test_yaroqsiz_token_rad_etiladi(client: TestClient) -> None:
    response = client.get("/api/auth/me", headers={"Authorization": "Bearer soxta.token.qiymat"})
    assert response.status_code == 401


def test_oqish_uchun_token_kerak_emas(client: TestClient) -> None:
    assert client.get("/api/countries/map").status_code == 200
    assert client.get("/api/events").status_code == 200


def test_me_endpointi(client: TestClient, admin_headers: dict[str, str]) -> None:
    payload = client.get("/api/auth/me", headers=admin_headers).json()
    assert payload["username"] == ADMIN_USERNAME


def test_muharrir_foydalanuvchilarni_boshqara_olmaydi(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    created = client.post(
        "/api/auth/users",
        headers=admin_headers,
        json={"username": "muharrir", "password": "MuharrirParol1", "role": "editor"},
    )
    assert created.status_code == 201

    token = client.post(
        "/api/auth/login-json", json={"username": "muharrir", "password": "MuharrirParol1"}
    ).json()["access_token"]
    editor_headers = {"Authorization": f"Bearer {token}"}

    # Muharrir kontent yarata oladi...
    assert client.get("/api/auth/me", headers=editor_headers).status_code == 200
    period = client.post(
        "/api/periods", headers=editor_headers, json={"name": "Muharrir yaratgan davr"}
    )
    assert period.status_code == 201
    # ...lekin foydalanuvchilar ro'yxatini ko'ra olmaydi.
    assert client.get("/api/auth/users", headers=editor_headers).status_code == 403
