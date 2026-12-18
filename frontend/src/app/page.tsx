"use client";

import React, { useEffect, useState } from "react";
import { Compass, Moon, Sparkles, Star } from "lucide-react";
import BirthForm from "@/components/BirthForm";
import KendaraChart from "@/components/KendaraChart";
import ManualKendaraForm from "@/components/ManualKendaraForm";
import Navbar from "@/components/Navbar";
import PlanetaryTable from "@/components/PlanetaryTable";
import SimplePredictionsPanel from "@/components/SimplePredictionsPanel";
import {
  calculateHoroscope,
  fetchManualPredictionSummary,
  fetchPredictionSummary,
  type ManualKendaraInput,
} from "@/lib/api";
import type { HoroscopeRequest, HoroscopeResponse } from "@/types/astrology";
import type { PredictionSummaryResponse } from "@/types/predictions";

export default function HomePage() {
  const [inputMode, setInputMode] = useState<"birth_time" | "manual_kendara">(
    "birth_time"
  );
  const [horoscope, setHoroscope] = useState<HoroscopeResponse | null>(null);
  const [prediction, setPrediction] =
    useState<PredictionSummaryResponse | null>(null);
  const [activeTab, setActiveTab] = useState<"kendara" | "summary">("kendara");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleManualCalculate = async (req: ManualKendaraInput) => {
    setLoading(true);
    setError(null);
    try {
      const predData = await fetchManualPredictionSummary(req);
      setHoroscope(null);
      setPrediction(predData);
      setActiveTab("summary");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "හඳහනේ තොරතුරු අනුව පලාපල ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleCalculate = async (req: HoroscopeRequest) => {
    setLoading(true);
    setError(null);
    try {
      const [horoData, predData] = await Promise.all([
        calculateHoroscope(req),
        fetchPredictionSummary({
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
        }),
      ]);
      setHoroscope(horoData);
      setPrediction(predData);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "කේන්දරය ගණනය කිරීමේදී දෝෂයක් ඇතිවිය."
      );
    } finally {
      setLoading(false);
    }
  };

  // Load an initial sample chart on first mount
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
      node_type: "true",
    });
  }, []);

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />

      {/* Main Content */}
      <main className="max-w-6xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8 space-y-6 flex-1">
        {/* Input Mode Switcher (Birth Time vs Manual Kendara Dasha Balance) */}
        <div className="no-print space-y-3">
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
              submitLabel="සරල පලාපල සහ අපල බලන්න"
            />
          )}
        </div>

        {error && (
          <div className="no-print rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-900">
            <strong>දෝෂයකි:</strong> {error}
          </div>
        )}

        {!horoscope && prediction && (
          <div className="space-y-6">
            <SimplePredictionsPanel
              summary={prediction}
              onDownloadPdf={() => window.print()}
            />
          </div>
        )}

        {horoscope && (
          <div className="space-y-6">
            {/* Result View Switcher Tabs */}
            <div className="no-print flex flex-wrap gap-2 border-b border-amber-200 pb-3">
              <button
                type="button"
                onClick={() => setActiveTab("kendara")}
                className={`px-4 py-2 rounded-xl text-sm font-semibold transition-colors cursor-pointer ${
                  activeTab === "kendara"
                    ? "bg-amber-900 text-white shadow-xs"
                    : "bg-white text-amber-950 border border-amber-200 hover:bg-amber-50"
                }`}
              >
                කේන්දර සටහන සහ ග්‍රහ ස්ඵුට
              </button>
              <button
                type="button"
                onClick={() => setActiveTab("summary")}
                className={`px-4 py-2 rounded-xl text-sm font-semibold transition-colors cursor-pointer flex items-center gap-1.5 ${
                  activeTab === "summary"
                    ? "bg-red-900 text-white shadow-xs"
                    : "bg-white text-red-950 border border-amber-200 hover:bg-amber-50"
                }`}
              >
                <Sparkles className="w-4 h-4" />
                සරල පලාපල සහ අපල විස්තරය
              </button>
            </div>

            {/* Tab 1: Kendara Charts & Planetary Table (always visible in print) */}
            <div className={activeTab === "kendara" ? "space-y-6" : "hidden print:block space-y-6"}>
            {/* Key Astrological Summary Cards */}
            <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4 shadow-xs">
                <div className="flex items-center gap-2 text-xs text-amber-800 font-medium mb-1">
                  <Compass className="w-4 h-4 text-red-800" />
                  උදය ලග්නය (Lagna)
                </div>
                <div className="text-xl font-bold text-red-950">
                  {horoscope.lagna.rashi_si}
                </div>
                <div className="text-xs text-stone-600 mt-0.5">
                  {horoscope.lagna.dms_in_rashi.formatted} • නවාංශකය:{" "}
                  {horoscope.lagna.navamsa_rashi_si}
                </div>
              </div>

              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4 shadow-xs">
                <div className="flex items-center gap-2 text-xs text-amber-800 font-medium mb-1">
                  <Moon className="w-4 h-4 text-amber-700" />
                  ජන්ම රාශිය (Chandra)
                </div>
                <div className="text-xl font-bold text-amber-950">
                  {horoscope.moon_rashi_si}
                </div>
                <div className="text-xs text-stone-600 mt-0.5">
                  සඳු පිහිටි රාශිය
                </div>
              </div>

              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4 shadow-xs">
                <div className="flex items-center gap-2 text-xs text-amber-800 font-medium mb-1">
                  <Star className="w-4 h-4 text-amber-600" />
                  ජන්ම නැකත (Nakshatra)
                </div>
                <div className="text-xl font-bold text-amber-950">
                  {horoscope.janma_nakshatra_si}
                </div>
                <div className="text-xs text-stone-600 mt-0.5">
                  පාදය {horoscope.janma_nakshatra_pada} •{" "}
                  {horoscope.location.name_si}
                </div>
              </div>

              <div className="bg-white/95 border border-amber-200/90 rounded-2xl p-4 shadow-xs">
                <div className="flex items-center gap-2 text-xs text-amber-800 font-medium mb-1">
                  <Sparkles className="w-4 h-4 text-amber-700" />
                  ලහිරි අයනාංශය & වේලාව
                </div>
                <div className="text-lg font-bold text-amber-950 font-mono">
                  {horoscope.ayanamsa_dms.formatted}
                </div>
                <div className="text-xs text-stone-600 mt-0.5">
                  UTC{horoscope.timezone.offset_str} (JD{" "}
                  {horoscope.julian_day_ut.toFixed(2)})
                </div>
              </div>
            </section>

            {/* Lagna & Navamsa Traditional 12-House SVG Charts */}
            <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <KendaraChart
                titleSi="ලග්න කේන්දරය (Lagna Chart - D1)"
                subtitleEn={`${horoscope.lagna.rashi_en} • ${horoscope.location.name_en}`}
                lagnaMarkerSi="ල"
                houses={horoscope.lagna_chart}
                centerLabelSi="ලග්න"
              />
              <KendaraChart
                titleSi="නවාංශක කේන්දරය (Navamsa Chart - D9)"
                subtitleEn={`Navamsa Lagna: ${horoscope.lagna.navamsa_rashi_en}`}
                lagnaMarkerSi="න.ල"
                houses={horoscope.navamsa_chart}
                centerLabelSi="නවාංශක"
              />
            </section>

            {/* Planetary Positions Table */}
            <PlanetaryTable
              lagna={horoscope.lagna}
              planets={horoscope.planets}
            />
            </div>

            {/* Tab 2: Simple Sinhala Life Predictions, Apala & Remedies (also appended in print) */}
            {prediction && (
              <div
                className={
                  activeTab === "summary"
                    ? "space-y-6"
                    : "hidden print:block print-break-before space-y-6"
                }
              >
                <SimplePredictionsPanel
                  summary={prediction}
                  onDownloadPdf={() => window.print()}
                />
              </div>
            )}
          </div>
        )}
      </main>

      <footer className="border-t border-amber-200/70 bg-amber-50/50 py-4 text-center text-xs text-amber-900/75">
        ලංකා නැකැත් සහ කේන්දර • Swiss Ephemeris (Lahiri Sidereal) • Phase 1 Foundation
      </footer>
    </div>
  );
}
