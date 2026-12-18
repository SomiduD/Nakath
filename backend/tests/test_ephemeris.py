from datetime import datetime
import math
from fastapi.testclient import TestClient

from app.core.ephemeris import (
    calculate_horoscope,
    longitude_to_nakshatra,
    longitude_to_navamsa_rashi,
    longitude_to_rashi,
)
from app.core.timezone_sl import get_sri_lanka_utc_offset
from app.main import app
from app.models.horoscope import HoroscopeRequest

client = TestClient(app)


def test_sri_lanka_historical_timezones():
    # Pre-WWII (1940): UTC+5:30
    assert get_sri_lanka_utc_offset(datetime(1940, 6, 15, 10, 0)).offset_minutes == 330
    # WWII Phase 1 (Jan–Aug 1942): UTC+6:00
    assert get_sri_lanka_utc_offset(datetime(1942, 3, 1, 10, 0)).offset_minutes == 360
    # WWII Phase 2 (Sep 1942–Oct 1945): UTC+6:30
    assert get_sri_lanka_utc_offset(datetime(1944, 5, 10, 10, 0)).offset_minutes == 390
    # Post-WWII (Oct 1945–May 1996): UTC+5:30
    assert get_sri_lanka_utc_offset(datetime(1990, 8, 20, 14, 30)).offset_minutes == 330
    assert get_sri_lanka_utc_offset(datetime(1996, 5, 24, 23, 59)).offset_minutes == 330
    # 1996 DST (May 25–Oct 25, 1996): UTC+6:30
    assert get_sri_lanka_utc_offset(datetime(1996, 5, 25, 0, 0)).offset_minutes == 390
    assert get_sri_lanka_utc_offset(datetime(1996, 10, 25, 23, 59)).offset_minutes == 390
    # 1996–2006 UTC+6:00
    assert get_sri_lanka_utc_offset(datetime(1996, 10, 26, 0, 0)).offset_minutes == 360
    assert get_sri_lanka_utc_offset(datetime(2000, 1, 1, 12, 0)).offset_minutes == 360
    assert get_sri_lanka_utc_offset(datetime(2006, 4, 14, 23, 59)).offset_minutes == 360
    # 2006–Present: UTC+5:30
    assert get_sri_lanka_utc_offset(datetime(2006, 4, 15, 0, 0)).offset_minutes == 330
    assert get_sri_lanka_utc_offset(datetime(2025, 4, 14, 6, 0)).offset_minutes == 330


def test_rashi_navamsa_nakshatra_math():
    # 0° Aries -> Mesha (1), Navamsa Mesha (1), Ashwini (1) Pada 1
    assert longitude_to_rashi(0.5) == (1, 0.5)
    assert longitude_to_navamsa_rashi(0.5) == 1
    assert longitude_to_nakshatra(0.5) == (1, 1)

    # 30.5° (0°30' Taurus / Vrishabha) -> Rashi 2, Navamsa Makara (10), Krittika (3) Pada 2
    assert longitude_to_rashi(30.5) == (2, 0.5)
    assert longitude_to_navamsa_rashi(30.5) == 10
    assert longitude_to_nakshatra(30.5) == (3, 2)

    # 60.5° (0°30' Gemini / Mithuna) -> Rashi 3, Navamsa Thula (7), Mrigashira (5) Pada 3
    assert longitude_to_navamsa_rashi(60.5) == 7
    assert longitude_to_nakshatra(60.5) == (5, 3)

    # 90.5° (0°30' Cancer / Kataka) -> Rashi 4, Navamsa Kataka (4), Punarvasu (7) Pada 4
    assert longitude_to_navamsa_rashi(90.5) == 4
    assert longitude_to_nakshatra(90.5) == (7, 4)


