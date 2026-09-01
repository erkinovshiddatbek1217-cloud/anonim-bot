"""Admin CRUD amallari va kontent yaratish sinovlari."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_voqea_yaratish_tahrirlash_ochirish(
    client: TestClient, admin_headers: dict[str, str], uzbekistan: dict
) -> None:
    payload = {
        "country_id": uzbekistan["id"],
        "title": "Sinov voqeasi",
        "date_text": "1500-yil",
        "start_year": 1500,
        "summary": "Qisqa izoh",
        "content": [
            {"type": "heading", "text": "Bo‘lim", "level": 3},
            {"type": "paragraph", "text": "Matn **qalin** bilan."},
            {"type": "fact", "title": "Muhim fakt", "text": "Fakt matni."},
        ],
        "tags": ["sinov", "tarix"],
        "importance": 4,
    }
    created = client.post("/api/events", headers=admin_headers, json=payload)
    assert created.status_code == 201, created.text
    event = created.json()
    assert event["title"] == "Sinov voqeasi"
    assert len(event["content"]) == 3
    assert event["tags"] == ["sinov", "tarix"]

    updated = client.patch(
        f"/api/events/{event['id']}", headers=admin_headers, json={"title": "Yangilangan nom"}
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Yangilangan nom"
    # Tahrirlashda tegilmagan maydonlar saqlanib qoladi.
    assert len(updated.json()["content"]) == 3

    assert client.delete(f"/api/events/{event['id']}", headers=admin_headers).status_code == 204
    assert client.get(f"/api/events/{event['id']}").status_code == 404


def test_voqea_davlat_paneliga_tushadi(
    client: TestClient, admin_headers: dict[str, str], uzbekistan: dict
) -> None:
    created = client.post(
        "/api/events",
        headers=admin_headers,
        json={"country_id": uzbekistan["id"], "title": "Panelga tushadigan voqea"},
    )
    event_id = created.json()["id"]
    detail = client.get("/api/countries/by-map-id/860").json()
    assert any(item["id"] == event_id for item in detail["events"])
    client.delete(f"/api/events/{event_id}", headers=admin_headers)


def test_tarixiy_shaxs_yaratish(
    client: TestClient, admin_headers: dict[str, str], uzbekistan: dict
) -> None:
    created = client.post(
        "/api/figures",
        headers=admin_headers,
        json={
            "country_id": uzbekistan["id"],
            "name": "Sinov shaxsi",
            "role": "Olim",
            "birth_year": 900,
            "death_year": 970,
            "biography": [{"type": "paragraph", "text": "Tarjimai hol."}],
        },
    )
    assert created.status_code == 201
    assert created.json()["biography"][0]["type"] == "paragraph"
    client.delete(f"/api/figures/{created.json()['id']}", headers=admin_headers)


def test_davr_yaratish_va_slug(client: TestClient, admin_headers: dict[str, str]) -> None:
    created = client.post(
        "/api/periods",
        headers=admin_headers,
        json={"name": "Qadimgi Xorazm davri", "start_year": -600, "end_year": -300},
    )
    assert created.status_code == 201
    assert created.json()["slug"] == "qadimgi-xorazm-davri"
    assert created.json()["start_year"] == -600
    client.delete(f"/api/periods/{created.json()['id']}", headers=admin_headers)


def test_manba_biriktirish(
    client: TestClient, admin_headers: dict[str, str], uzbekistan: dict
) -> None:
    source = client.post(
        "/api/sources",
        headers=admin_headers,
        json={"title": "Sinov manbasi", "author": "Muallif", "year": 2020},
    ).json()
    event = client.post(
        "/api/events",
        headers=admin_headers,
        json={
            "country_id": uzbekistan["id"],
            "title": "Manbali voqea",
            "source_ids": [source["id"]],
        },
    )
    assert event.status_code == 201
    assert [item["title"] for item in event.json()["sources"]] == ["Sinov manbasi"]
    client.delete(f"/api/events/{event.json()['id']}", headers=admin_headers)
    client.delete(f"/api/sources/{source['id']}", headers=admin_headers)


def test_mavjud_bolmagan_manba_xatolik(
    client: TestClient, admin_headers: dict[str, str], uzbekistan: dict
) -> None:
    response = client.post(
        "/api/events",
        headers=admin_headers,
        json={"country_id": uzbekistan["id"], "title": "X", "source_ids": [999999]},
    )
    assert response.status_code == 400


def test_xss_urinishi_tozalanadi(
    client: TestClient, admin_headers: dict[str, str], uzbekistan: dict
) -> None:
    created = client.post(
        "/api/events",
        headers=admin_headers,
        json={
            "country_id": uzbekistan["id"],
            "title": "XSS sinovi",
            "summary": "<img src=x onerror=alert(1)>",
            "content": [{"type": "paragraph", "text": "<script>alert('xss')</script>Matn"}],
        },
    )
    assert created.status_code == 201
    event = created.json()
    assert "<img" not in (event["summary"] or "")
    assert "<script>" not in event["content"][0]["text"]
    client.delete(f"/api/events/{event['id']}", headers=admin_headers)


def test_davlat_yaratish_va_takrorlanmaslik(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    payload = {"map_id": "TEST-1", "name": "Sinov davlati", "capital": "Sinov shahri"}
    created = client.post("/api/countries", headers=admin_headers, json=payload)
    assert created.status_code == 201
    # Bir xil xarita kodi bilan ikkinchi marta yaratib bo'lmaydi.
    assert client.post("/api/countries", headers=admin_headers, json=payload).status_code == 409
    assert (
        client.delete(f"/api/countries/{created.json()['id']}", headers=admin_headers).status_code
        == 204
    )


def test_davlat_kontentini_yangilash(
    client: TestClient, admin_headers: dict[str, str], uzbekistan: dict
) -> None:
    response = client.patch(
        f"/api/countries/{uzbekistan['id']}",
        headers=admin_headers,
        json={"content": [{"type": "paragraph", "text": "Yangi tavsif"}]},
    )
    assert response.status_code == 200
    assert response.json()["content"][0]["text"] == "Yangi tavsif"
    # Asl holatga qaytaramiz.
    client.patch(
        f"/api/countries/{uzbekistan['id']}",
        headers=admin_headers,
        json={"content": uzbekistan["content"]},
    )


def test_notogri_yil_rad_etiladi(
    client: TestClient, admin_headers: dict[str, str], uzbekistan: dict
) -> None:
    response = client.post(
        "/api/events",
        headers=admin_headers,
        json={"country_id": uzbekistan["id"], "title": "X", "start_year": 99999},
    )
    assert response.status_code == 422


def test_rasm_yuklashda_format_tekshiriladi(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    response = client.post(
        "/api/uploads/image",
        headers=admin_headers,
        files={"file": ("zararli.html", b"<html>salom</html>", "text/html")},
    )
    assert response.status_code == 415


def test_rasm_mazmuni_tekshiriladi(client: TestClient, admin_headers: dict[str, str]) -> None:
    """Content-Type to'g'ri bo'lsa ham, fayl mazmuni rasm bo'lishi shart."""
    response = client.post(
        "/api/uploads/image",
        headers=admin_headers,
        files={"file": ("soxta.png", b"bu aslida rasm emas", "image/png")},
    )
    assert response.status_code == 415


def test_haqiqiy_png_yuklanadi(client: TestClient, admin_headers: dict[str, str]) -> None:
    png = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
        b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    response = client.post(
        "/api/uploads/image",
        headers=admin_headers,
        files={"file": ("nuqta.png", png, "image/png")},
        data={"title": "Sinov rasmi"},
    )
    assert response.status_code == 201, response.text
    assert response.json()["url"].startswith("/media/")
    client.delete(f"/api/images/{response.json()['id']}", headers=admin_headers)


def test_kategoriya_slug_avtomatik(client: TestClient, admin_headers: dict[str, str]) -> None:
    created = client.post(
        "/api/categories", headers=admin_headers, json={"name": "Sulolalar", "kind": "event"}
    )
    assert created.status_code == 201
    assert created.json()["slug"] == "sulolalar"
    client.delete(f"/api/categories/{created.json()['id']}", headers=admin_headers)
