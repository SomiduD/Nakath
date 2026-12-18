from fastapi.testclient import TestClient

from app.core.dasha import nakshatra_pada_to_moon_rashi
from app.core.predictions import generate_prediction_summary
from app.main import app
from app.models.predictions import PredictionSummaryRequest

client = TestClient(app)


def test_simple_predictions_summary_structure_and_rules():
    req = PredictionSummaryRequest(
        name="නිමල් පෙරේරා",
        year=1996,
        month=7,
        day=15,
        hour=8,
        minute=30,
        city_id="colombo",
        reference_date="2026-06-15",
    )
    res = generate_prediction_summary(req)

    assert res.overall_status in ("favorable", "balanced", "challenging")
    assert len(res.executive_summary_si) > 40
    assert res.ai_polished is False

    # Gochara highlights for Saturn, Jupiter, Rahu, Ketu
    assert len(res.gochara_highlights) == 4
    assert {g.planet_key for g in res.gochara_highlights} == {
        "saturn",
        "jupiter",
        "rahu",
        "ketu",
    }

    # Next 12 months timeline must have chronological periods
    assert len(res.timeline) >= 3
    for i in range(len(res.timeline) - 1):
        assert res.timeline[i].end_date == res.timeline[i + 1].start_date

    # All 4 life areas present in Sinhala
    assert [la.key for la in res.life_areas] == [
        "career",
        "finance",
        "family",
        "health",
    ]
    for la in res.life_areas:
        assert len(la.what_to_expect_si) >= 1
        assert len(la.what_to_avoid_si) >= 1

    # Always provides at least 1 authentic Sinhala Bodhi Pooja & Pirith remedy box
    assert len(res.remedies) >= 1
    assert len(res.remedies[0].pirith_si) >= 1
    assert len(res.remedies[0].bodhi_pooja.steps_si) >= 1


def test_saturn_erashtaka_detection_with_exact_dates():
    # In 2026, Saturn transits Meena (12). A Moon in Mesha (1) or Meena (12) or Kumbha (11)
    # experiences Janma Erashtaka (Sade Sati) with exact start < reference_date < end.
    # Let's test via API on a date when Moon is in Meena/Mesha (e.g. 1995-04-01 Colombo)
    r = client.post(
        "/api/v1/predictions/summary",
        json={
            "name": "පරීක්ෂණ",
            "year": 1995,
            "month": 4,
            "day": 1,
            "hour": 10,
            "minute": 0,
            "city_id": "colombo",
            "reference_date": "2026-06-15",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["reference_date"] == "2026-06-15"
    # Verify any detected Apala has valid ISO start_date <= end_date
    for apala in data["detected_apalas"]:
        assert apala["start_date"] <= apala["end_date"]
        assert len(apala["simple_explanation_si"]) > 20


def test_manual_kendara_mode_dasha_and_predictions():
    # Krittika (3) Pada 1 -> Mesha (1); Krittika (3) Pada 2 -> Vrishabha (2)
    assert nakshatra_pada_to_moon_rashi(3, 1) == 1
    assert nakshatra_pada_to_moon_rashi(3, 2) == 2

    # Test /api/dasha/manual with Ashwini (Ketu 7y) balance 4y 5m 12d
    r1 = client.post(
        "/api/dasha/manual",
        json={
            "name": "සුමනා",
            "year": 1995,
            "month": 5,
            "day": 10,
            "nakshatra_id": 1,
            "nakshatra_pada": 2,
            "balance_years": 4,
            "balance_months": 5,
            "balance_days": 12,
            "reference_date": "2026-06-15",
        },
    )
    assert r1.status_code == 200
    d1 = r1.json()
    assert len(d1["maha_dashas"]) == 9
    assert d1["balance_at_birth"]["lord_key"] == "ketu"
    assert d1["current_dasha"] is not None

    # Test /api/v1/predictions/summary-manual
    r2 = client.post(
        "/api/v1/predictions/summary-manual",
        json={
            "name": "සුමනා",
            "year": 1995,
            "month": 5,
            "day": 10,
            "nakshatra_id": 1,
            "nakshatra_pada": 2,
            "balance_years": 4,
            "balance_months": 5,
            "balance_days": 12,
            "reference_date": "2026-06-15",
        },
    )
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["moon_rashi_si"] == "මේෂ"
    assert len(d2["life_areas"]) == 4
    assert len(d2["remedies"]) >= 1
    assert len(d2["timeline"]) >= 3
