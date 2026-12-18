from typing import List, Optional
from pydantic import BaseModel, Field


class DashaRequest(BaseModel):
    name: Optional[str] = None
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
        description="Optional YYYY-MM-DD date to check active running Dasha (defaults to today)",
    )


class ManualDashaRequest(BaseModel):
    """Input mode for users who only have Birth Date + Janma Nakshatra/Pada + Dasha Balance from an existing Kendara."""
    name: Optional[str] = None
    year: int = Field(..., ge=1900, le=2100)
    month: int = Field(..., ge=1, le=12)
    day: int = Field(..., ge=1, le=31)
    nakshatra_id: int = Field(..., ge=1, le=27)
    nakshatra_pada: int = Field(..., ge=1, le=4)
    balance_years: int = Field(..., ge=0, le=20)
    balance_months: int = Field(default=0, ge=0, le=11)
    balance_days: int = Field(default=0, ge=0, le=30)
    reference_date: Optional[str] = Field(default=None)


class DashaBalance(BaseModel):
    lord_key: str
    lord_en: str
    lord_si: str
    years: int
    months: int
    days: int
    total_years: float
    formatted_si: str


class PratyantardashaItem(BaseModel):
    lord_key: str
    lord_en: str
    lord_si: str
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    duration_days: float
    is_current: bool


class AntardashaItem(BaseModel):
    lord_key: str
    lord_en: str
    lord_si: str
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    duration_days: float
    is_current: bool
    pratyantardashas: List[PratyantardashaItem]


class MahaDashaItem(BaseModel):
    lord_key: str
    lord_en: str
    lord_si: str
    years: int
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    is_birth_dasha: bool
    is_current: bool
    antardashas: List[AntardashaItem]


class CurrentDashaSummary(BaseModel):
    reference_date: str
    maha_lord_si: str
    maha_period: str
    antar_lord_si: str
    antar_period: str
    pratyantar_lord_si: str
    pratyantar_period: str


class DashaResponse(BaseModel):
    name: Optional[str]
    birth_date_str: str
    janma_nakshatra_id: int
    janma_nakshatra_si: str
    janma_nakshatra_pada: int
    moon_longitude: float
    balance_at_birth: DashaBalance
    current_dasha: Optional[CurrentDashaSummary]
    maha_dashas: List[MahaDashaItem]
