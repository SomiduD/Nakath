from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_full_horoscope_report_endpoint():
    r = client.post(
        "/api/report/horoscope",
        json={
            "name": "නිමල් පෙරේරා",
            "year": 1996,
            "month": 7,
            "day": 15,
            "hour": 8,
            "minute": 30,
            "city_id": "colombo",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert "horoscope" in data
    assert "birth_panchanga" in data
    assert "dasha" in data
    assert data["horoscope"]["timezone"]["offset_str"] == "+06:30"
    assert len(data["horoscope"]["planets"]) == 9
    assert len(data["dasha"]["maha_dashas"]) == 9
    assert data["birth_panchanga"]["tithi"]["number"] in range(1, 31)
