export interface PersonBirthInput {
  name?: string;
  year: number;
  month: number;
  day: number;
  hour: number;
  minute: number;
  city_id?: string;
}

export interface PorondamRequest {
  bride: PersonBirthInput;
  groom: PersonBirthInput;
}

export interface PorondamFactor {
  id: number;
  name_en: string;
  name_si: string;
  bride_value_si: string;
  groom_value_si: string;
  status: "auspicious" | "moderate" | "inauspicious";
  status_si: string;
  score: number;
  max_score: number;
  is_critical: boolean;
  explanation_si: string;
}

export interface IndividualDoshaStatus {
  has_dosha: boolean;
  is_cancelled: boolean;
  effective_dosha: boolean;
  mars_house_from_lagna: number;
  mars_house_from_moon: number;
  mars_house_from_venus: number;
  mars_rashi_si: string;
  cancellations_si: string[];
  summary_si: string;
}

export interface KujaDoshaComparison {
  bride: IndividualDoshaStatus;
  groom: IndividualDoshaStatus;
  is_compatible: boolean;
  verdict_si: string;
}

export interface ShaniMangalaIndividual {
  has_shani_mangala: boolean;
  saturn_house: number;
  mars_house: number;
  relationship_si: string;
  summary_si: string;
}

export interface ShaniMangalaComparison {
  bride: ShaniMangalaIndividual;
  groom: ShaniMangalaIndividual;
  is_compatible: boolean;
  verdict_si: string;
}

export interface RahuKetuIndividual {
  has_rahu_ketu_dosha: boolean;
  rahu_house: number;
  ketu_house: number;
  summary_si: string;
}

export interface RahuKetuComparison {
  bride: RahuKetuIndividual;
  groom: RahuKetuIndividual;
  is_compatible: boolean;
  verdict_si: string;
}

export interface PartnerSummary {
  name: string;
  lagna_si: string;
  moon_rashi_si: string;
  nakshatra_si: string;
  nakshatra_pada: number;
  gana_si: string;
  nadi_si: string;
  rajju_si: string;
}

export interface PorondamResponse {
  bride: PartnerSummary;
  groom: PartnerSummary;
  total_score: number;
  max_score: number;
  percentage: number;
  matched_count: number;
  moderate_count: number;
  unmatched_count: number;
  overall_verdict: "excellent" | "good" | "moderate" | "not_recommended";
  overall_verdict_si: string;
  overall_summary_si: string;
  factors: PorondamFactor[];
  kuja_dosha: KujaDoshaComparison;
  shani_mangala: ShaniMangalaComparison;
  rahu_ketu_dosha: RahuKetuComparison;
}
