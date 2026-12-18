"use client";

import React, { useEffect, useState } from "react";
import { Download, Printer } from "lucide-react";
import BirthForm from "@/components/BirthForm";
import KendaraChart from "@/components/KendaraChart";
import Navbar from "@/components/Navbar";
import PlanetaryTable from "@/components/PlanetaryTable";
import SimplePredictionsPanel from "@/components/SimplePredictionsPanel";
import {
  fetchFullHoroscopeReport,
  fetchPredictionSummary,
  type FullHoroscopeReportResponse,
} from "@/lib/api";
import type { HoroscopeRequest } from "@/types/astrology";
import type { PredictionSummaryResponse } from "@/types/predictions";

export default function HoroscopeReportPage() {
  const [report, setReport] = useState<FullHoroscopeReportResponse | null>(
    null
  );
  const [prediction, setPrediction] =
    useState<PredictionSummaryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleGenerate = async (req: HoroscopeRequest) => {
    setLoading(true);
    setError(null);
    try {
      const [data, pred] = await Promise.all([
        fetchFullHoroscopeReport(req),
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
      setReport(data);
      setPrediction(pred);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "සම්පූර්ණ කේන්දර වාර්තාව සැකසීමේදී දෝෂයක් ඇතිවිය."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleGenerate({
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

  const handlePrintPdf = () => {
    window.print();
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />

      <main className="max-w-5xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8 space-y-6 flex-1">
        {/* Controls (Hidden when printing to PDF) */}
        <div className="no-print space-y-4">
          <BirthForm onSubmit={handleGenerate} loading={loading} />

          {report && (
            <div className="flex flex-wrap items-center justify-between gap-3 bg-amber-50 border border-amber-200 rounded-2xl px-5 py-3.5">
              <div className="text-xs text-amber-950">
                <strong>සම්පූර්ණ A4 සිංහල PDF කේන්දර වාර්තාව සූදානම්!</strong>{" "}
                &ldquo;Save as PDF&rdquo; තෝරා උසස් තත්ත්වයේ සිංහල PDF ගොනුවක් ලෙස බාගත කරන්න.
              </div>
              <button
                type="button"
                onClick={handlePrintPdf}
                className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-red-900 to-amber-800 hover:from-red-800 hover:to-amber-700 text-white text-sm font-semibold shadow-sm cursor-pointer"
              >
                <Download className="w-4 h-4" />
                PDF බාගත කරන්න / මුද්‍රණය
              </button>
            </div>
          )}
        </div>

        {error && (
          <div className="no-print rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-900">
            <strong>දෝෂයකි:</strong> {error}
          </div>
        )}

        {/* Printable A4 Sinhala Horoscope Report */}
        {report && (
          <article className="bg-white border-2 border-amber-300/90 rounded-2xl p-6 sm:p-8 shadow-sm print-flat space-y-6">
            {/* Traditional Sinhala Report Header */}
            <header className="text-center border-b-2 border-amber-800/30 pb-5 space-y-1.5">
              <div className="text-xs font-semibold tracking-widest text-amber-800 uppercase">
                ශ්‍රී ලංකා සිංහල ජ්‍යොතිෂ කේන්දර වාර්තාව
              </div>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-red-950">
                ජන්ම පත්‍රය — {report.horoscope.name || "ජන්මියා"}
              </h1>
              <p className="text-xs text-stone-600">
                Swiss Ephemeris (Lahiri Sidereal Ayanamsa:{" "}
                <span className="font-mono">
                  {report.horoscope.ayanamsa_dms.formatted}
                </span>
                ) • ශ්‍රී ලංකා ඓතිහාසික වේලා කලාපය: UTC
                {report.horoscope.timezone.offset_str}
              </p>
            </header>

            {/* Birth Details & Birth Panchanga Grid */}
            <section className="grid grid-cols-1 md:grid-cols-2 gap-4 print-avoid-break">
              <div className="rounded-xl border border-amber-200 bg-amber-50/30 p-4 space-y-1.5 text-xs">
                <h2 className="text-sm font-bold text-red-950 border-b border-amber-200 pb-1 mb-2">
                  උපන් තොරතුරු (Birth Details)
                </h2>
                <div className="flex justify-between">
                  <span className="text-stone-600">උපන් දිනය හා වේලාව:</span>
                  <strong className="font-mono">
                    {report.dasha.birth_date_str} (UTC
                    {report.horoscope.timezone.offset_str})
                  </strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-stone-600">උපන් ස්ථානය:</span>
                  <strong>
                    {report.horoscope.location.name_si} (
                    {report.horoscope.location.latitude.toFixed(2)}°N,{" "}
                    {report.horoscope.location.longitude.toFixed(2)}°E)
                  </strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-stone-600">උදය ලග්නය:</span>
                  <strong className="text-red-900">
                    {report.horoscope.lagna.rashi_si} (
                    {report.horoscope.lagna.dms_in_rashi.formatted})
                  </strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-stone-600">නවාංශක ලග්නය:</span>
                  <strong>{report.horoscope.lagna.navamsa_rashi_si}</strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-stone-600">ජන්ම රාශිය / නැකත:</span>
                  <strong>
                    {report.horoscope.moon_rashi_si} •{" "}
                    {report.horoscope.janma_nakshatra_si} (පාද{" "}
                    {report.horoscope.janma_nakshatra_pada})
                  </strong>
                </div>
              </div>

              <div className="rounded-xl border border-amber-200 bg-amber-50/30 p-4 space-y-1.5 text-xs">
                <h2 className="text-sm font-bold text-red-950 border-b border-amber-200 pb-1 mb-2">
                  උපන් දින පංචාංගය (Birth Panchanga)
                </h2>
                <div className="flex justify-between">
                  <span className="text-stone-600">දිනය (Vara):</span>
                  <strong>
                    {report.birth_panchanga.vara.name_si} (අධිපති:{" "}
                    {report.birth_panchanga.vara.lord_si})
                  </strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-stone-600">තිථිය (Tithi):</span>
                  <strong>{report.birth_panchanga.tithi.full_name_si}</strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-stone-600">යෝගය (Yoga):</span>
                  <strong>{report.birth_panchanga.yoga.name_si}</strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-stone-600">කරණය (Karana):</span>
                  <strong>{report.birth_panchanga.karana.name_si}</strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-stone-600">සූර්යෝදය / සූර්යාස්තය:</span>
                  <strong className="font-mono">
                    {report.birth_panchanga.sunrise_time} /{" "}
                    {report.birth_panchanga.sunset_time}
                  </strong>
                </div>
              </div>
            </section>

            {/* Lagna & Navamsa Vector SVG Charts Side-by-Side */}
            <section className="grid grid-cols-1 md:grid-cols-2 gap-5 print-avoid-break">
              <KendaraChart
                titleSi="ලග්න කේන්දරය (D1)"
                subtitleEn={report.horoscope.lagna.rashi_en}
                lagnaMarkerSi="ල"
                houses={report.horoscope.lagna_chart}
                centerLabelSi="ලග්න"
              />
              <KendaraChart
                titleSi="නවාංශක කේන්දරය (D9)"
                subtitleEn={report.horoscope.lagna.navamsa_rashi_en}
                lagnaMarkerSi="න.ල"
                houses={report.horoscope.navamsa_chart}
                centerLabelSi="නවාංශක"
              />
            </section>

            {/* Page 2: Planetary Table & Vimshottari Dasha Summary */}
            <div className="print-break-before space-y-6">
              <div className="print-avoid-break">
                <PlanetaryTable
                  lagna={report.horoscope.lagna}
                  planets={report.horoscope.planets}
                />
              </div>

              {/* Vimshottari Maha Dasha Table */}
              <section className="border border-amber-200 rounded-2xl overflow-hidden print-avoid-break">
                <div className="px-5 py-3.5 bg-amber-50/80 border-b border-amber-200 flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h3 className="text-base font-bold text-amber-950">
                      විංශෝත්තරී මහා දශා සටහන (Vimshottari Maha Dasha)
                    </h3>
                    <p className="text-xs text-amber-900">
                      ගර්භ ශේෂය: <strong>{report.dasha.balance_at_birth.formatted_si}</strong>
                    </p>
                  </div>
                  {report.dasha.current_dasha && (
                    <span className="text-xs px-3 py-1 rounded-full bg-white border border-amber-300 text-red-950 font-semibold">
                      වර්තමාන: {report.dasha.current_dasha.maha_lord_si} –{" "}
                      {report.dasha.current_dasha.antar_lord_si} –{" "}
                      {report.dasha.current_dasha.pratyantar_lord_si}
                    </span>
                  )}
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 p-4">
                  {report.dasha.maha_dashas.map((m, idx) => (
                    <div
                      key={idx}
                      className={`rounded-xl border px-3.5 py-2.5 text-xs ${
                        m.is_current
                          ? "bg-amber-50 border-amber-400 font-semibold"
                          : "bg-white border-amber-100"
                      }`}
                    >
                      <div className="flex items-center justify-between text-amber-950 font-bold">
                        <span>
                          {m.lord_si} ({m.years} ව.)
                        </span>
                        {m.is_current && (
                          <span className="text-[10px] text-red-800">වර්තමාන</span>
                        )}
                      </div>
                      <div className="font-mono text-[11px] text-stone-600 mt-1">
                        {m.start_date} – {m.end_date}
                      </div>
                    </div>
                  ))}
                </div>
              </section>
            </div>

            {/* Page 3: Appended Simple Sinhala Life Predictions, Apala & Remedies Summary */}
            {prediction && (
              <div className="print-break-before pt-2">
                <SimplePredictionsPanel
                  summary={prediction}
                  showPdfButton={false}
                />
              </div>
            )}

            <footer className="text-center text-[11px] text-stone-500 border-t border-amber-100 pt-3 flex items-center justify-between">
              <span>ලංකා නැකැත් සහ කේන්දර — Swiss Ephemeris (Lahiri Sidereal)</span>
              <button
                type="button"
                onClick={handlePrintPdf}
                className="no-print inline-flex items-center gap-1 text-amber-800 hover:text-amber-950 font-semibold cursor-pointer"
              >
                <Printer className="w-3.5 h-3.5" />
                මුද්‍රණය කරන්න
              </button>
            </footer>
          </article>
        )}
      </main>
    </div>
  );
}
