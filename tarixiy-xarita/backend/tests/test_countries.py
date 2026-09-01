"""Davlat tanlash va panel ma'lumotlari sinovlari."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    payload = client.get("/api/health").json()
    assert payload["status"] == "ok"
    assert payload["author"] == "Shiddat Erkinov"


def test_xarita_royxati_toliq(client: TestClient) -> None:
    """Xaritadagi har bir hudud uchun bazada yozuv bo'lishi kerak."""
    rows = client.get("/api/countries/map").json()
    assert len(rows) > 170
    by_map_id = {row["map_id"]: row for row in rows}
    # ISO raqamli kodlar (TopoJSON kalitlari) bilan bog'lanish.
    assert by_map_id["860"]["name"] == "Oʻzbekiston"
    assert by_map_id["840"]["name"] == "AQSH"
    assert by_map_id["818"]["name"] == "Misr"
    # Demo kontent kiritilgan davlatlar belgilangan bo'lishi kerak.
    assert by_map_id["860"]["has_content"] is True


def test_davlat_paneli_malumotlari(uzbekistan: dict) -> None:
    assert uzbekistan["name"] == "Oʻzbekiston"
    assert uzbekistan["capital"] == "Toshkent"
    assert "UZS" in uzbekistan["currency"]
    assert uzbekistan["flag_emoji"] == "🇺🇿"
    assert uzbekistan["continent"] == "Osiyo"
    assert len(uzbekistan["periods"]) >= 5
    assert len(uzbekistan["events"]) >= 5
    assert len(uzbekistan["figures"]) >= 5
    assert len(uzbekistan["sources"]) >= 1


def test_voqealar_xronologik_tartibda(uzbekistan: dict) -> None:
    years = [event["start_year"] for event in uzbekistan["events"] if event["start_year"]]
    assert years == sorted(years)
    # Miloddan avvalgi voqealar manfiy yil bilan saqlanadi.
    assert min(years) < 0


def test_notanish_hudud_404(client: TestClient) -> None:
    response = client.get("/api/countries/by-map-id/XX-mavjud-emas")
    assert response.status_code == 404
    assert response.json()["detail"] == "Ma'lumot topilmadi."


def test_qitalar_royxati(client: TestClient) -> None:
    continents = client.get("/api/countries/continents").json()
    assert "Osiyo" in continents
    assert "Yevropa" in continents
    assert "Afrika" in continents


def test_qita_boyicha_filtr(client: TestClient) -> None:
    rows = client.get("/api/countries", params={"continent": "Osiyo"}).json()
    assert rows
    assert all(row["continent"] == "Osiyo" for row in rows)


def test_nom_boyicha_qidirish(client: TestClient) -> None:
    rows = client.get("/api/countries", params={"q": "Toshkent"}).json()
    assert any(row["map_id"] == "860" for row in rows)
