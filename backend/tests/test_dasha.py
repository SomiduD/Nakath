import math
from fastapi.testclient import TestClient

from app.core.dasha import DAYS_PER_YEAR, VIMSHOTTARI_YEARS, calculate_vimshottari_dasha
from app.main import app
from app.models.dasha import DashaRequest

client = TestClient(app)


def test_vimshottari_120_year_sum():
    assert sum(VIMSHOTTARI_YEARS.values()) == 120


def test_vimshottari_dasha_continuity_and_math():
    req = DashaRequest(
        name="කමල්",
        year=1996,
        month=7,
        day=15,
        hour=8,
        minute=30,
        city_id="colombo",
        reference_date="2026-04-14",
    )
    res = calculate_vimshottari_dasha(req)

    # Must have all 9 Maha Dashas in cycle
    assert len(res.maha_dashas) == 9
    assert res.maha_dashas[0].is_birth_dasha is True
    assert res.maha_dashas[0].start_date == "1996-07-15"

    # Zero gaps between consecutive Maha Dashas
    for i in range(len(res.maha_dashas) - 1):
        assert res.maha_dashas[i].end_date == res.maha_dashas[i + 1].start_date

    # Check a full (non-birth) Maha Dasha's Antardasha & Pratyantardasha math
    full_maha = res.maha_dashas[1]
    assert len(full_maha.antardashas) == 9
    # Sum of Antardasha durations equals Maha Dasha years * DAYS_PER_YEAR
    total_a_days = sum(a.duration_days for a in full_maha.antardashas)
    assert math.isclose(total_a_days, full_maha.years * DAYS_PER_YEAR, abs_tol=1.5)

    # Each Antardasha in a full Maha Dasha has 9 Pratyantardashas whose sum equals Antardasha days
    for a in full_maha.antardashas:
        assert len(a.pratyantardashas) == 9
        p_sum = sum(p.duration_days for p in a.pratyantardashas)
        assert math.isclose(p_sum, a.duration_days, abs_tol=1.5)

    # Current Dasha must be detected for 2026-04-14
    assert res.current_dasha is not None
    assert res.current_dasha.reference_date == "2026-04-14"


def test_dasha_api_endpoint():
    r = client.post(
        "/api/dasha",
        json={
            "name": "නිමල්",
            "year": 1990,
            "month": 5,
            "day": 20,
            "hour": 14,
            "minute": 15,
            "city_id": "kandy",
            "reference_date": "2025-01-01",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert len(data["maha_dashas"]) == 9
    assert data["balance_at_birth"]["years"] >= 0
    assert data["current_dasha"]["reference_date"] == "2025-01-01"
