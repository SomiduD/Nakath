import type {
  HoroscopeRequest,
  HoroscopeResponse,
  SriLankaCity,
  SriLankaHospital,
  TimezoneMeta,
} from "@/types/astrology";
import type { DashaRequest, DashaResponse } from "@/types/dasha";
import type {
  AstroMetaItem,
  PanchangaRequest,
  PanchangaResponse,
  PersonalizedNakathRequest,
  PersonalizedNakathResponse,
} from "@/types/panchanga";
import type { PorondamRequest, PorondamResponse } from "@/types/porondam";
import type {
  PredictionSummaryRequest,
  PredictionSummaryResponse,
} from "@/types/predictions";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://127.0.0.1:8000";

export async function fetchCities(query?: string): Promise<SriLankaCity[]> {
  const url = query
    ? `${API_BASE}/api/cities?q=${encodeURIComponent(query)}`
    : `${API_BASE}/api/cities`;
  const res = await fetch(url);
  if (!res.ok) {
    throw new Error("නගර ලැයිස්තුව ලබාගැනීමේදී දෝෂයක් ඇතිවිය.");
  }
  const data = await res.json();
  return data.cities as SriLankaCity[];
}

export async function fetchHospitals(
  query?: string
): Promise<SriLankaHospital[]> {
  const url = query
    ? `${API_BASE}/api/hospitals?q=${encodeURIComponent(query)}`
    : `${API_BASE}/api/hospitals`;
  const res = await fetch(url);
  if (!res.ok) {
    throw new Error("රෝහල් ලැයිස්තුව ලබාගැනීමේදී දෝෂයක් ඇතිවිය.");
  }
  const data = await res.json();
  return data.hospitals as SriLankaHospital[];
}

export async function fetchHistoricalTimezone(params: {
  year: number;
  month: number;
  day: number;
  hour: number;
  minute: number;
}): Promise<TimezoneMeta> {
  const qs = new URLSearchParams({
    year: String(params.year),
    month: String(params.month),
    day: String(params.day),
    hour: String(params.hour),
    minute: String(params.minute),
  });
  const res = await fetch(`${API_BASE}/api/timezone?${qs.toString()}`);
  if (!res.ok) {
    throw new Error("වේලා කලාපය පරීක්ෂා කිරීමේදී දෝෂයක් ඇතිවිය.");
  }
  return (await res.json()) as TimezoneMeta;
}

export async function calculateHoroscope(
  payload: HoroscopeRequest
): Promise<HoroscopeResponse> {
  const res = await fetch(`${API_BASE}/api/horoscope`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(
      err.detail || "කේන්දරය ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
    );
  }
  return (await res.json()) as HoroscopeResponse;
}

export async function fetchAstroMeta(): Promise<{
  nakshatras: AstroMetaItem[];
  rashis: AstroMetaItem[];
}> {
  const res = await fetch(`${API_BASE}/api/meta/astro`);
  if (!res.ok) {
    throw new Error("නැකැත් සහ රාශි තොරතුරු ලබාගැනීමට නොහැකි විය.");
  }
  return res.json();
}

export async function fetchPanchanga(
  payload: PanchangaRequest
): Promise<PanchangaResponse> {
  const res = await fetch(`${API_BASE}/api/panchanga`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(
      err.detail || "පංචාංගය ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
    );
  }
  return (await res.json()) as PanchangaResponse;
}

export async function fetchPersonalizedNakath(
  payload: PersonalizedNakathRequest
): Promise<PersonalizedNakathResponse> {
  const res = await fetch(`${API_BASE}/api/nakath/personal`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(
      err.detail || "පුද්ගලික නැකැත් ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
    );
  }
  return (await res.json()) as PersonalizedNakathResponse;
}

export async function fetchDasha(payload: DashaRequest): Promise<DashaResponse> {
  const res = await fetch(`${API_BASE}/api/dasha`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(
      err.detail || "විංශෝත්තරී දශා ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
    );
  }
  return (await res.json()) as DashaResponse;
}

export async function fetchPorondam(
  payload: PorondamRequest
): Promise<PorondamResponse> {
  const res = await fetch(`${API_BASE}/api/porondam`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(
      err.detail || "පොරොන්දම් පරීක්ෂාවේදී දෝෂයක් ඇතිවිය."
    );
  }
  return (await res.json()) as PorondamResponse;
}

export interface FullHoroscopeReportResponse {
  horoscope: HoroscopeResponse;
  birth_panchanga: PanchangaResponse;
  dasha: DashaResponse;
}

export async function fetchFullHoroscopeReport(
  payload: HoroscopeRequest
): Promise<FullHoroscopeReportResponse> {
  const res = await fetch(`${API_BASE}/api/report/horoscope`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(
      err.detail || "සම්පූර්ණ කේන්දර වාර්තාව සැකසීමේදී දෝෂයක් ඇතිවිය."
    );
  }
  return (await res.json()) as FullHoroscopeReportResponse;
}

export async function fetchPredictionSummary(
  payload: PredictionSummaryRequest
): Promise<PredictionSummaryResponse> {
  const res = await fetch(`${API_BASE}/api/v1/predictions/summary`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(
      err.detail || "සරල පලාපල සහ අපල විස්තරය ලබාගැනීමේදී දෝෂයක් ඇතිවිය."
    );
  }
  return (await res.json()) as PredictionSummaryResponse;
}

export interface ManualKendaraInput {
  name?: string;
  year: number;
  month: number;
  day: number;
  nakshatra_id: number;
  nakshatra_pada: number;
  balance_years: number;
  balance_months: number;
  balance_days: number;
  lagna_rashi_id?: number;
}

export async function fetchManualDasha(
  payload: ManualKendaraInput
): Promise<DashaResponse> {
  const res = await fetch(`${API_BASE}/api/dasha/manual`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(
      err.detail || "දශා ශේෂය අනුව දශා ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
    );
  }
  return (await res.json()) as DashaResponse;
}

export async function fetchManualPredictionSummary(
  payload: ManualKendaraInput
): Promise<PredictionSummaryResponse> {
  const res = await fetch(`${API_BASE}/api/v1/predictions/summary-manual`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(
      err.detail || "හඳහනේ තොරතුරු අනුව පලාපල ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
    );
  }
  return (await res.json()) as PredictionSummaryResponse;
}
