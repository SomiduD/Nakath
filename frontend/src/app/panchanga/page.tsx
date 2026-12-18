"use client";

import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  Calendar,
  CheckCircle2,
  Clock,
  Compass,
  MapPin,
  Moon,
  Sparkles,
  Sun,
  Sunrise,
  Sunset,
} from "lucide-react";
import MaruCompass from "@/components/MaruCompass";
import Navbar from "@/components/Navbar";
import {
  fetchAstroMeta,
  fetchCities,
  fetchPanchanga,
  fetchPersonalizedNakath,
} from "@/lib/api";
import type { SriLankaCity } from "@/types/astrology";
import type {
  AstroMetaItem,
  PanchangaResponse,
  PersonalizedNakathResponse,
} from "@/types/panchanga";

function getTodayIso(): string {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  const d = String(now.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

export default function PanchangaPage() {
  const [dateStr, setDateStr] = useState(getTodayIso());
  const [cityId, setCityId] = useState("colombo");
  const [cities, setCities] = useState<SriLankaCity[]>([]);
  const [nakshatras, setNakshatras] = useState<AstroMetaItem[]>([]);
  const [rashis, setRashis] = useState<AstroMetaItem[]>([]);

  const [panchanga, setPanchanga] = useState<PanchangaResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [horaTab, setHoraTab] = useState<"day" | "night">("day");

  // Personalized Nakath inputs
  const [birthNakId, setBirthNakId] = useState<number>(1);
  const [birthRashiId, setBirthRashiId] = useState<number>(1);
  const [personalResult, setPersonalResult] =
    useState<PersonalizedNakathResponse | null>(null);
  const [personalLoading, setPersonalLoading] = useState(false);

  useEffect(() => {
    fetchCities().then(setCities).catch(() => {});
    fetchAstroMeta()
      .then((meta) => {
        setNakshatras(meta.nakshatras);
        setRashis(meta.rashis);
      })
      .catch(() => {});
  }, []);

  const loadPanchanga = async (targetDate: string, targetCity: string) => {
    const [year, month, day] = targetDate.split("-").map(Number);
    if (!year || !month || !day) return;
    setLoading(true);
    setError(null);
    try {
      const res = await fetchPanchanga({ year, month, day, city_id: targetCity });
      setPanchanga(res);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "පංචාංගය ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPanchanga(dateStr, cityId);
  }, [dateStr, cityId]);

  const handlePersonalNakath = async (e: React.FormEvent) => {
    e.preventDefault();
    const [target_year, target_month, target_day] = dateStr
      .split("-")
      .map(Number);
    setPersonalLoading(true);
    try {
      const res = await fetchPersonalizedNakath({
        target_year,
        target_month,
        target_day,
        city_id: cityId,
        birth_nakshatra_id: birthNakId,
        birth_moon_rashi_id: birthRashiId,
      });
      setPersonalResult(res);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "පුද්ගලික නැකැත් ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
      );
    } finally {
      setPersonalLoading(false);
    }
  };

  const visibleHoras =
    panchanga?.horas.filter((h) => h.period === horaTab) || [];

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />

      <main className="max-w-6xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8 space-y-6 flex-1">
        {/* Date & City Selector */}
        <section className="bg-white/95 border border-amber-200/90 rounded-2xl shadow-sm p-5 flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div>
            <h2 className="text-xl font-bold text-amber-950 flex items-center gap-2">
              <Sun className="w-5 h-5 text-amber-600" />
              දෛනික පංචාංගය සහ සුභ නැකැත් (Daily Panchanga & Nakath)
            </h2>
            <p className="text-xs text-amber-800/75 mt-0.5">
              සූර්යෝදය පදනම් කරගත් නිවැරදි තිථි, නැකැත්, යෝග, කරණ, රාහු කාලය, මරු සිටින දිශාව හා සුභ හෝරා
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <div>
              <label className="block text-xs font-semibold text-amber-950 mb-1 flex items-center gap-1">
                <Calendar className="w-3.5 h-3.5 text-amber-700" />
                දිනය
              </label>
              <input
                type="date"
                value={dateStr}
                onChange={(e) => setDateStr(e.target.value)}
                className="rounded-xl border border-amber-200 bg-amber-50/40 px-3 py-2 text-sm text-stone-900 focus:outline-none focus:ring-2 focus:ring-amber-500/40"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-amber-950 mb-1 flex items-center gap-1">
                <MapPin className="w-3.5 h-3.5 text-amber-700" />
                නගරය
              </label>
              <select
                value={cityId}
                onChange={(e) => setCityId(e.target.value)}
                className="rounded-xl border border-amber-200 bg-amber-50/40 px-3 py-2 text-sm text-stone-900 focus:outline-none focus:ring-2 focus:ring-amber-500/40"
              >
                {cities.length > 0 ? (
                  cities.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name_si} ({c.name_en})
                    </option>
                  ))
                ) : (
                  <option value="colombo">කොළඹ (Colombo)</option>
                )}
              </select>
            </div>
          </div>
        </section>

        {error && (
          <div className="rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-900">
            <strong>දෝෂයකි:</strong> {error}
          </div>
        )}

        {loading && !panchanga && (
          <div className="text-center py-12 text-amber-900 text-sm">
            පංචාංගය ගණනය වෙමින් පවතී...
          </div>
        )}

        {panchanga && (
          <>
            {/* Sunrise, Sunset, Sun/Moon Rashi Strip */}
            <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4 flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-amber-100 text-amber-700 flex items-center justify-center">
                  <Sunrise className="w-5 h-5" />
                </div>
                <div>
                  <div className="text-xs text-amber-800">සූර්යෝදය (Sunrise)</div>
                  <div className="text-lg font-bold text-amber-950 font-mono">
                    {panchanga.sunrise_time}
                  </div>
                </div>
              </div>

              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4 flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-orange-100 text-orange-700 flex items-center justify-center">
                  <Sunset className="w-5 h-5" />
                </div>
                <div>
                  <div className="text-xs text-amber-800">සූර්යාස්තය (Sunset)</div>
                  <div className="text-lg font-bold text-amber-950 font-mono">
                    {panchanga.sunset_time}
                  </div>
                </div>
              </div>

              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4 flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-red-50 text-red-800 flex items-center justify-center">
                  <Sun className="w-5 h-5" />
                </div>
                <div>
                  <div className="text-xs text-amber-800">රවි රාශිය</div>
                  <div className="text-lg font-bold text-amber-950">
                    {panchanga.sun_rashi_si}
                  </div>
                </div>
              </div>

              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4 flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-800 flex items-center justify-center">
                  <Moon className="w-5 h-5" />
                </div>
                <div>
                  <div className="text-xs text-amber-800">සඳු රාශිය (Chandra)</div>
                  <div className="text-lg font-bold text-amber-950">
                    {panchanga.moon_rashi_si}
                  </div>
                </div>
              </div>
            </section>

            {/* 5 Limbs of Panchanga */}
            <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
              {/* Vara */}
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4">
                <div className="text-xs font-semibold text-amber-800 mb-1">
                  1. දිනය (Vara)
                </div>
                <div className="text-lg font-bold text-red-950">
                  {panchanga.vara.name_si}
                </div>
                <div className="text-xs text-stone-600 mt-1">
                  දින අධිපති: <strong>{panchanga.vara.lord_si}</strong>
                </div>
              </div>

              {/* Tithi */}
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4">
                <div className="text-xs font-semibold text-amber-800 mb-1">
                  2. තිථිය (Tithi)
                </div>
                <div className="text-lg font-bold text-amber-950">
                  {panchanga.tithi.full_name_si}
                </div>
                <div className="text-xs text-stone-600 mt-1">
                  අවසන් වීම: <span className="font-mono">{panchanga.tithi.ends_at_time}</span>
                </div>
              </div>

              {/* Nakshatra */}
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4">
                <div className="text-xs font-semibold text-amber-800 mb-1">
                  3. නැකත (Nakshatra)
                </div>
                <div className="text-lg font-bold text-amber-950">
                  {panchanga.nakshatra.name_si}{" "}
                  <span className="text-xs font-normal text-amber-700">
                    (පාද {panchanga.nakshatra.pada})
                  </span>
                </div>
                <div className="text-xs text-stone-600 mt-1">
                  අධිපති: {panchanga.nakshatra.lord_si} • අවසන්:{" "}
                  <span className="font-mono">{panchanga.nakshatra.ends_at_time}</span>
                </div>
              </div>

              {/* Yoga */}
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4">
                <div className="text-xs font-semibold text-amber-800 mb-1">
                  4. යෝගය (Yoga)
                </div>
                <div className="text-lg font-bold text-amber-950">
                  {panchanga.yoga.name_si}
                </div>
                <div className="text-xs text-stone-600 mt-1 flex items-center justify-between">
                  <span>අවසන්: {panchanga.yoga.ends_at_time}</span>
                  <span
                    className={`px-1.5 py-0.5 rounded text-[11px] font-medium ${
                      panchanga.yoga.is_auspicious
                        ? "bg-emerald-50 text-emerald-800"
                        : "bg-red-50 text-red-800"
                    }`}
                  >
                    {panchanga.yoga.is_auspicious ? "සුභ" : "අසුභ"}
                  </span>
                </div>
              </div>

              {/* Karana */}
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4">
                <div className="text-xs font-semibold text-amber-800 mb-1">
                  5. කරණය (Karana)
                </div>
                <div className="text-lg font-bold text-amber-950">
                  {panchanga.karana.name_si}
                </div>
                <div className="text-xs text-stone-600 mt-1 flex items-center justify-between">
                  <span>අවසන්: {panchanga.karana.ends_at_time}</span>
                  <span
                    className={`px-1.5 py-0.5 rounded text-[11px] font-medium ${
                      panchanga.karana.is_auspicious
                        ? "bg-emerald-50 text-emerald-800"
                        : "bg-red-50 text-red-800"
                    }`}
                  >
                    {panchanga.karana.is_auspicious ? "සුභ" : "අසුභ"}
                  </span>
                </div>
              </div>
            </section>

            {/* Rahu Kalaya & Maru Sitina Dishawa */}
            <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Rahu Kalaya Card */}
              <div className="bg-white/95 border border-red-200/80 rounded-2xl shadow-sm p-5 space-y-4">
                <div className="flex items-center gap-2 border-b border-red-100 pb-3">
                  <AlertTriangle className="w-5 h-5 text-red-700" />
                  <div>
                    <h3 className="text-lg font-bold text-red-950">
                      රාහු කාලය (Rahu Kalaya)
                    </h3>
                    <p className="text-xs text-red-800/80">
                      {panchanga.location_name_si} දේශීය සූර්යෝදය/සූර්යාස්තය අනුව ගණනය කරන ලදී
                    </p>
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="rounded-xl bg-red-50/70 border border-red-200/70 p-4">
                    <div className="text-xs font-semibold text-red-800">
                      දිවා රාහු කාලය (Daytime)
                    </div>
                    <div className="text-2xl font-bold text-red-950 font-mono mt-1">
                      {panchanga.rahu_kalaya_day.start_time} –{" "}
                      {panchanga.rahu_kalaya_day.end_time}
                    </div>
                  </div>
                  <div className="rounded-xl bg-amber-50/70 border border-amber-200/80 p-4">
                    <div className="text-xs font-semibold text-amber-900">
                      රාත්‍රී රාහු කාලය (Nighttime)
                    </div>
                    <div className="text-2xl font-bold text-amber-950 font-mono mt-1">
                      {panchanga.rahu_kalaya_night.start_time} –{" "}
                      {panchanga.rahu_kalaya_night.end_time}
                    </div>
                  </div>
                </div>

                <p className="text-xs text-stone-600 leading-relaxed">
                  රාහු කාලය තුළ නව ව්‍යාපාර, සුභ ගමන්, විවාහ හෝ වැදගත් කටයුතු ආරම්භ කිරීමෙන් වැළකී සිටීම ශ්‍රී ලංකා සම්ප්‍රදායයි.
                </p>
              </div>

              {/* Maru Sitina Dishawa Compass Card */}
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl shadow-sm p-5 flex flex-col sm:flex-row items-center gap-5">
                <MaruCompass
                  maruDirectionEn={panchanga.maru.direction_en}
                  maruDirectionSi={panchanga.maru.direction_si}
                  safeDirectionSi={panchanga.maru.safe_direction_si}
                />
                <div className="space-y-2 flex-1">
                  <h3 className="text-lg font-bold text-amber-950 flex items-center gap-2">
                    <Compass className="w-5 h-5 text-red-800" />
                    මරු සිටින දිශාව
                  </h3>
                  <p className="text-sm text-stone-700 leading-relaxed">
                    {panchanga.maru.advice_si}
                  </p>
                  <div className="inline-block text-xs px-3 py-1.5 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-900 font-medium">
                    ආරක්ෂිත දිශාවන්: {panchanga.maru.safe_direction_si}
                  </div>
                </div>
              </div>
            </section>

            {/* Personalized Nakath Section */}
            <section className="bg-gradient-to-br from-amber-50/90 to-white border border-amber-300/80 rounded-2xl shadow-sm p-5 sm:p-6 space-y-5">
              <div className="border-b border-amber-200/80 pb-3">
                <h3 className="text-lg font-bold text-amber-950 flex items-center gap-2">
                  <Sparkles className="w-5 h-5 text-amber-600" />
                  ඔබගේ කේන්දරයට ගැළපෙන පුද්ගලික සුභ නැකැත් (Personalized Nakath)
                </h3>
                <p className="text-xs text-amber-800/80 mt-0.5">
                  ඔබගේ ජන්ම නැකත සහ ජන්ම රාශිය තෝරා මෙදින තාරාබලය, චන්ද්‍රබලය සහ සුභ වේලාවන් පරීක්ෂා කරන්න
                </p>
              </div>

              <form
                onSubmit={handlePersonalNakath}
                className="flex flex-wrap items-end gap-4"
              >
                <div className="min-w-[200px] flex-1">
                  <label className="block text-xs font-semibold text-amber-950 mb-1.5">
                    ඔබගේ ජන්ම නැකත (Janma Nakshatra)
                  </label>
                  <select
                    value={birthNakId}
                    onChange={(e) => setBirthNakId(Number(e.target.value))}
                    className="w-full rounded-xl border border-amber-200 bg-white px-3.5 py-2.5 text-sm text-stone-900"
                  >
                    {nakshatras.map((n) => (
                      <option key={n.id} value={n.id}>
                        {n.id}. {n.si} ({n.en})
                      </option>
                    ))}
                  </select>
                </div>

                <div className="min-w-[200px] flex-1">
                  <label className="block text-xs font-semibold text-amber-950 mb-1.5">
                    ඔබගේ ජන්ම රාශිය / සඳු රාශිය (Janma Rashi)
                  </label>
                  <select
                    value={birthRashiId}
                    onChange={(e) => setBirthRashiId(Number(e.target.value))}
                    className="w-full rounded-xl border border-amber-200 bg-white px-3.5 py-2.5 text-sm text-stone-900"
                  >
                    {rashis.map((r) => (
                      <option key={r.id} value={r.id}>
                        {r.id}. {r.si} ({r.en})
                      </option>
                    ))}
                  </select>
                </div>

                <button
                  type="submit"
                  disabled={personalLoading}
                  className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-red-900 to-amber-800 hover:from-red-800 hover:to-amber-700 text-white text-sm font-semibold shadow-sm cursor-pointer disabled:opacity-60"
                >
                  {personalLoading ? "පරීක්ෂා වේ..." : "සුභ නැකැත් බලන්න"}
                </button>
              </form>

              {personalResult && (
                <div className="space-y-4 pt-2">
                  <div
                    className={`rounded-xl p-4 border ${
                      personalResult.overall_rating === "excellent" ||
                      personalResult.overall_rating === "good"
                        ? "bg-emerald-50/80 border-emerald-200 text-emerald-950"
                        : personalResult.overall_rating === "avoid"
                        ? "bg-red-50/80 border-red-200 text-red-950"
                        : "bg-amber-50 border-amber-200 text-amber-950"
                    }`}
                  >
                    <div className="flex items-center gap-2 font-bold text-base">
                      {personalResult.overall_rating === "avoid" ? (
                        <AlertTriangle className="w-5 h-5 text-red-700" />
                      ) : (
                        <CheckCircle2 className="w-5 h-5 text-emerald-700" />
                      )}
                      {personalResult.overall_rating_si}
                    </div>
                    <p className="text-sm mt-1">{personalResult.summary_si}</p>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="bg-white rounded-xl border border-amber-200 p-4">
                      <div className="text-xs font-semibold text-amber-800">
                        තාරාබලය (Tarabala)
                      </div>
                      <div className="text-base font-bold text-amber-950 mt-0.5">
                        {personalResult.tarabala.name_si} තාරාව —{" "}
                        <span
                          className={
                            personalResult.tarabala.status === "auspicious"
                              ? "text-emerald-700"
                              : personalResult.tarabala.status === "inauspicious"
                              ? "text-red-700"
                              : "text-amber-700"
                          }
                        >
                          {personalResult.tarabala.status_si}
                        </span>
                      </div>
                      <p className="text-xs text-stone-600 mt-1">
                        {personalResult.tarabala.description_si}
                      </p>
                    </div>

                    <div className="bg-white rounded-xl border border-amber-200 p-4">
                      <div className="text-xs font-semibold text-amber-800">
                        චන්ද්‍රබලය (Chandrabala)
                      </div>
                      <div className="text-base font-bold text-amber-950 mt-0.5">
                        {personalResult.chandrabala.house_from_janma} වන රාශිය —{" "}
                        <span
                          className={
                            personalResult.chandrabala.status === "auspicious"
                              ? "text-emerald-700"
                              : personalResult.chandrabala.status === "inauspicious"
                              ? "text-red-700"
                              : "text-amber-700"
                          }
                        >
                          {personalResult.chandrabala.status_si}
                        </span>
                      </div>
                      <p className="text-xs text-stone-600 mt-1">
                        {personalResult.chandrabala.description_si}
                      </p>
                    </div>
                  </div>

                  {personalResult.recommended_windows.length > 0 && (
                    <div>
                      <h4 className="text-sm font-bold text-amber-950 mb-2">
                        මෙදින ඔබට නිර්දේශිත සුභ නැකැත් වේලාවන් (රාහු කාලය රහිත දිවා සුභ හෝරා):
                      </h4>
                      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                        {personalResult.recommended_windows.map((w, idx) => (
                          <div
                            key={idx}
                            className="bg-white border border-emerald-200 rounded-xl p-3.5 shadow-2xs"
                          >
                            <div className="flex items-center justify-between">
                              <span className="font-mono font-bold text-emerald-900">
                                {w.start_time} – {w.end_time}
                              </span>
                              <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-900 font-medium">
                                {w.hora_lord_si} හෝරාව
                              </span>
                            </div>
                            <p className="text-xs text-stone-600 mt-1.5">
                              {w.purpose_si}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </section>

            {/* 24-Hour Subha Hora Table */}
            <section className="bg-white/95 border border-amber-200/90 rounded-2xl shadow-sm overflow-hidden">
              <div className="px-5 py-4 border-b border-amber-100 flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h3 className="text-lg font-bold text-amber-950 flex items-center gap-2">
                    <Clock className="w-5 h-5 text-amber-700" />
                    දෛනික හෝරා සටහන සහ සුභ හෝරා (Subha Hora)
                  </h3>
                  <p className="text-xs text-amber-800/75">
                    දිවා හෝරා 12 සහ රාත්‍රී හෝරා 12 — ගුරු, ශුක්‍ර, බුධ හා සඳු සුභ හෝරා ලෙස සැලකේ
                  </p>
                </div>

                <div className="inline-flex rounded-xl border border-amber-200 overflow-hidden text-xs">
                  <button
                    type="button"
                    onClick={() => setHoraTab("day")}
                    className={`px-4 py-2 font-semibold cursor-pointer ${
                      horaTab === "day"
                        ? "bg-amber-900 text-white"
                        : "bg-white text-amber-900 hover:bg-amber-50"
                    }`}
                  >
                    දිවා හෝරා (12)
                  </button>
                  <button
                    type="button"
                    onClick={() => setHoraTab("night")}
                    className={`px-4 py-2 font-semibold cursor-pointer ${
                      horaTab === "night"
                        ? "bg-amber-900 text-white"
                        : "bg-white text-amber-900 hover:bg-amber-50"
                    }`}
                  >
                    රාත්‍රී හෝරා (12)
                  </button>
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-sm text-left border-collapse">
                  <thead>
                    <tr className="bg-amber-50/90 text-amber-950 border-b border-amber-200/80 text-xs">
                      <th className="py-3 px-4 font-semibold">#</th>
                      <th className="py-3 px-4 font-semibold">වේලාව</th>
                      <th className="py-3 px-4 font-semibold">හෝරා අධිපති</th>
                      <th className="py-3 px-4 font-semibold">තත්ත්වය</th>
                      <th className="py-3 px-4 font-semibold">සුදුසු කටයුතු</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-amber-100">
                    {visibleHoras.map((h) => (
                      <tr
                        key={h.index}
                        className={
                          h.overlaps_rahu_kalaya
                            ? "bg-red-50/50"
                            : h.quality === "auspicious"
                            ? "bg-emerald-50/30"
                            : ""
                        }
                      >
                        <td className="py-2.5 px-4 text-xs text-stone-500 font-mono">
                          {h.index}
                        </td>
                        <td className="py-2.5 px-4 font-mono font-semibold text-stone-900">
                          {h.start_time} – {h.end_time}
                        </td>
                        <td className="py-2.5 px-4 font-bold text-amber-950">
                          {h.lord_si}
                        </td>
                        <td className="py-2.5 px-4">
                          <div className="flex flex-wrap gap-1.5">
                            <span
                              className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                                h.quality === "auspicious"
                                  ? "bg-emerald-100 text-emerald-900"
                                  : h.quality === "moderate"
                                  ? "bg-amber-100 text-amber-900"
                                  : "bg-stone-200 text-stone-700"
                              }`}
                            >
                              {h.quality_si}
                            </span>
                            {h.overlaps_rahu_kalaya && (
                              <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-900">
                                රාහු කාලය
                              </span>
                            )}
                          </div>
                        </td>
                        <td className="py-2.5 px-4 text-xs text-stone-700">
                          {h.purpose_si}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}
      </main>

      <footer className="border-t border-amber-200/70 bg-amber-50/50 py-4 text-center text-xs text-amber-900/75">
        ලංකා නැකැත් සහ කේන්දර • Swiss Ephemeris (Lahiri Sidereal) • Phase 2 Panchanga & Nakath
      </footer>
    </div>
  );
}
