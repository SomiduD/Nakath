"use client";

import React, { useEffect, useState } from "react";
import { Compass, Moon, Sparkles, Star } from "lucide-react";
import BirthForm from "@/components/BirthForm";
import KendaraChart from "@/components/KendaraChart";
import Navbar from "@/components/Navbar";
import PlanetaryTable from "@/components/PlanetaryTable";
import { calculateHoroscope } from "@/lib/api";
import type { HoroscopeRequest, HoroscopeResponse } from "@/types/astrology";

export default function HomePage() {
  const [horoscope, setHoroscope] = useState<HoroscopeResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCalculate = async (req: HoroscopeRequest) => {
    setLoading(true);
    setError(null);
    try {
      const data = await calculateHoroscope(req);
      setHoroscope(data);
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
        <BirthForm onSubmit={handleCalculate} loading={loading} />

        {error && (
          <div className="rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-900">
            <strong>දෝෂයකි:</strong> {error}
          </div>
        )}

        {horoscope && (
          <div className="space-y-6">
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
        )}
      </main>

      <footer className="border-t border-amber-200/70 bg-amber-50/50 py-4 text-center text-xs text-amber-900/75">
        ලංකා නැකැත් සහ කේන්දර • Swiss Ephemeris (Lahiri Sidereal) • Phase 1 Foundation
      </footer>
    </div>
  );
}
