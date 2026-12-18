"use client";

import React, { useState } from "react";
import { BookOpen, Calendar, Hourglass, Sparkles, Star } from "lucide-react";
import type { ManualKendaraInput } from "@/lib/api";

interface ManualKendaraFormProps {
  onSubmit: (data: ManualKendaraInput) => void;
  loading: boolean;
  submitLabel?: string;
  showLagnaField?: boolean;
}

const NAKSHATRA_OPTIONS = [
  { id: 1, si: "අස්විද", lordSi: "කේතු", maxYears: 7 },
  { id: 2, si: "බෙරණ", lordSi: "ශුක්‍ර", maxYears: 20 },
  { id: 3, si: "කැති", lordSi: "රවි", maxYears: 6 },
  { id: 4, si: "රෙහෙණ", lordSi: "සඳු", maxYears: 10 },
  { id: 5, si: "මුවසිරස", lordSi: "කුජ", maxYears: 7 },
  { id: 6, si: "අද", lordSi: "රාහු", maxYears: 18 },
  { id: 7, si: "පුනාවස", lordSi: "ගුරු", maxYears: 16 },
  { id: 8, si: "පුෂ", lordSi: "ශනි", maxYears: 19 },
  { id: 9, si: "අස්ලිස", lordSi: "බුධ", maxYears: 17 },
  { id: 10, si: "මා", lordSi: "කේතු", maxYears: 7 },
  { id: 11, si: "පුවපල්", lordSi: "ශුක්‍ර", maxYears: 20 },
  { id: 12, si: "උත්‍රපල්", lordSi: "රවි", maxYears: 6 },
  { id: 13, si: "හත", lordSi: "සඳු", maxYears: 10 },
  { id: 14, si: "සිත", lordSi: "කුජ", maxYears: 7 },
  { id: 15, si: "සා", lordSi: "රාහු", maxYears: 18 },
  { id: 16, si: "විසා", lordSi: "ගුරු", maxYears: 16 },
  { id: 17, si: "අනුර", lordSi: "ශනි", maxYears: 19 },
  { id: 18, si: "දෙට", lordSi: "බුධ", maxYears: 17 },
  { id: 19, si: "මුල", lordSi: "කේතු", maxYears: 7 },
  { id: 20, si: "පුවසල", lordSi: "ශුක්‍ර", maxYears: 20 },
  { id: 21, si: "උත්‍රසල", lordSi: "රවි", maxYears: 6 },
  { id: 22, si: "සුවණ", lordSi: "සඳු", maxYears: 10 },
  { id: 23, si: "දෙනට", lordSi: "කුජ", maxYears: 7 },
  { id: 24, si: "සියාවස", lordSi: "රාහු", maxYears: 18 },
  { id: 25, si: "පුවපුටුප", lordSi: "ගුරු", maxYears: 16 },
  { id: 26, si: "උත්‍රපුටුප", lordSi: "ශනි", maxYears: 19 },
  { id: 27, si: "රේවතී", lordSi: "බුධ", maxYears: 17 },
];

const RASHI_NAMES_SI = [
  "මේෂ",
  "වෘෂභ",
  "මිථුන",
  "කටක",
  "සිංහ",
  "කන්‍යා",
  "තුලා",
  "වෘශ්චික",
  "ධනු",
  "මකර",
  "කුම්භ",
  "මීන",
];

function computeMoonRashiSi(nakId: number, pada: number): string {
  const globalPada = (nakId - 1) * 4 + (pada - 1);
  const rashiIdx = Math.floor(globalPada / 9);
  return RASHI_NAMES_SI[rashiIdx] || "මේෂ";
}

