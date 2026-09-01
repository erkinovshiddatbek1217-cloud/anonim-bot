"""Qidiruv, statistika va tarixiy xarita qatlamlari sinovlari."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_qidiruv_tarixiy_shaxsni_topadi(client: TestClient) -> None:
    result = client.get("/api/search", params={"q": "Amir Temur"}).json()
    assert result["total"] > 0
    assert any(hit["title"] == "Amir Temur" for hit in result["figures"])
    # Natijada davlatni xaritada tanlash uchun kalit bo'lishi kerak.
    assert all(hit["country_map_id"] == "860" for hit in result["figures"])


def test_qidiruv_davlatni_topadi(client: TestClient) -> None:
    result = client.get("/api/search", params={"q": "Misr"}).json()
    assert any(hit["map_id"] if "map_id" in hit else hit["country_map_id"] == "818" for hit in result["countries"])


def test_qidiruv_turlarga_ajratiladi(client: TestClient) -> None:
    result = client.get("/api/search", params={"q": "tarix"}).json()
    for group in ("countries", "figures", "events", "articles", "periods"):
        assert group in result
        assert isinstance(result[group], list)


def test_qidiruv_yil_belgisini_qaytaradi(client: TestClient) -> None:
    result = client.get("/api/search", params={"q": "Aleksandr"}).json()
    events = result["events"]
    assert events
    # Miloddan avvalgi sanalar o'zbekcha ko'rinishda.
    assert "mil.avv." in (events[0]["year_label"] or "")


def test_bosh_qidiruv_rad_etiladi(client: TestClient) -> None:
    assert client.get("/api/search", params={"q": ""}).status_code == 422


def test_natijasiz_qidiruv(client: TestClient) -> None:
    result = client.get("/api/search", params={"q": "zzzqwertyxyz"}).json()
    assert result["total"] == 0


def test_statistika(client: TestClient) -> None:
    stats = client.get("/api/stats").json()
    assert stats["countries"] > 170
    assert stats["countries_with_content"] >= 10
    assert stats["events"] > 0
    assert stats["figures"] > 0


def test_xarita_qatlamlari_royxati(client: TestClient) -> None:
    """Vaqt slayderi uchun qatlam belgilari seed'da yaratiladi."""
    rows = client.get("/api/map-snapshots", params={"published_only": False}).json()
    years = [row["year"] for row in rows]
    assert -500 in years and 1991 in years
    assert all(row["has_geometry"] is False for row in rows)


def test_yilga_mos_qatlam(client: TestClient, admin_headers: dict[str, str]) -> None:
    # Boshida chop etilgan qatlam yo'q — zamonaviy xarita ko'rsatiladi.
    assert client.get("/api/map-snapshots/at", params={"year": 1400}).json() is None

    created = client.post(
        "/api/map-snapshots",
        headers=admin_headers,
        json={
            "name": "Sinov qatlami",
            "year": 1400,
            "is_published": True,
            "geojson": {"type": "FeatureCollection", "features": []},
        },
    ).json()

    at_1450 = client.get("/api/map-snapshots/at", params={"year": 1450}).json()
    assert at_1450 is not None
    assert at_1450["name"] == "Sinov qatlami"
    assert at_1450["has_geometry"] is True

    # 1400-yildan oldingi sana uchun qatlam topilmaydi.
    assert client.get("/api/map-snapshots/at", params={"year": 1300}).json() is None

    client.delete(f"/api/map-snapshots/{created['id']}", headers=admin_headers)


def test_sozlamalar(client: TestClient, admin_headers: dict[str, str]) -> None:
    defaults = client.get("/api/settings").json()
    assert defaults["author"] == "Shiddat Erkinov"

    client.put("/api/settings/site_subtitle", headers=admin_headers, json={"value": "Yangi izoh"})
    assert client.get("/api/settings").json()["site_subtitle"] == "Yangi izoh"


def test_sozlamalarni_ozgartirish_himoyalangan(client: TestClient) -> None:
    assert client.put("/api/settings/site_title", json={"value": "buzish"}).status_code == 401
