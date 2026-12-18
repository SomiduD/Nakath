from typing import List, Optional
from pydantic import BaseModel, Field


class PanchangaRequest(BaseModel):
    year: int = Field(..., ge=1900, le=2100)
    month: int = Field(..., ge=1, le=12)
    day: int = Field(..., ge=1, le=31)
    hour: Optional[int] = Field(default=None, ge=0, le=23, description="Optional time; defaults to local sunrise")
    minute: Optional[int] = Field(default=None, ge=0, le=59)
    city_id: Optional[str] = Field(default="colombo")
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)


class TimeWindow(BaseModel):
    start_time: str  # HH:MM
    end_time: str    # HH:MM
    start_iso: str
    end_iso: str


class TithiInfo(BaseModel):
    number: int  # 1..30
    paksha_en: str
    paksha_si: str
    name_en: str
    name_si: str
    full_name_si: str
    is_auspicious: bool
    ends_at_time: str
    ends_at_iso: str


class NakshatraPanchangaInfo(BaseModel):
    id: int  # 1..27
    name_en: str
    name_si: str
    pada: int
    lord_key: str
    lord_si: str
    ends_at_time: str
    ends_at_iso: str


class YogaInfo(BaseModel):
    id: int  # 1..27
    name_en: str
    name_si: str
    is_auspicious: bool
    ends_at_time: str
    ends_at_iso: str


class KaranaInfo(BaseModel):
    slot: int  # 0..59
    name_en: str
    name_si: str
    is_auspicious: bool
    ends_at_time: str
    ends_at_iso: str


class VaraPanchangaInfo(BaseModel):
    weekday_sun0: int
    name_en: str
    name_si: str
    lord_key: str
    lord_si: str


class MaruInfo(BaseModel):
    direction_en: str
    direction_si: str
    safe_direction_si: str
    advice_si: str


class HoraSlot(BaseModel):
    index: int  # 1..24
    period: str  # "day" | "night"
    period_si: str
    lord_key: str
    lord_si: str
    start_time: str
    end_time: str
    quality: str  # "auspicious" | "moderate" | "inauspicious"
    quality_si: str
    purpose_si: str
    overlaps_rahu_kalaya: bool


class PanchangaResponse(BaseModel):
    date_str: str
    reference_time: str
    timezone_offset_str: str
    location_name_en: str
    location_name_si: str
    sunrise_time: str
    sunset_time: str
    next_sunrise_time: str
    moon_rashi_id: int
    moon_rashi_si: str
    sun_rashi_id: int
    sun_rashi_si: str
    vara: VaraPanchangaInfo
    tithi: TithiInfo
    nakshatra: NakshatraPanchangaInfo
    yoga: YogaInfo
    karana: KaranaInfo
    rahu_kalaya_day: TimeWindow
    rahu_kalaya_night: TimeWindow
    maru: MaruInfo
    horas: List[HoraSlot]
    subha_horas: List[HoraSlot]


class PersonalizedNakathRequest(BaseModel):
    # Target date to evaluate Nakath
    target_year: int = Field(..., ge=1900, le=2100)
    target_month: int = Field(..., ge=1, le=12)
    target_day: int = Field(..., ge=1, le=31)
    city_id: Optional[str] = Field(default="colombo")
    # Birth chart info — either direct Janma Nakshatra + Moon Rashi, or full birth date/time
    birth_nakshatra_id: Optional[int] = Field(default=None, ge=1, le=27)
    birth_moon_rashi_id: Optional[int] = Field(default=None, ge=1, le=12)
    birth_year: Optional[int] = Field(default=None, ge=1900, le=2100)
    birth_month: Optional[int] = Field(default=None, ge=1, le=12)
    birth_day: Optional[int] = Field(default=None, ge=1, le=31)
    birth_hour: Optional[int] = Field(default=None, ge=0, le=23)
    birth_minute: Optional[int] = Field(default=None, ge=0, le=59)
    birth_city_id: Optional[str] = Field(default="colombo")


class TarabalaResult(BaseModel):
    tara_id: int
    name_en: str
    name_si: str
    status: str  # auspicious | moderate | inauspicious
    status_si: str
    description_si: str


class ChandrabalaResult(BaseModel):
    house_from_janma: int  # 1..12
    is_chandrashtama: bool
    status: str  # auspicious | moderate | inauspicious
    status_si: str
    description_si: str


class RecommendedWindow(BaseModel):
    start_time: str
    end_time: str
    hora_lord_si: str
    quality_si: str
    purpose_si: str
    avoid_direction_si: str


class PersonalizedNakathResponse(BaseModel):
    target_date_str: str
    birth_nakshatra_id: int
    birth_nakshatra_si: str
    birth_moon_rashi_id: int
    birth_moon_rashi_si: str
    transit_nakshatra_id: int
    transit_nakshatra_si: str
    transit_moon_rashi_id: int
    transit_moon_rashi_si: str
    tarabala: TarabalaResult
    chandrabala: ChandrabalaResult
    overall_rating: str  # excellent | good | moderate | avoid
    overall_rating_si: str
    summary_si: str
    panchanga: PanchangaResponse
    recommended_windows: List[RecommendedWindow]
