from typing import List, Optional
from pydantic import BaseModel, Field


class PersonBirthInput(BaseModel):
    name: Optional[str] = None
    year: int = Field(..., ge=1900, le=2100)
    month: int = Field(..., ge=1, le=12)
    day: int = Field(..., ge=1, le=31)
    hour: int = Field(..., ge=0, le=23)
    minute: int = Field(..., ge=0, le=59)
    city_id: Optional[str] = Field(default="colombo")


class PorondamRequest(BaseModel):
    bride: PersonBirthInput
    groom: PersonBirthInput


class PorondamFactor(BaseModel):
    id: int  # 1..20
    name_en: str
    name_si: str
    bride_value_si: str
    groom_value_si: str
    status: str  # "auspicious" | "moderate" | "inauspicious"
    status_si: str  # "සුභ" | "මධ්‍යම" | "අසුභ"
    score: float  # 0.0, 0.5, or 1.0
    max_score: float = 1.0
    is_critical: bool = False
    explanation_si: str


class IndividualDoshaStatus(BaseModel):
    has_dosha: bool
    is_cancelled: bool
    effective_dosha: bool
    mars_house_from_lagna: int
    mars_house_from_moon: int
    mars_house_from_venus: int
    mars_rashi_si: str
    cancellations_si: List[str]
    summary_si: str


class KujaDoshaComparison(BaseModel):
    bride: IndividualDoshaStatus
    groom: IndividualDoshaStatus
    is_compatible: bool
    verdict_si: str


class ShaniMangalaIndividual(BaseModel):
    has_shani_mangala: bool
    saturn_house: int
    mars_house: int
    relationship_si: str
    summary_si: str


class ShaniMangalaComparison(BaseModel):
    bride: ShaniMangalaIndividual
    groom: ShaniMangalaIndividual
    is_compatible: bool
    verdict_si: str


class RahuKetuIndividual(BaseModel):
    has_rahu_ketu_dosha: bool
    rahu_house: int
    ketu_house: int
    summary_si: str


class RahuKetuComparison(BaseModel):
    bride: RahuKetuIndividual
    groom: RahuKetuIndividual
    is_compatible: bool
    verdict_si: str


class PartnerSummary(BaseModel):
    name: str
    lagna_si: str
    moon_rashi_si: str
    nakshatra_si: str
    nakshatra_pada: int
    gana_si: str
    nadi_si: str
    rajju_si: str


class PorondamResponse(BaseModel):
    bride: PartnerSummary
    groom: PartnerSummary
    total_score: float
    max_score: float
    percentage: float
    matched_count: int
    moderate_count: int
    unmatched_count: int
    overall_verdict: str  # "excellent" | "good" | "moderate" | "not_recommended"
    overall_verdict_si: str
    overall_summary_si: str
    factors: List[PorondamFactor]
    kuja_dosha: KujaDoshaComparison
    shani_mangala: ShaniMangalaComparison
    rahu_ketu_dosha: RahuKetuComparison
