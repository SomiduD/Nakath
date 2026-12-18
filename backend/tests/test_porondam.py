from fastapi.testclient import TestClient

from app.core.porondam import calculate_porondam
from app.main import app
from app.models.porondam import PersonBirthInput, PorondamRequest

client = TestClient(app)


def test_visi_porondam_returns_all_20_factors_and_doshas():
    req = PorondamRequest(
        bride=PersonBirthInput(
            name="නිමලි",
            year=1998,
            month=3,
            day=12,
            hour=9,
            minute=15,
            city_id="colombo",
        ),
        groom=PersonBirthInput(
            name="කසුන්",
            year=1996,
            month=7,
            day=15,
            hour=8,
            minute=30,
            city_id="kandy",
        ),
    )
    res = calculate_porondam(req)

    # All 20 Porondam must be returned in order 1..20
    assert len(res.factors) == 20
    assert [f.id for f in res.factors] == list(range(1, 21))
    assert res.max_score == 20.0
    assert 0.0 <= res.total_score <= 20.0
    assert res.matched_count + res.moderate_count + res.unmatched_count == 20

    # Kuja Dosha & Shani Mangala reports populated
    assert 1 <= res.kuja_dosha.bride.mars_house_from_lagna <= 12
    assert 1 <= res.kuja_dosha.groom.mars_house_from_lagna <= 12
    assert isinstance(res.kuja_dosha.is_compatible, bool)
    assert isinstance(res.shani_mangala.is_compatible, bool)


def test_porondam_api_endpoint():
    r = client.post(
        "/api/porondam",
        json={
            "bride": {
                "name": "සඳුනි",
                "year": 1999,
                "month": 11,
                "day": 5,
                "hour": 14,
                "minute": 20,
                "city_id": "galle",
            },
            "groom": {
                "name": "චමින්ද",
                "year": 1995,
                "month": 4,
                "day": 14,
                "hour": 6,
                "minute": 45,
                "city_id": "colombo",
            },
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert len(data["factors"]) == 20
    assert data["bride"]["name"] == "සඳුනි"
    assert data["groom"]["name"] == "චමින්ද"
