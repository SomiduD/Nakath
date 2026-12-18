from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class HoroscopeRequest(BaseModel):
    name: Optional[str] = Field(default=None, description="Person's name (Sinhala or English)")
    year: int = Field(..., ge=1900, le=2100)
    month: int = Field(..., ge=1, le=12)
    day: int = Field(..., ge=1, le=31)
    hour: int = Field(..., ge=0, le=23)
    minute: int = Field(..., ge=0, le=59)
    second: int = Field(default=0, ge=0, le=59)
    city_id: Optional[str] = Field(default="colombo", description="Sri Lankan city or hospital ID")
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    location_name: Optional[str] = Field(
        default=None,
        description="Optional custom place/hospital display name when using exact coordinates",
    )
    node_type: Literal["true", "mean"] = Field(
        default="true",
        description="Rahu/Ketu node calculation: 'true' (True Node, Sri Lankan standard) or 'mean'",
    )


class DMS(BaseModel):
    degrees: int
    minutes: int
    seconds: int
    formatted: str


class PlanetPosition(BaseModel):
    key: str
    name_en: str
    name_si: str
    abbr_si: str
    longitude: float
    degree_in_rashi: float
    dms_in_rashi: DMS
    rashi_id: int
    rashi_en: str
    rashi_si: str
    house: int
    navamsa_rashi_id: int
    navamsa_rashi_en: str
    navamsa_rashi_si: str
    navamsa_house: int
    nakshatra_id: int
    nakshatra_en: str
    nakshatra_si: str
    nakshatra_lord: str
    nakshatra_pada: int
    speed: float
    is_retrograde: bool
    dignity: str
    dignity_si: str


class LagnaInfo(BaseModel):
    longitude: float
    degree_in_rashi: float
    dms_in_rashi: DMS
    rashi_id: int
    rashi_en: str
    rashi_si: str
    lord: str
    navamsa_rashi_id: int
    navamsa_rashi_en: str
    navamsa_rashi_si: str
    nakshatra_id: int
    nakshatra_en: str
    nakshatra_si: str
    nakshatra_pada: int


class HouseChartCell(BaseModel):
    house: int  # 1..12
    rashi_id: int  # 1..12
    rashi_en: str
    rashi_si: str
    rashi_short_si: str
    planets: List[Dict[str, str | bool]]


class TimezoneMeta(BaseModel):
    offset_minutes: int
    offset_str: str
    period_en: str
    period_si: str
    local_iso: str
    utc_iso: str


class LocationMeta(BaseModel):
    city_id: Optional[str]
    name_en: str
    name_si: str
    district_si: Optional[str]
    latitude: float
    longitude: float


class HoroscopeResponse(BaseModel):
    name: Optional[str]
    julian_day_ut: float
    ayanamsa_name: str
    ayanamsa_degrees: float
    ayanamsa_dms: DMS
    node_type: str
    timezone: TimezoneMeta
    location: LocationMeta
    lagna: LagnaInfo
    moon_rashi_si: str
    janma_nakshatra_si: str
    janma_nakshatra_pada: int
    planets: List[PlanetPosition]
    lagna_chart: List[HouseChartCell]
    navamsa_chart: List[HouseChartCell]
