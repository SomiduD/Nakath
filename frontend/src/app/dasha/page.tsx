"use client";

import React, { useEffect, useState } from "react";
import {
  ChevronDown,
  ChevronRight,
  Clock,
  Hourglass,
  Layers,
  Sparkles,
} from "lucide-react";
import BirthForm from "@/components/BirthForm";
import ManualKendaraForm from "@/components/ManualKendaraForm";
import Navbar from "@/components/Navbar";
import {
  fetchDasha,
  fetchManualDasha,
  type ManualKendaraInput,
} from "@/lib/api";
import type { HoroscopeRequest } from "@/types/astrology";
import type { DashaResponse } from "@/types/dasha";

export default function DashaPage() {
  const [inputMode, setInputMode] = useState<"birth_time" | "manual_kendara">(
    "birth_time"
  );
  const [dasha, setDasha] = useState<DashaResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [openMahaIdx, setOpenMahaIdx] = useState<number | null>(null);
  const [openAntarKey, setOpenAntarKey] = useState<string | null>(null);

  const applyDashaResponse = (data: DashaResponse) => {
    setDasha(data);
    const curMahaIdx = data.maha_dashas.findIndex((m) => m.is_current);
    if (curMahaIdx !== -1) {
      setOpenMahaIdx(curMahaIdx);
      const curAntarIdx = data.maha_dashas[curMahaIdx].antardashas.findIndex(
        (a) => a.is_current
      );
      if (curAntarIdx !== -1) {
        setOpenAntarKey(`${curMahaIdx}-${curAntarIdx}`);
      }
    } else {
      setOpenMahaIdx(0);
      setOpenAntarKey("0-0");
    }
  };

  const handleManualCalculate = async (req: ManualKendaraInput) => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchManualDasha(req);
      applyDashaResponse(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "දශා ශේෂය අනුව විංශෝත්තරී දශා ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleCalculate = async (req: HoroscopeRequest) => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchDasha({
        name: req.name,
        year: req.year,
        month: req.month,
        day: req.day,
        hour: req.hour,
        minute: req.minute,
        second: req.second,
        city_id: req.city_id,
        latitude: req.latitude,
        longitude: req.longitude,
      });
      setDasha(data);

      // Auto-expand currently running Maha Dasha & Antardasha
      const curMahaIdx = data.maha_dashas.findIndex((m) => m.is_current);
      if (curMahaIdx !== -1) {
        setOpenMahaIdx(curMahaIdx);
        const curAntarIdx = data.maha_dashas[curMahaIdx].antardashas.findIndex(
          (a) => a.is_current
        );
        if (curAntarIdx !== -1) {
          setOpenAntarKey(`${curMahaIdx}-${curAntarIdx}`);
        }
      } else {
        setOpenMahaIdx(0);
        setOpenAntarKey("0-0");
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "විංශෝත්තරී දශා ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleCalculate({
      name: "නිමල් පෙරේරා",
      year: 1996,
      month: 7,
      day: 15,
      hour: 8,
      minute: 30,
      second: 0,
      city_id: "colombo",
    });
  }, []);

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />

      <main className="max-w-6xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8 space-y-6 flex-1">
        <div className="space-y-3">
          <div className="inline-flex flex-wrap rounded-xl bg-amber-100/70 p-1 border border-amber-200/80 text-xs">
            <button
              type="button"
              onClick={() => setInputMode("birth_time")}
              className={`px-3.5 py-2 rounded-lg font-semibold transition-colors cursor-pointer ${
                inputMode === "birth_time"
                  ? "bg-white text-amber-950 shadow-2xs"
                  : "text-amber-900/80 hover:text-amber-950"
              }`}
            >
              උපන් දිනය සහ වේලාව ඇත
            </button>
            <button
              type="button"
              onClick={() => setInputMode("manual_kendara")}
              className={`px-3.5 py-2 rounded-lg font-semibold transition-colors cursor-pointer ${
                inputMode === "manual_kendara"
                  ? "bg-white text-red-950 shadow-2xs"
                  : "text-amber-900/80 hover:text-amber-950"
              }`}
            >
              හඳහනේ තොරතුරු වලින් (නැකැත් පාදය + දශා ශේෂය)
            </button>
          </div>

          {inputMode === "birth_time" ? (
            <BirthForm onSubmit={handleCalculate} loading={loading} />
          ) : (
            <ManualKendaraForm
              onSubmit={handleManualCalculate}
              loading={loading}
              submitLabel="විංශෝත්තරී දශා සටහන සකසන්න"
              showLagnaField={false}
            />
          )}
        </div>

        {error && (
          <div className="rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-900">
            <strong>දෝෂයකි:</strong> {error}
          </div>
        )}

        {dasha && (
          <div className="space-y-6">
            {/* Balance at Birth + Current Running Dasha */}
            <section className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              {/* Garbha Sheshaya */}
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-5 shadow-xs space-y-2">
                <div className="flex items-center gap-2 text-xs font-semibold text-amber-800">
                  <Hourglass className="w-4 h-4 text-amber-700" />
                  උපතේදී ඉතිරි මහා දශාව (ගර්භ ශේෂය)
                </div>
                <div className="text-lg font-bold text-red-950">
                  {dasha.balance_at_birth.formatted_si}
                </div>
                <div className="text-xs text-stone-600">
                  ජන්ම නැකත: <strong>{dasha.janma_nakshatra_si}</strong> (පාද{" "}
                  {dasha.janma_nakshatra_pada}) • සඳු ස්ඵුටය:{" "}
                  <span className="font-mono">{dasha.moon_longitude.toFixed(4)}°</span>
                </div>
              </div>

              {/* Current Active Maha -> Antar -> Pratyantar */}
              {dasha.current_dasha && (
                <div className="bg-gradient-to-br from-amber-50 to-orange-50/60 border border-amber-300 rounded-2xl p-5 shadow-xs space-y-2.5">
                  <div className="flex items-center justify-between">
                    <span className="flex items-center gap-2 text-xs font-semibold text-red-900">
                      <Sparkles className="w-4 h-4 text-amber-600" />
                      වර්තමාන දශා කාලය (Current Running Dasha)
                    </span>
                    <span className="text-[11px] font-mono px-2 py-0.5 rounded-full bg-white border border-amber-200 text-amber-900">
                      {dasha.current_dasha.reference_date}
                    </span>
                  </div>

                  <div className="grid grid-cols-3 gap-2 text-center">
                    <div className="bg-white/90 rounded-xl p-2.5 border border-amber-200/80">
                      <div className="text-[11px] text-amber-800">මහා දශාව</div>
                      <div className="text-base font-bold text-red-950">
                        {dasha.current_dasha.maha_lord_si}
                      </div>
                      <div className="text-[10px] font-mono text-stone-500 mt-0.5">
                        {dasha.current_dasha.maha_period}
                      </div>
                    </div>

                    <div className="bg-white/90 rounded-xl p-2.5 border border-amber-200/80">
                      <div className="text-[11px] text-amber-800">අතුරු දශාව</div>
                      <div className="text-base font-bold text-amber-950">
                        {dasha.current_dasha.antar_lord_si}
                      </div>
                      <div className="text-[10px] font-mono text-stone-500 mt-0.5">
                        {dasha.current_dasha.antar_period}
                      </div>
                    </div>

                    <div className="bg-white/90 rounded-xl p-2.5 border border-amber-200/80">
                      <div className="text-[11px] text-amber-800">විදශාව</div>
                      <div className="text-base font-bold text-emerald-900">
                        {dasha.current_dasha.pratyantar_lord_si}
                      </div>
                      <div className="text-[10px] font-mono text-stone-500 mt-0.5">
                        {dasha.current_dasha.pratyantar_period}
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </section>

            {/* 120-Year Interactive Accordion Timeline */}
            <section className="bg-white/95 border border-amber-200/90 rounded-2xl shadow-sm overflow-hidden">
              <div className="px-5 py-4 border-b border-amber-100 flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="text-lg font-bold text-amber-950 flex items-center gap-2">
                    <Layers className="w-5 h-5 text-amber-700" />
                    විංශෝත්තරී මහා දශා, අතුරු දශා සහ විදශා සටහන (120 Years)
                  </h2>
                  <p className="text-xs text-amber-800/75">
                    අතුරු දශා (Antardasha) සහ විදශා (Pratyantardasha) බැලීමට ඕනෑම මහා දශාවක් මත ක්ලික් කරන්න
                  </p>
                </div>
              </div>

              <div className="divide-y divide-amber-100">
                {dasha.maha_dashas.map((maha, mIdx) => {
                  const isMahaOpen = openMahaIdx === mIdx;
                  return (
                    <div key={`${maha.lord_key}-${mIdx}`}>
                      {/* Level 1: Maha Dasha Row */}
                      <button
                        type="button"
                        onClick={() =>
                          setOpenMahaIdx(isMahaOpen ? null : mIdx)
                        }
                        className={`w-full px-5 py-3.5 flex flex-wrap items-center justify-between gap-3 text-left transition-colors cursor-pointer ${
                          maha.is_current
                            ? "bg-amber-50/90 hover:bg-amber-100/70"
                            : "hover:bg-amber-50/40"
                        }`}
                      >
                        <div className="flex items-center gap-3">
                          {isMahaOpen ? (
                            <ChevronDown className="w-4 h-4 text-amber-800" />
                          ) : (
                            <ChevronRight className="w-4 h-4 text-amber-800" />
                          )}
                          <span className="text-base font-bold text-amber-950">
                            {maha.lord_si} මහා දශාව
                          </span>
                          <span className="text-xs text-stone-500">
                            ({maha.lord_en} • වර්ෂ {maha.years})
                          </span>
                          {maha.is_birth_dasha && (
                            <span className="text-[11px] px-2 py-0.5 rounded-full bg-stone-100 text-stone-700 font-medium">
                              උපන් දශාව
                            </span>
                          )}
                          {maha.is_current && (
                            <span className="text-[11px] px-2 py-0.5 rounded-full bg-red-100 text-red-900 font-semibold">
                              වර්තමාන
                            </span>
                          )}
                        </div>

                        <div className="font-mono text-sm font-semibold text-amber-900">
                          {maha.start_date} → {maha.end_date}
                        </div>
                      </button>

                      {/* Level 2: Antardashas */}
                      {isMahaOpen && (
                        <div className="bg-amber-50/25 border-t border-amber-100 px-4 sm:px-8 py-3 space-y-2">
                          <div className="text-xs font-semibold text-amber-900 mb-2">
                            {maha.lord_si} මහා දශාවේ අතුරු දශා (Antardasha):
                          </div>

                          {maha.antardashas.map((antar, aIdx) => {
                            const aKey = `${mIdx}-${aIdx}`;
                            const isAntarOpen = openAntarKey === aKey;

                            return (
                              <div
                                key={aKey}
                                className={`rounded-xl border overflow-hidden ${
                                  antar.is_current
                                    ? "border-amber-400 bg-white"
                                    : "border-amber-200/80 bg-white/90"
                                }`}
                              >
                                <button
                                  type="button"
                                  onClick={() =>
                                    setOpenAntarKey(isAntarOpen ? null : aKey)
                                  }
                                  className="w-full px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-left hover:bg-amber-50/50 transition-colors cursor-pointer"
                                >
                                  <div className="flex items-center gap-2">
                                    {isAntarOpen ? (
                                      <ChevronDown className="w-3.5 h-3.5 text-amber-700" />
                                    ) : (
                                      <ChevronRight className="w-3.5 h-3.5 text-amber-700" />
                                    )}
                                    <span className="font-semibold text-sm text-amber-950">
                                      {maha.lord_si} – {antar.lord_si} අතුරු දශාව
                                    </span>
                                    {antar.is_current && (
                                      <span className="text-[11px] px-2 py-0.5 rounded-full bg-amber-100 text-amber-950 font-semibold">
                                        වර්තමාන
                                      </span>
                                    )}
                                  </div>
                                  <div className="text-xs font-mono text-stone-700">
                                    {antar.start_date} – {antar.end_date}
                                  </div>
                                </button>

                                {/* Level 3: Pratyantardashas */}
                                {isAntarOpen && (
                                  <div className="border-t border-amber-100 bg-amber-50/30 px-4 py-3">
                                    <div className="text-[11px] font-semibold text-amber-900 mb-2 flex items-center gap-1">
                                      <Clock className="w-3 h-3" />
                                      විදශා / ප්‍රත්‍යන්තර දශා (Pratyantardasha):
                                    </div>
                                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
                                      {antar.pratyantardashas.map((p, pIdx) => (
                                        <div
                                          key={pIdx}
                                          className={`rounded-lg px-3 py-2 border text-xs flex items-center justify-between ${
                                            p.is_current
                                              ? "bg-emerald-50 border-emerald-300 text-emerald-950 font-semibold"
                                              : "bg-white border-amber-100 text-stone-700"
                                          }`}
                                        >
                                          <span>
                                            {p.lord_si}
                                            {p.is_current && " •"}
                                          </span>
                                          <span className="font-mono text-[11px]">
                                            {p.start_date} – {p.end_date}
                                          </span>
                                        </div>
                                      ))}
                                    </div>
                                  </div>
                                )}
                              </div>
                            );
                          })}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </section>
          </div>
        )}
      </main>

      <footer className="border-t border-amber-200/70 bg-amber-50/50 py-4 text-center text-xs text-amber-900/75">
        ලංකා නැකැත් සහ කේන්දර • Swiss Ephemeris (Lahiri Sidereal) • Phase 3 Vimshottari Dasha
      </footer>
    </div>
  );
}
