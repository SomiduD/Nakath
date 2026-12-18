"""
FastAPI Backend for Sri Lankan Sinhala Astrology, Nakath & Kendara Application.
"""

from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.core.dasha import calculate_dasha_from_balance, calculate_vimshottari_dasha
from app.core.ephemeris import calculate_horoscope
from app.core.panchanga import calculate_panchanga, calculate_personalized_nakath
from app.core.porondam import calculate_porondam
from app.core.predictions import (
    generate_manual_prediction_summary,
    generate_prediction_summary,
)
from app.core.timezone_sl import get_sri_lanka_utc_offset
from app.data.sinhala_constants import NAKSHATRAS, RASHIS
from app.data.sri_lanka_cities import SRI_LANKA_CITIES, search_cities
from app.data.sri_lanka_hospitals import SRI_LANKA_HOSPITALS, search_hospitals
from app.models.dasha import DashaRequest, DashaResponse, ManualDashaRequest
from app.models.horoscope import HoroscopeRequest, HoroscopeResponse
from app.models.panchanga import (
    PanchangaRequest,
    PanchangaResponse,
    PersonalizedNakathRequest,
    PersonalizedNakathResponse,
)
from app.models.porondam import PorondamRequest, PorondamResponse
from app.models.predictions import (
    ManualPredictionSummaryRequest,
    PredictionSummaryRequest,
    PredictionSummaryResponse,
)
from app.models.panchanga import PanchangaRequest as _PanchangaReq
from app.models.dasha import DashaRequest as _DashaReq

app = FastAPI(
    title="Lanka Nakath & Kendara API",
    description="100% Accurate Sri Lankan Vedic Astrology (Lahiri Sidereal) Backend powered by Swiss Ephemeris.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "engine": "pyswisseph", "ayanamsa": "SE_SIDM_LAHIRI"}


@app.get("/api/cities")
def list_cities(q: Optional[str] = Query(default=None, description="Search Sri Lankan cities in English or Sinhala")):
    results = search_cities(q) if q else SRI_LANKA_CITIES
    return {"count": len(results), "cities": results}


@app.get("/api/hospitals")
def list_hospitals(q: Optional[str] = Query(default=None, description="Search Sri Lankan maternity & teaching hospitals")):
    results = search_hospitals(q) if q else SRI_LANKA_HOSPITALS
    return {"count": len(results), "hospitals": results}


@app.get("/api/timezone")
def resolve_timezone(
    year: int = Query(..., ge=1900, le=2100),
    month: int = Query(..., ge=1, le=12),
    day: int = Query(..., ge=1, le=31),
    hour: int = Query(default=12, ge=0, le=23),
    minute: int = Query(default=0, ge=0, le=59),
):
    try:
        dt = datetime(year, month, day, hour, minute)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid date/time: {exc}")
    res = get_sri_lanka_utc_offset(dt)
    return {
        "offset_minutes": res.offset_minutes,
        "offset_str": res.offset_str,
        "period_en": res.period_en,
        "period_si": res.period_si,
        "local_iso": res.local_dt.isoformat(),
        "utc_iso": res.utc_dt.isoformat(),
    }


@app.post("/api/horoscope", response_model=HoroscopeResponse)
def generate_horoscope(request: HoroscopeRequest):
    try:
        return calculate_horoscope(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Calculation error: {exc}")


@app.get("/api/meta/astro")
def get_astro_metadata():
    """Return all 27 Nakshatras and 12 Rashis in Sinhala & English for UI selectors."""
    return {"nakshatras": NAKSHATRAS, "rashis": RASHIS}


@app.post("/api/panchanga", response_model=PanchangaResponse)
def generate_panchanga(request: PanchangaRequest):
    try:
        return calculate_panchanga(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Panchanga calculation error: {exc}")


@app.post("/api/nakath/personal", response_model=PersonalizedNakathResponse)
def generate_personalized_nakath(request: PersonalizedNakathRequest):
    try:
        return calculate_personalized_nakath(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Nakath calculation error: {exc}")


@app.post("/api/dasha", response_model=DashaResponse)
def generate_dasha(request: DashaRequest):
    try:
        return calculate_vimshottari_dasha(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Dasha calculation error: {exc}")


@app.post("/api/dasha/manual", response_model=DashaResponse)
def generate_manual_dasha(request: ManualDashaRequest):
    """Calculate 120-year Vimshottari Dasha from Birth Date + Nakshatra/Pada + Dasha Balance."""
    try:
        return calculate_dasha_from_balance(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Manual Dasha error: {exc}")


@app.post("/api/porondam", response_model=PorondamResponse)
def generate_porondam(request: PorondamRequest):
    try:
        return calculate_porondam(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Porondam calculation error: {exc}")


@app.post("/api/v1/predictions/summary", response_model=PredictionSummaryResponse)
def get_simple_sinhala_predictions_summary(request: PredictionSummaryRequest):
    """
    Standalone Simple Sinhala Life Predictions, Apala & Remedies Summary
    (සරල පලාපල, අපල සහ ශාන්තිකර්ම විස්තරය) for everyday non-technical users.
    """
    try:
        return generate_prediction_summary(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction summary error: {exc}")


@app.post("/api/v1/predictions/summary-manual", response_model=PredictionSummaryResponse)
def get_manual_sinhala_predictions_summary(request: ManualPredictionSummaryRequest):
    """
    Simple Sinhala Life Predictions, Apala & Remedies Summary directly from
    Birth Date + Janma Nakshatra/Pada + Dasha Balance (no exact birth time required).
    """
    try:
        return generate_manual_prediction_summary(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Manual prediction error: {exc}")


@app.post("/api/report/horoscope")
def generate_full_horoscope_report(request: HoroscopeRequest):
    """
    Aggregated Complete Sinhala Horoscope Report payload (Kendara + Birth Panchanga + Vimshottari Dasha)
    ready for printable A4 Sinhala PDF export.
    """
    try:
        horoscope = calculate_horoscope(request)
        panchanga = calculate_panchanga(
            _PanchangaReq(
                year=request.year,
                month=request.month,
                day=request.day,
                hour=request.hour,
                minute=request.minute,
                city_id=request.city_id,
                latitude=request.latitude,
                longitude=request.longitude,
            )
        )
        dasha = calculate_vimshottari_dasha(
            _DashaReq(
                name=request.name,
                year=request.year,
                month=request.month,
                day=request.day,
                hour=request.hour,
                minute=request.minute,
                second=request.second,
                city_id=request.city_id,
                latitude=request.latitude,
                longitude=request.longitude,
            )
        )
        return {
            "horoscope": horoscope,
            "birth_panchanga": panchanga,
            "dasha": dasha,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Report generation error: {exc}")
