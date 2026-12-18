"use client";

import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  Download,
  Heart,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import Navbar from "@/components/Navbar";
import { fetchCities, fetchPorondam } from "@/lib/api";
import type { SriLankaCity } from "@/types/astrology";
import type { PorondamResponse } from "@/types/porondam";

interface PersonFormState {
  name: string;
  dateStr: string;
  timeStr: string;
  cityId: string;
}

export default function PorondamPage() {
  const [cities, setCities] = useState<SriLankaCity[]>([]);
  const [bride, setBride] = useState<PersonFormState>({
    name: "සඳුනි පෙරේරා",
    dateStr: "1998-03-12",
    timeStr: "09:15",
    cityId: "colombo",
  });
  const [groom, setGroom] = useState<PersonFormState>({
    name: "කසුන් සිල්වා",
    dateStr: "1996-07-15",
    timeStr: "08:30",
    cityId: "kandy",
  });

  const [result, setResult] = useState<PorondamResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchCities().then(setCities).catch(() => {});
  }, []);

  const runPorondam = async (b: PersonFormState, g: PersonFormState) => {
    const [by, bm, bd] = b.dateStr.split("-").map(Number);
    const [bh, bmin] = b.timeStr.split(":").map(Number);
    const [gy, gm, gd] = g.dateStr.split("-").map(Number);
    const [gh, gmin] = g.timeStr.split(":").map(Number);

    setLoading(true);
    setError(null);
    try {
      const data = await fetchPorondam({
        bride: {
          name: b.name.trim() || "මනාලිය",
          year: by,
          month: bm,
          day: bd,
          hour: bh,
          minute: bmin,
          city_id: b.cityId,
        },
        groom: {
          name: g.name.trim() || "මනාලයා",
          year: gy,
          month: gm,
          day: gd,
          hour: gh,
          minute: gmin,
          city_id: g.cityId,
        },
      });
      setResult(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "පොරොන්දම් පරීක්ෂාවේදී දෝෂයක් ඇතිවිය."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runPorondam(bride, groom);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    runPorondam(bride, groom);
  };

  const renderPersonCard = (
    title: string,
    accentClass: string,
    state: PersonFormState,
    setState: React.Dispatch<React.SetStateAction<PersonFormState>>
  ) => (
    <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-5 space-y-3.5 shadow-xs">
      <h3 className={`text-base font-bold ${accentClass}`}>{title}</h3>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1">
            නම
          </label>
          <input
            type="text"
            value={state.name}
            onChange={(e) => setState({ ...state, name: e.target.value })}
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3 py-2 text-sm text-stone-900"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1">
            උපන් නගරය
          </label>
          <select
            value={state.cityId}
            onChange={(e) => setState({ ...state, cityId: e.target.value })}
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3 py-2 text-sm text-stone-900"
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

        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1">
            උපන් දිනය
          </label>
          <input
            type="date"
            required
            value={state.dateStr}
            onChange={(e) => setState({ ...state, dateStr: e.target.value })}
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3 py-2 text-sm text-stone-900"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1">
            උපන් වේලාව
          </label>
          <input
            type="time"
            required
            value={state.timeStr}
            onChange={(e) => setState({ ...state, timeStr: e.target.value })}
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3 py-2 text-sm text-stone-900"
          />
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />

      <main className="max-w-6xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8 space-y-6 flex-1">
        <form onSubmit={handleSubmit} className="no-print space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-xl font-bold text-amber-950 flex items-center gap-2">
                <Heart className="w-5 h-5 text-red-700" />
                ශ්‍රී ලංකා විසි පොරොන්දම් සහ කුජ / ශනි මංගල දෝෂ පරීක්ෂාව
              </h2>
              <p className="text-xs text-amber-800/75 mt-0.5">
                ස්ත්‍රී සහ පුරුෂ කේන්දර දෙකෙහි නිවැරදි නිරයන ග්‍රහ පිහිටීම් අනුව සම්පූර්ණ විසි පොරොන්දම් ගැළපීම
              </p>
            </div>
            <div className="flex items-center gap-2">
              {result && (
                <button
                  type="button"
                  onClick={() => window.print()}
                  className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-white border border-amber-300 hover:bg-amber-50 text-amber-950 text-sm font-semibold shadow-2xs cursor-pointer"
                >
                  <Download className="w-4 h-4" />
                  PDF වාර්තාව
                </button>
              )}
              <button
                type="submit"
                disabled={loading}
                className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-gradient-to-r from-red-900 to-amber-800 hover:from-red-800 hover:to-amber-700 text-white text-sm font-semibold shadow-sm cursor-pointer disabled:opacity-60"
              >
                <Sparkles className="w-4 h-4" />
                {loading ? "පරීක්ෂා වෙමින් පවතී..." : "පොරොන්දම් බලන්න"}
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {renderPersonCard(
              "මනාලියගේ උපන් තොරතුරු (ස්ත්‍රී කේන්දරය)",
              "text-red-900",
              bride,
              setBride
            )}
            {renderPersonCard(
              "මනාලයාගේ උපන් තොරතුරු (පුරුෂ කේන්දරය)",
              "text-amber-950",
              groom,
              setGroom
            )}
          </div>
        </form>

        {error && (
          <div className="rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-900">
            <strong>දෝෂයකි:</strong> {error}
          </div>
        )}

        {result && (
          <div className="space-y-6">
            {/* Overall Compatibility Verdict Banner */}
            <section
              className={`rounded-2xl border p-6 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-5 ${
                result.overall_verdict === "excellent" ||
                result.overall_verdict === "good"
                  ? "bg-gradient-to-r from-emerald-50 to-amber-50/70 border-emerald-200"
                  : result.overall_verdict === "moderate"
                  ? "bg-amber-50 border-amber-300"
                  : "bg-red-50 border-red-200"
              }`}
            >
              <div className="space-y-1.5 flex-1">
                <div className="flex items-center gap-2 text-lg font-bold text-amber-950">
                  {result.overall_verdict === "not_recommended" ? (
                    <AlertTriangle className="w-6 h-6 text-red-700" />
                  ) : (
                    <CheckCircle2 className="w-6 h-6 text-emerald-700" />
                  )}
                  {result.overall_verdict_si}
                </div>
                <p className="text-sm text-stone-700 leading-relaxed">
                  {result.overall_summary_si}
                </p>
                <div className="flex flex-wrap gap-3 text-xs pt-1">
                  <span className="px-2.5 py-1 rounded-full bg-emerald-100 text-emerald-900 font-semibold">
                    සුභ: {result.matched_count}
                  </span>
                  <span className="px-2.5 py-1 rounded-full bg-amber-100 text-amber-900 font-semibold">
                    මධ්‍යම: {result.moderate_count}
                  </span>
                  <span className="px-2.5 py-1 rounded-full bg-red-100 text-red-900 font-semibold">
                    අසුභ: {result.unmatched_count}
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-4 bg-white/90 rounded-2xl px-6 py-4 border border-amber-200 shrink-0">
                <div className="text-center">
                  <div className="text-3xl font-extrabold text-red-950 font-mono">
                    {result.total_score}
                    <span className="text-base font-normal text-stone-500">
                      /20
                    </span>
                  </div>
                  <div className="text-xs font-semibold text-amber-800">
                    මුළු ලකුණු ({result.percentage}%)
                  </div>
                </div>
              </div>
            </section>

            {/* Partner Astrological Profiles */}
            <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {[
                { label: "මනාලිය", data: result.bride, accent: "text-red-900" },
                {
                  label: "මනාලයා",
                  data: result.groom,
                  accent: "text-amber-950",
                },
              ].map((p) => (
                <div
                  key={p.label}
                  className="bg-white/95 border border-amber-200/90 rounded-2xl p-4 grid grid-cols-2 gap-2 text-xs"
                >
                  <div className={`col-span-2 text-sm font-bold ${p.accent} border-b border-amber-100 pb-1.5`}>
                    {p.label}: {p.data.name}
                  </div>
                  <div>
                    <span className="text-stone-500">ලග්නය:</span>{" "}
                    <strong>{p.data.lagna_si}</strong>
                  </div>
                  <div>
                    <span className="text-stone-500">ජන්ම රාශිය:</span>{" "}
                    <strong>{p.data.moon_rashi_si}</strong>
                  </div>
                  <div>
                    <span className="text-stone-500">ජන්ම නැකත:</span>{" "}
                    <strong>
                      {p.data.nakshatra_si} (පාද {p.data.nakshatra_pada})
                    </strong>
                  </div>
                  <div>
                    <span className="text-stone-500">ගණය:</span>{" "}
                    <strong>{p.data.gana_si}</strong>
                  </div>
                  <div>
                    <span className="text-stone-500">නාඩිය:</span>{" "}
                    <strong>{p.data.nadi_si}</strong>
                  </div>
                  <div>
                    <span className="text-stone-500">රජ්ජු:</span>{" "}
                    <strong>{p.data.rajju_si}</strong>
                  </div>
                </div>
              ))}
            </section>

            {/* Kuja Dosha, Shani Mangala & Rahu/Ketu Dosha Cards */}
            <section className="grid grid-cols-1 lg:grid-cols-3 gap-5">
              {/* Kuja Dosha */}
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-5 space-y-3 shadow-xs">
                <div className="flex items-center justify-between border-b border-amber-100 pb-2.5">
                  <h3 className="text-base font-bold text-amber-950 flex items-center gap-2">
                    {result.kuja_dosha.is_compatible ? (
                      <ShieldCheck className="w-5 h-5 text-emerald-700" />
                    ) : (
                      <ShieldAlert className="w-5 h-5 text-red-700" />
                    )}
                    කුජ දෝෂ පරීක්ෂාව (Kuja / Mangala Dosha)
                  </h3>
                  <span
                    className={`text-xs px-2.5 py-0.5 rounded-full font-semibold ${
                      result.kuja_dosha.is_compatible
                        ? "bg-emerald-100 text-emerald-900"
                        : "bg-red-100 text-red-900"
                    }`}
                  >
                    {result.kuja_dosha.is_compatible ? "ගැළපේ" : "අවධානය"}
                  </span>
                </div>

                <p className="text-sm font-medium text-stone-800">
                  {result.kuja_dosha.verdict_si}
                </p>

                <div className="space-y-2 text-xs text-stone-700">
                  <div className="p-2.5 rounded-xl bg-amber-50/50 border border-amber-100">
                    <strong>මනාලිය:</strong> {result.kuja_dosha.bride.summary_si}
                  </div>
                  <div className="p-2.5 rounded-xl bg-amber-50/50 border border-amber-100">
                    <strong>මනාලයා:</strong> {result.kuja_dosha.groom.summary_si}
                  </div>
                </div>
              </div>

              {/* Shani Mangala */}
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-5 space-y-3 shadow-xs">
                <div className="flex items-center justify-between border-b border-amber-100 pb-2.5">
                  <h3 className="text-base font-bold text-amber-950 flex items-center gap-2">
                    {result.shani_mangala.is_compatible ? (
                      <ShieldCheck className="w-5 h-5 text-emerald-700" />
                    ) : (
                      <ShieldAlert className="w-5 h-5 text-amber-700" />
                    )}
                    ශනි මංගල දෝෂ පරීක්ෂාව (Shani Mangala)
                  </h3>
                  <span
                    className={`text-xs px-2.5 py-0.5 rounded-full font-semibold ${
                      result.shani_mangala.is_compatible
                        ? "bg-emerald-100 text-emerald-900"
                        : "bg-amber-100 text-amber-900"
                    }`}
                  >
                    {result.shani_mangala.is_compatible ? "සමතුලිතයි" : "මධ්‍යම"}
                  </span>
                </div>

                <p className="text-sm font-medium text-stone-800">
                  {result.shani_mangala.verdict_si}
                </p>

                <div className="space-y-2 text-xs text-stone-700">
                  <div className="p-2.5 rounded-xl bg-amber-50/50 border border-amber-100">
                    <strong>මනාලිය:</strong>{" "}
                    {result.shani_mangala.bride.summary_si}
                  </div>
                  <div className="p-2.5 rounded-xl bg-amber-50/50 border border-amber-100">
                    <strong>මනාලයා:</strong>{" "}
                    {result.shani_mangala.groom.summary_si}
                  </div>
                </div>
              </div>

              {/* Rahu / Ketu Dosha */}
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-5 space-y-3 shadow-xs">
                <div className="flex items-center justify-between border-b border-amber-100 pb-2.5">
                  <h3 className="text-base font-bold text-amber-950 flex items-center gap-2">
                    {result.rahu_ketu_dosha.is_compatible ? (
                      <ShieldCheck className="w-5 h-5 text-emerald-700" />
                    ) : (
                      <ShieldAlert className="w-5 h-5 text-red-700" />
                    )}
                    රාහු / කේතු දෝෂ පරීක්ෂාව
                  </h3>
                  <span
                    className={`text-xs px-2.5 py-0.5 rounded-full font-semibold ${
                      result.rahu_ketu_dosha.is_compatible
                        ? "bg-emerald-100 text-emerald-900"
                        : "bg-amber-100 text-amber-900"
                    }`}
                  >
                    {result.rahu_ketu_dosha.is_compatible ? "සමතුලිතයි" : "අවධානය"}
                  </span>
                </div>

                <p className="text-sm font-medium text-stone-800">
                  {result.rahu_ketu_dosha.verdict_si}
                </p>

                <div className="space-y-2 text-xs text-stone-700">
                  <div className="p-2.5 rounded-xl bg-amber-50/50 border border-amber-100">
                    <strong>මනාලිය:</strong>{" "}
                    {result.rahu_ketu_dosha.bride.summary_si}
                  </div>
                  <div className="p-2.5 rounded-xl bg-amber-50/50 border border-amber-100">
                    <strong>මනාලයා:</strong>{" "}
                    {result.rahu_ketu_dosha.groom.summary_si}
                  </div>
                </div>
              </div>
            </section>

            {/* Full 20 Porondam Table */}
            <section className="bg-white/95 border border-amber-200/90 rounded-2xl shadow-sm overflow-hidden">
              <div className="px-5 py-4 border-b border-amber-100">
                <h3 className="text-lg font-bold text-amber-950">
                  විසි පොරොන්දම් සවිස්තරාත්මක සටහන (20 Porondam Breakdown)
                </h3>
                <p className="text-xs text-amber-800/75">
                  ★ ප්‍රධාන පොරොන්දම් (නැකැත්, ගණ, යෝනි, රාශි, රජ්ජු, වේධ, නාඩි) විශේෂයෙන් සලකුණු කර ඇත
                </p>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-sm text-left border-collapse">
                  <thead>
                    <tr className="bg-amber-50/90 text-amber-950 border-b border-amber-200/80 text-xs">
                      <th className="py-3 px-4 font-semibold">#</th>
                      <th className="py-3 px-4 font-semibold">පොරොන්දම</th>
                      <th className="py-3 px-4 font-semibold">මනාලිය</th>
                      <th className="py-3 px-4 font-semibold">මනාලයා</th>
                      <th className="py-3 px-4 font-semibold text-center">ප්‍රතිඵලය</th>
                      <th className="py-3 px-4 font-semibold">විස්තරය</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-amber-100">
                    {result.factors.map((f) => (
                      <tr key={f.id} className="hover:bg-amber-50/40">
                        <td className="py-3 px-4 font-mono text-xs text-stone-500">
                          {f.id}
                        </td>
                        <td className="py-3 px-4 font-semibold text-amber-950">
                          {f.name_si}
                          {f.is_critical && (
                            <span className="ml-1.5 text-amber-600" title="ප්‍රධාන පොරොන්දම">
                              ★
                            </span>
                          )}
                        </td>
                        <td className="py-3 px-4 text-xs text-stone-800">
                          {f.bride_value_si}
                        </td>
                        <td className="py-3 px-4 text-xs text-stone-800">
                          {f.groom_value_si}
                        </td>
                        <td className="py-3 px-4 text-center">
                          <span
                            className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                              f.status === "auspicious"
                                ? "bg-emerald-100 text-emerald-900"
                                : f.status === "moderate"
                                ? "bg-amber-100 text-amber-900"
                                : "bg-red-100 text-red-900"
                            }`}
                          >
                            {f.status_si} ({f.score})
                          </span>
                        </td>
                        <td className="py-3 px-4 text-xs text-stone-600">
                          {f.explanation_si}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </div>
        )}
      </main>

      <footer className="border-t border-amber-200/70 bg-amber-50/50 py-4 text-center text-xs text-amber-900/75">
        ලංකා නැකැත් සහ කේන්දර • Swiss Ephemeris (Lahiri Sidereal) • Phase 4 Visi Porondam
      </footer>
    </div>
  );
}
