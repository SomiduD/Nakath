export interface DashaRequest {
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
}

export interface DashaBalance {
  lord_key: string;
  lord_en: string;
  lord_si: string;
  years: number;
  months: number;
  days: number;
  total_years: number;
  formatted_si: string;
}

export interface PratyantardashaItem {
  lord_key: string;
  lord_en: string;
  lord_si: string;
  start_date: string;
  end_date: string;
  duration_days: number;
  is_current: boolean;
}

export interface AntardashaItem {
  lord_key: string;
  lord_en: string;
  lord_si: string;
  start_date: string;
  end_date: string;
  duration_days: number;
  is_current: boolean;
  pratyantardashas: PratyantardashaItem[];
}

export interface MahaDashaItem {
  lord_key: string;
  lord_en: string;
  lord_si: string;
  years: number;
  start_date: string;
  end_date: string;
  is_birth_dasha: boolean;
  is_current: boolean;
  antardashas: AntardashaItem[];
}

export interface CurrentDashaSummary {
  reference_date: string;
  maha_lord_si: string;
  maha_period: string;
  antar_lord_si: string;
  antar_period: string;
  pratyantar_lord_si: string;
  pratyantar_period: string;
}

export interface DashaResponse {
  name: string | null;
  birth_date_str: string;
  janma_nakshatra_id: number;
  janma_nakshatra_si: string;
  janma_nakshatra_pada: number;
  moon_longitude: number;
  balance_at_birth: DashaBalance;
  current_dasha: CurrentDashaSummary | null;
  maha_dashas: MahaDashaItem[];
}