export default function ManualKendaraForm({
  onSubmit,
  loading,
  submitLabel = "පලාපල සහ දශා බලන්න",
  showLagnaField = true,
}: ManualKendaraFormProps) {
  const [name, setName] = useState("");
  const [dateStr, setDateStr] = useState("1995-05-10");
  const [nakshatraId, setNakshatraId] = useState(1);
  const [pada, setPada] = useState(2);
  const [balYears, setBalYears] = useState(4);
  const [balMonths, setBalMonths] = useState(5);
  const [balDays, setBalDays] = useState(12);
  const [lagnaId, setLagnaId] = useState<number>(0);

  const selectedNak =
    NAKSHATRA_OPTIONS.find((n) => n.id === nakshatraId) || NAKSHATRA_OPTIONS[0];
  const derivedMoonRashiSi = computeMoonRashiSi(nakshatraId, pada);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const [year, month, day] = dateStr.split("-").map(Number);
    onSubmit({
      name: name.trim() || undefined,
      year,
      month,
      day,
      nakshatra_id: nakshatraId,
      nakshatra_pada: pada,
      balance_years: Math.min(balYears, selectedNak.maxYears),
      balance_months: balMonths,
      balance_days: balDays,
      lagna_rashi_id: lagnaId > 0 ? lagnaId : undefined,
    });
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="bg-white/95 border border-amber-200/90 rounded-2xl shadow-sm p-5 sm:p-6 space-y-5"
    >
      <div className="border-b border-amber-100 pb-3">
        <h2 className="text-lg font-bold text-amber-950 flex items-center gap-2">
          <BookOpen className="w-5 h-5 text-red-800" />
          හඳහනේ තොරතුරු ඇතුළත් කරන්න (උපන් වේලාව අවශ්‍ය නොවේ)
        </h2>
        <p className="text-xs text-amber-800/80 mt-0.5">
          ඔබේ පැරණි කේන්දර පොතේ ඇති උපන් දිනය, ජන්ම නැකත/පාදය සහ උපන් දශා ශේෂය ඇතුළත් කරන්න
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Name */}
        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1.5">
            නම (විකල්ප)
          </label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="උදා: සුමනා පෙරේරා"
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3.5 py-2.5 text-sm text-stone-900"
          />
        </div>

        {/* Birth Date */}
        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1.5 flex items-center gap-1">
            <Calendar className="w-3.5 h-3.5 text-amber-700" />
            උපන් දිනය
          </label>
          <input
            type="date"
            required
            min="1900-01-01"
            max="2100-12-31"
            value={dateStr}
            onChange={(e) => setDateStr(e.target.value)}
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3.5 py-2.5 text-sm text-stone-900"
          />
        </div>

        {/* Janma Nakshatra */}
        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1.5 flex items-center gap-1">
            <Star className="w-3.5 h-3.5 text-amber-700" />
            ජන්ම නැකත
          </label>
          <select
            value={nakshatraId}
            onChange={(e) => {
              const id = Number(e.target.value);
              setNakshatraId(id);
              const nak = NAKSHATRA_OPTIONS.find((n) => n.id === id);
              if (nak && balYears > nak.maxYears) {
                setBalYears(Math.max(0, nak.maxYears - 1));
              }
            }}
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3.5 py-2.5 text-sm text-stone-900"
          >
            {NAKSHATRA_OPTIONS.map((n) => (
              <option key={n.id} value={n.id}>
                {n.id}. {n.si} ({n.lordSi} — උපරිම වර්ෂ {n.maxYears})
              </option>
            ))}
          </select>
        </div>

        {/* Nakshatra Pada */}
        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1.5">
            නැකැත් පාදය (1–4)
          </label>
          <div className="grid grid-cols-4 gap-1.5">
            {[1, 2, 3, 4].map((p) => (
              <button
                key={p}
                type="button"
                onClick={() => setPada(p)}
                className={`py-2.5 rounded-xl text-sm font-bold border transition-colors cursor-pointer ${
                  pada === p
                    ? "bg-red-900 text-white border-red-900"
                    : "bg-amber-50/40 text-amber-950 border-amber-200 hover:bg-amber-100/70"
                }`}
              >
                {p}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Dasha Balance (Y / M / D) + Optional Lagna */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-amber-100">
        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1.5 flex items-center gap-1">
            <Hourglass className="w-3.5 h-3.5 text-amber-700" />
            උපන් දශා ශේෂය — {selectedNak.lordSi} මහා දශාවෙන් ඉතිරි කාලය (උපරිම වර්ෂ{" "}
            {selectedNak.maxYears})
          </label>
          <div className="grid grid-cols-3 gap-2.5">
            <div>
              <span className="block text-[11px] text-stone-600 mb-1">වර්ෂ</span>
              <input
                type="number"
                min={0}
                max={selectedNak.maxYears}
                value={balYears}
                onChange={(e) => setBalYears(Number(e.target.value))}
                className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3 py-2 text-sm font-mono text-stone-900"
              />
            </div>
            <div>
              <span className="block text-[11px] text-stone-600 mb-1">මාස (0–11)</span>
              <input
                type="number"
                min={0}
                max={11}
                value={balMonths}
                onChange={(e) => setBalMonths(Number(e.target.value))}
                className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3 py-2 text-sm font-mono text-stone-900"
              />
            </div>
            <div>
              <span className="block text-[11px] text-stone-600 mb-1">දින (0–30)</span>
              <input
                type="number"
                min={0}
                max={30}
                value={balDays}
                onChange={(e) => setBalDays(Number(e.target.value))}
                className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3 py-2 text-sm font-mono text-stone-900"
              />
            </div>
          </div>
        </div>

        {showLagnaField && (
          <div>
            <label className="block text-xs font-semibold text-amber-950 mb-1.5">
              උදය ලග්නය (විකල්ප — හඳහනේ තිබේ නම් තෝරන්න)
            </label>
            <select
              value={lagnaId}
              onChange={(e) => setLagnaId(Number(e.target.value))}
              className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3.5 py-2.5 text-sm text-stone-900 mt-4"
            >
              <option value={0}>නොදනී (ජන්ම රාශිය / චන්ද්‍ර ලග්නය භාවිතා කරන්න)</option>
              {RASHI_NAMES_SI.map((r, idx) => (
                <option key={idx + 1} value={idx + 1}>
                  {idx + 1}. {r} ලග්නය
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* Live Derived Moon Rashi Preview + Submit */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-2 border-t border-amber-100">
        <div className="inline-flex flex-wrap items-center gap-2 px-3 py-1.5 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-950">
          <span>
            ජන්ම රාශිය: <strong className="text-red-900">{derivedMoonRashiSi}</strong>
          </span>
          <span>•</span>
          <span>
            උපන් දශාව: <strong>{selectedNak.lordSi} මහා දශාව</strong>
          </span>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-xl bg-gradient-to-r from-red-900 to-amber-800 hover:from-red-800 hover:to-amber-700 text-white font-semibold text-sm shadow-sm cursor-pointer disabled:opacity-60"
        >
          <Sparkles className="w-4 h-4" />
          {loading ? "ගණනය වෙමින් පවතී..." : submitLabel}
        </button>
      </div>
    </form>
  );
}
