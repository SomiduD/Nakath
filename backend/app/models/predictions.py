from typing import List, Literal, Optional
from pydantic import BaseModel, Field

StatusLevel = Literal["favorable", "balanced", "challenging"]


class PredictionSummaryRequest(BaseModel):
    name: Optional[str] = Field(default=None, description="Person's name")
    year: int = Field(..., ge=1900, le=2100)
    month: int = Field(..., ge=1, le=12)
    day: int = Field(..., ge=1, le=31)
    hour: int = Field(..., ge=0, le=23)
    minute: int = Field(..., ge=0, le=59)
    second: int = Field(default=0, ge=0, le=59)
    city_id: Optional[str] = Field(default="colombo")
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    reference_date: Optional[str] = Field(
        default=None,
        description="Optional YYYY-MM-DD date to anchor transits & Dasha (defaults to today)",
    )
    use_ai_polish: bool = Field(
        default=False,
        description="Optional Gemini API narrative polish (grounded strictly in calculated facts)",
    )


class ManualPredictionSummaryRequest(BaseModel):
    """
    Manual Kendara input mode: Birth Date + Janma Nakshatra & Pada + Dasha Balance (Y/M/D)
    + optional Lagna (no exact birth time required).
    """
    name: Optional[str] = None
    year: int = Field(..., ge=1900, le=2100)
    month: int = Field(..., ge=1, le=12)
    day: int = Field(..., ge=1, le=31)
    nakshatra_id: int = Field(..., ge=1, le=27)
    nakshatra_pada: int = Field(..., ge=1, le=4)
    balance_years: int = Field(..., ge=0, le=20)
    balance_months: int = Field(default=0, ge=0, le=11)
    balance_days: int = Field(default=0, ge=0, le=30)
    lagna_rashi_id: Optional[int] = Field(default=None, ge=1, le=12)
    reference_date: Optional[str] = Field(default=None)
    use_ai_polish: bool = Field(default=False)


class GocharaHighlight(BaseModel):
    planet_key: str
    planet_si: str
    transit_rashi_id: int
    transit_rashi_si: str
    house_from_moon: int
    house_from_lagna: int
    status: StatusLevel
    status_si: str
    summary_si: str


class DetectedApala(BaseModel):
    code: str
    title_si: str
    planet_key: str
    planet_si: str
    severity: Literal["high", "medium", "low"]
    severity_si: str
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    is_active: bool
    simple_explanation_si: str


class TimelinePeriod(BaseModel):
    label_si: str
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    status: StatusLevel
    status_si: str
    reason_si: str
    advice_si: str


class LifeAreaGuidance(BaseModel):
    key: Literal["career", "finance", "family", "health"]
    title_si: str
    status: StatusLevel
    status_si: str
    what_to_expect_si: List[str]
    what_to_avoid_si: List[str]


class BodhiPoojaPlan(BaseModel):
    planet_si: str
    recommended_days_count: int
    best_weekday_si: str
    flowers_and_colors_si: str
    oil_lamp_si: str
    steps_si: List[str]


class RemedyGuidance(BaseModel):
    apala_title_si: str
    planet_key: str
    bodhi_pooja: BodhiPoojaPlan
    pirith_si: List[str]
    meritorious_deeds_si: List[str]
    daily_advice_si: List[str]


class PredictionSummaryResponse(BaseModel):
    name: Optional[str]
    reference_date: str
    lagna_si: str
    moon_rashi_si: str
    janma_nakshatra_si: str
    overall_status: StatusLevel
    overall_status_si: str
    executive_summary_si: str
    ai_polished: bool
    current_dasha_label_si: str
    current_maha_period: str
    current_antar_period: str
    gochara_highlights: List[GocharaHighlight]
    detected_apalas: List[DetectedApala]
    timeline: List[TimelinePeriod]
    life_areas: List[LifeAreaGuidance]
    remedies: List[RemedyGuidance]
