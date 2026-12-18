from fastapi.testclient import TestClient

from app.core.panchanga import calculate_panchanga, calculate_personalized_nakath
from app.main import app
from app.models.panchanga import PanchangaRequest, PersonalizedNakathRequest

client = TestClient(app)


def test_panchanga_colombo_sunrise_and_limbs():
    # 2025-04-14 (Monday — Sinhala & Tamil New Year in Colombo)
    res = calculate_panchanga(
        PanchangaRequest(year=2025, month=4, day=14, city_id="colombo")
    )

    # Colombo sunrise in mid-April is ~05:59–06:06, sunset ~18:15–18:22
    sr_h, sr_m = map(int, res.sunrise_time.split(":"))
    ss_h, ss_m = map(int, res.sunset_time.split(":"))
    assert 5 <= sr_h <= 6
    assert 18 <= ss_h <= 18

    # 2025-04-14 is Monday (සඳුදා), Rahu Kalaya is 2nd segment (~07:30–09:00), Maru = North-West (වයඹ)
    assert res.vara.name_en == "Monday"
    assert res.vara.name_si == "සඳුදා"
    assert res.maru.direction_si == "වයඹ"

    rk_start_h = int(res.rahu_kalaya_day.start_time.split(":")[0])
    assert rk_start_h == 7

    # 24 Horas total (12 day + 12 night), first Hora on Monday must be Moon (සඳු)
    assert len(res.horas) == 24
    assert res.horas[0].lord_key == "moon"
    assert res.horas[0].period == "day"
    assert res.horas[12].period == "night"

    # All 5 limbs present with valid IDs
    assert 1 <= res.tithi.number <= 30
    assert 1 <= res.nakshatra.id <= 27
    assert 1 <= res.yoga.id <= 27
    assert 0 <= res.karana.slot <= 59
    assert len(res.subha_horas) > 0


def test_personalized_nakath_tarabala_and_chandrabala():
    # Evaluate Sampat Tara (transit - birth = 1 -> 2nd Tara = Sampat)
    # First get transit nakshatra & moon rashi for 2025-04-14
    p = calculate_panchanga(PanchangaRequest(year=2025, month=4, day=14, city_id="colombo"))
    birth_nak = ((p.nakshatra.id - 2) % 27) + 1  # so transit is 2nd from birth -> Sampat
    birth_rashi = p.moon_rashi_id  # 1st house -> auspicious Chandrabala

    res = calculate_personalized_nakath(
        PersonalizedNakathRequest(
            target_year=2025,
            target_month=4,
            target_day=14,
            city_id="colombo",
            birth_nakshatra_id=birth_nak,
            birth_moon_rashi_id=birth_rashi,
        )
    )
    assert res.tarabala.tara_id == 2
    assert res.tarabala.name_si == "සම්පත්"
    assert res.tarabala.status == "auspicious"
    assert res.chandrabala.house_from_janma == 1
    assert res.chandrabala.is_chandrashtama is False
    assert res.overall_rating in ("excellent", "good")
    assert len(res.recommended_windows) > 0

    # Now test Chandrashtama (transit Moon in 8th from birth Moon) -> must be 'avoid'
    birth_rashi_8th = ((p.moon_rashi_id - 8) % 12) + 1
    res_avoid = calculate_personalized_nakath(
        PersonalizedNakathRequest(
            target_year=2025,
            target_month=4,
            target_day=14,
            city_id="colombo",
            birth_nakshatra_id=birth_nak,
            birth_moon_rashi_id=birth_rashi_8th,
        )
    )
    assert res_avoid.chandrabala.is_chandrashtama is True
    assert res_avoid.overall_rating == "avoid"
    assert len(res_avoid.recommended_windows) == 0


def test_panchanga_and_nakath_api_routes():
    r1 = client.post(
        "/api/panchanga",
        json={"year": 2026, "month": 4, "day": 14, "city_id": "kandy"},
    )
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["location_name_si"] == "මහනුවර"
    assert len(d1["horas"]) == 24

    r2 = client.post(
        "/api/nakath/personal",
        json={
            "target_year": 2026,
            "target_month": 4,
            "target_day": 14,
            "city_id": "colombo",
            "birth_year": 1996,
            "birth_month": 7,
            "birth_day": 15,
            "birth_hour": 8,
            "birth_minute": 30,
            "birth_city_id": "colombo",
        },
    )
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["tarabala"]["tara_id"] in range(1, 10)
    assert d2["chandrabala"]["house_from_janma"] in range(1, 13)
