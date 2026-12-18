export interface TimeWindow {
  start_time: string;
  end_time: string;
  start_iso: string;
  end_iso: string;
}

export interface TithiInfo {
  number: number;
  paksha_en: string;
  paksha_si: string;
  name_en: string;
  name_si: string;
  full_name_si: string;
  is_auspicious: boolean;
  ends_at_time: string;
  ends_at_iso: string;
}

export interface NakshatraPanchangaInfo {
  id: number;
  name_en: string;
  name_si: string;
  pada: number;
  lord_key: string;
  lord_si: string;
  ends_at_time: string;
  ends_at_iso: string;
}

export interface YogaInfo {
  id: number;
  name_en: string;
  name_si: string;
  is_auspicious: boolean;
  ends_at_time: string;
  ends_at_iso: string;
}

export interface KaranaInfo {
  slot: number;
  name_en: string;
  name_si: string;
  is_auspicious: boolean;
  ends_at_time: string;
  ends_at_iso: string;
}

export interface VaraPanchangaInfo {
  weekday_sun0: number;
  name_en: string;
  name_si: string;
  lord_key: string;
  lord_si: string;
}

export interface MaruInfo {
  direction_en: string;
  direction_si: string;
  safe_direction_si: string;
  advice_si: string;
}

export interface HoraSlot {
  index: number;
  period: "day" | "night";
  period_si: string;
  lord_key: string;
  lord_si: string;
  start_time: string;
  end_time: string;
  quality: "auspicious" | "moderate" | "inauspicious";
  quality_si: string;
  purpose_si: string;
  overlaps_rahu_kalaya: boolean;
}

export interface PanchangaRequest {
  year: number;
  month: number;
  day: number;
  hour?: number;
  minute?: number;
  city_id?: string;
}

export interface PanchangaResponse {
  date_str: string;
  reference_time: string;
  timezone_offset_str: string;
  location_name_en: string;
  location_name_si: string;
  sunrise_time: string;
  sunset_time: string;
  next_sunrise_time: string;
  moon_rashi_id: number;
  moon_rashi_si: string;
  sun_rashi_id: number;
  sun_rashi_si: string;
  vara: VaraPanchangaInfo;
  tithi: TithiInfo;
  nakshatra: NakshatraPanchangaInfo;
  yoga: YogaInfo;
  karana: KaranaInfo;
  rahu_kalaya_day: TimeWindow;
  rahu_kalaya_night: TimeWindow;
  maru: MaruInfo;
  horas: HoraSlot[];
  subha_horas: HoraSlot[];
}

export interface PersonalizedNakathRequest {
  target_year: number;
  target_month: number;
  target_day: number;
  city_id?: string;
  birth_nakshatra_id?: number;
  birth_moon_rashi_id?: number;
  birth_year?: number;
  birth_month?: number;
  birth_day?: number;
  birth_hour?: number;
  birth_minute?: number;
  birth_city_id?: string;
}

export interface TarabalaResult {
  tara_id: number;
  name_en: string;
  name_si: string;
  status: "auspicious" | "moderate" | "inauspicious";
  status_si: string;
  description_si: string;
}

export interface ChandrabalaResult {
  house_from_janma: number;
  is_chandrashtama: boolean;
  status: "auspicious" | "moderate" | "inauspicious";
  status_si: string;
  description_si: string;
}

export interface RecommendedWindow {
  start_time: string;
  end_time: string;
  hora_lord_si: string;
  quality_si: string;
  purpose_si: string;
  avoid_direction_si: string;
}

export interface PersonalizedNakathResponse {
  target_date_str: string;
  birth_nakshatra_id: number;
  birth_nakshatra_si: string;
  birth_moon_rashi_id: number;
  birth_moon_rashi_si: string;
  transit_nakshatra_id: number;
  transit_nakshatra_si: string;
  transit_moon_rashi_id: number;
  transit_moon_rashi_si: string;
  tarabala: TarabalaResult;
  chandrabala: ChandrabalaResult;
  overall_rating: "excellent" | "good" | "moderate" | "avoid";
  overall_rating_si: string;
  summary_si: string;
  panchanga: PanchangaResponse;
  recommended_windows: RecommendedWindow[];
}

export interface AstroMetaItem {
  id: number;
  en: string;
  si: string;
}
