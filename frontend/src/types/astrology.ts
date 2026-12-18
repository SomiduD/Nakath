export interface SriLankaCity {
  id: string;
  name_en: string;
  name_si: string;
  district_en: string;
  district_si: string;
  province_en: string;
  latitude: number;
  longitude: number;
  elevation_m: number;
}

export interface SriLankaHospital {
  id: string;
  name_en: string;
  name_si: string;
  city_en: string;
  city_si: string;
  district_si: string;
  category: "maternity" | "teaching" | "general" | "private";
  latitude: number;
  longitude: number;
  elevation_m: number;
}

export interface DMS {
  degrees: number;
  minutes: number;
  seconds: number;
  formatted: string;
}

export interface PlanetPosition {
  key: string;
  name_en: string;
  name_si: string;
  abbr_si: string;
  longitude: number;
  degree_in_rashi: number;
  dms_in_rashi: DMS;
  rashi_id: number;
  rashi_en: string;
  rashi_si: string;
  house: number;
  navamsa_rashi_id: number;
  navamsa_rashi_en: string;
  navamsa_rashi_si: string;
  navamsa_house: number;
  nakshatra_id: number;
  nakshatra_en: string;
  nakshatra_si: string;
  nakshatra_lord: string;
  nakshatra_pada: number;
  speed: number;
  is_retrograde: boolean;
  dignity: string;
  dignity_si: string;
}

export interface LagnaInfo {
  longitude: number;
  degree_in_rashi: number;
  dms_in_rashi: DMS;
  rashi_id: number;
  rashi_en: string;
  rashi_si: string;
  lord: string;
  navamsa_rashi_id: number;
  navamsa_rashi_en: string;
  navamsa_rashi_si: string;
  nakshatra_id: number;
  nakshatra_en: string;
  nakshatra_si: string;
  nakshatra_pada: number;
}

export interface ChartPlanetBadge {
  key: string;
  abbr_si: string;
  name_si: string;
  is_retrograde: boolean;
}

export interface HouseChartCell {
  house: number;
  rashi_id: number;
  rashi_en: string;
  rashi_si: string;
  rashi_short_si: string;
  planets: ChartPlanetBadge[];
}

export interface TimezoneMeta {
  offset_minutes: number;
  offset_str: string;
  period_en: string;
  period_si: string;
  local_iso: string;
  utc_iso: string;
}

export interface LocationMeta {
  city_id: string | null;
  name_en: string;
  name_si: string;
  district_si: string | null;
  latitude: number;
  longitude: number;
}

export interface HoroscopeRequest {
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
  location_name?: string;
  node_type?: "true" | "mean";
}

export interface HoroscopeResponse {
  name: string | null;
  julian_day_ut: number;
  ayanamsa_name: string;
  ayanamsa_degrees: number;
  ayanamsa_dms: DMS;
  node_type: string;
  timezone: TimezoneMeta;
  location: LocationMeta;
  lagna: LagnaInfo;
  moon_rashi_si: string;
  janma_nakshatra_si: string;
  janma_nakshatra_pada: number;
  planets: PlanetPosition[];
  lagna_chart: HouseChartCell[];
  navamsa_chart: HouseChartCell[];
}
