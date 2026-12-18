export type StatusLevel = "favorable" | "balanced" | "challenging";

export interface PredictionSummaryRequest {
  name?: string;
  year: number;
  month: number;
  day: number;
  hour: number;
  minute: number;
  second?: number;
  city_id?: string;
  latitude?: number;
  longitude?: number;
  reference_date?: string;
  use_ai_polish?: boolean;
}

export interface GocharaHighlight {
  planet_key: string;
  planet_si: string;
  transit_rashi_id: number;
  transit_rashi_si: string;
  house_from_moon: number;
  house_from_lagna: number;
  status: StatusLevel;
  status_si: string;
  summary_si: string;
}

export interface DetectedApala {
  code: string;
  title_si: string;
  planet_key: string;
  planet_si: string;
  severity: "high" | "medium" | "low";
  severity_si: string;
  start_date: string;
  end_date: string;
  is_active: boolean;
  simple_explanation_si: string;
}

export interface TimelinePeriod {
  label_si: string;
  start_date: string;
  end_date: string;
  status: StatusLevel;
  status_si: string;
  reason_si: string;
  advice_si: string;
}

export interface LifeAreaGuidance {
  key: "career" | "finance" | "family" | "health";
  title_si: string;
  status: StatusLevel;
  status_si: string;
  what_to_expect_si: string[];
  what_to_avoid_si: string[];
}

export interface BodhiPoojaPlan {
  planet_si: string;
  recommended_days_count: number;
  best_weekday_si: string;
  flowers_and_colors_si: string;
  oil_lamp_si: string;
  steps_si: string[];
}

export interface RemedyGuidance {
  apala_title_si: string;
  planet_key: string;
  bodhi_pooja: BodhiPoojaPlan;
  pirith_si: string[];
  meritorious_deeds_si: string[];
  daily_advice_si: string[];
}

export interface PredictionSummaryResponse {
  name: string | null;
  reference_date: string;
  lagna_si: string;
  moon_rashi_si: string;
  janma_nakshatra_si: string;
  overall_status: StatusLevel;
  overall_status_si: string;
  executive_summary_si: string;
  ai_polished: boolean;
  current_dasha_label_si: string;
  current_maha_period: string;
  current_antar_period: string;
  gochara_highlights: GocharaHighlight[];
  detected_apalas: DetectedApala[];
  timeline: TimelinePeriod[];
  life_areas: LifeAreaGuidance[];
  remedies: RemedyGuidance[];
}