def test_horoscope_calculation_accuracy():
    # 2000-01-01 12:00 Colombo (UTC+6:00 -> 06:00 UT)
    req = HoroscopeRequest(
        name="පරීක්ෂණ කේන්දරය",
        year=2000,
        month=1,
        day=1,
        hour=12,
        minute=0,
        second=0,
        city_id="colombo",
    )
    res = calculate_horoscope(req)

    # Verify historical timezone was UTC+6:00
    assert res.timezone.offset_minutes == 360
    assert res.timezone.offset_str == "+06:00"

    # Verify Lahiri Ayanamsa around J2000 (~23.85°)
    assert 23.80 < res.ayanamsa_degrees < 23.90

    # Verify all 9 planets returned
    assert len(res.planets) == 9
    planets = {p.key: p for p in res.planets}

    # Sun on Jan 1, 2000 is in Sagittarius (Dhanu, rashi_id=9, ~16° Dhanu sidereal)
    assert planets["sun"].rashi_id == 9
    assert 15.0 < planets["sun"].degree_in_rashi < 17.5

    # Rahu and Ketu must be exactly 180° apart
    diff = abs((planets["ketu"].longitude - planets["rahu"].longitude) % 360.0 - 180.0)
    assert math.isclose(diff, 0.0, abs_tol=1e-4)

    # 12 houses in both Lagna and Navamsa charts
    assert len(res.lagna_chart) == 12
    assert len(res.navamsa_chart) == 12
    assert res.lagna_chart[0].rashi_id == res.lagna.rashi_id
    assert res.navamsa_chart[0].rashi_id == res.lagna.navamsa_rashi_id


def test_api_endpoints():
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["ayanamsa"] == "SE_SIDM_LAHIRI"

    cities = client.get("/api/cities?q=kandy")
    assert cities.status_code == 200
    assert cities.json()["count"] >= 1
    assert cities.json()["cities"][0]["name_si"] == "මහනුවර"

    tz = client.get("/api/timezone?year=1996&month=7&day=15&hour=10&minute=30")
    assert tz.status_code == 200
    assert tz.json()["offset_str"] == "+06:30"

    horo = client.post(
        "/api/horoscope",
        json={
            "name": "කමල්",
            "year": 1995,
            "month": 4,
            "day": 14,
            "hour": 6,
            "minute": 30,
            "city_id": "kandy",
        },
    )
    assert horo.status_code == 200
    data = horo.json()
    # April 14 is Sinhala New Year — Sun enters Mesha (1) or is at end of Meena (12)
    sun = next(p for p in data["planets"] if p["key"] == "sun")
    assert sun["rashi_id"] in (12, 1)


def test_hospitals_and_custom_coordinates():
    h = client.get("/api/hospitals?q=castle")
    assert h.status_code == 200
    hdata = h.json()
    assert hdata["count"] >= 1
    assert hdata["hospitals"][0]["id"] == "hosp-castle-street"

    # Calculate horoscope directly using hospital ID
    r_hosp = client.post(
        "/api/horoscope",
        json={
            "name": "පරීක්ෂණ",
            "year": 2000,
            "month": 5,
            "day": 15,
            "hour": 9,
            "minute": 30,
            "city_id": "hosp-castle-street",
        },
    )
    assert r_hosp.status_code == 200
    assert "කාසල්" in r_hosp.json()["location"]["name_si"]

    # Calculate horoscope using exact custom coordinates
    r_coord = client.post(
        "/api/horoscope",
        json={
            "name": "ඛණ්ඩාංක",
            "year": 2000,
            "month": 5,
            "day": 15,
            "hour": 9,
            "minute": 30,
            "city_id": None,
            "latitude": 6.9114,
            "longitude": 79.8828,
            "location_name": "කාසල් රෝහල (GPS)",
        },
    )
    assert r_coord.status_code == 200
    assert r_coord.json()["location"]["name_si"] == "කාසල් රෝහල (GPS)"
    assert abs(r_coord.json()["location"]["latitude"] - 6.9114) < 1e-4
