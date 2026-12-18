"use client";

import React, { useEffect, useState } from "react";
import { Calendar, Clock, MapPin, Sparkles } from "lucide-react";
import { fetchCities, fetchHistoricalTimezone } from "@/lib/api";
import type {
  HoroscopeRequest,
  SriLankaCity,
  TimezoneMeta,
} from "@/types/astrology";

interface BirthFormProps {
  onSubmit: (req: HoroscopeRequest) => void;
  loading: boolean;
}

export default function BirthForm({ onSubmit, loading }: BirthFormProps) {
  const [name, setName] = useState("නිමල් පෙරේරා");
  const [dateStr, setDateStr] = useState("1996-07-15");
  const [timeStr, setTimeStr] = useState("08:30");
  const [cityId, setCityId] = useState("colombo");
  const [nodeType, setNodeType] = useState<"true" | "mean">("true");
  const [cities, setCities] = useState<SriLankaCity[]>([]);
  const [cityQuery, setCityQuery] = useState("");
  const [tzPreview, setTzPreview] = useState<TimezoneMeta | null>(null);

  useEffect(() => {
    fetchCities()
      .then(setCities)
      .catch(() => {
        // Fallback minimal list if backend hasn't started yet
        setCities([
          {
            id: "colombo",
            name_en: "Colombo",
            name_si: "කොළඹ",
            district_en: "Colombo",
            district_si: "කොළඹ",
            province_en: "Western",
            latitude: 6.9271,
            longitude: 79.8612,
            elevation_m: 7,
          },
        ]);
      });
  }, []);

  // Automatically preview exact historical Sri Lankan timezone (1940-2006+)
  useEffect(() => {
    const [y, m, d] = dateStr.split("-").map(Number);
    const [hh, mm] = timeStr.split(":").map(Number);
    if (!y || !m || !d || Number.isNaN(hh) || Number.isNaN(mm)) return;

    const timer = setTimeout(() => {
      fetchHistoricalTimezone({ year: y, month: m, day: d, hour: hh, minute: mm })
        .then(setTzPreview)
        .catch(() => setTzPreview(null));
    }, 150);

    return () => clearTimeout(timer);
  }, [dateStr, timeStr]);

  const filteredCities = cityQuery.trim()
    ? cities.filter(
        (c) =>
          c.name_en.toLowerCase().includes(cityQuery.toLowerCase()) ||
          c.name_si.includes(cityQuery) ||
          c.district_si.includes(cityQuery)
      )
    : cities;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const [year, month, day] = dateStr.split("-").map(Number);
    const [hour, minute] = timeStr.split(":").map(Number);
    onSubmit({
      name: name.trim() || undefined,
      year,
      month,
      day,
      hour,
      minute,
      second: 0,
      city_id: cityId,
      node_type: nodeType,
    });
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="bg-white/95 border border-amber-200/90 rounded-2xl shadow-sm p-5 sm:p-6 space-y-5"
    >
      <div className="border-b border-amber-100 pb-3">
        <h2 className="text-lg font-bold text-amber-950 flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-amber-600" />
          උපන් තොරතුරු ඇතුළත් කරන්න
        </h2>
        <p className="text-xs text-amber-800/75 mt-0.5">
          1940–2006 ශ්‍රී ලංකා ඓතිහාසික වේලා වෙනස්කම් ස්වයංක්‍රීයව ගණනය වේ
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
            placeholder="උදා: නිමල් පෙරේරා"
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3.5 py-2.5 text-sm text-stone-900 focus:outline-none focus:ring-2 focus:ring-amber-500/40 focus:border-amber-500"
          />
        </div>

        {/* Date */}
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
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3.5 py-2.5 text-sm text-stone-900 focus:outline-none focus:ring-2 focus:ring-amber-500/40 focus:border-amber-500"
          />
        </div>

        {/* Time */}
        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1.5 flex items-center gap-1">
            <Clock className="w-3.5 h-3.5 text-amber-700" />
            උපන් වේලාව (දේශීය වේලාව)
          </label>
          <input
            type="time"
            required
            value={timeStr}
            onChange={(e) => setTimeStr(e.target.value)}
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3.5 py-2.5 text-sm text-stone-900 focus:outline-none focus:ring-2 focus:ring-amber-500/40 focus:border-amber-500"
          />
        </div>

        {/* City */}
        <div>
          <label className="block text-xs font-semibold text-amber-950 mb-1.5 flex items-center gap-1">
            <MapPin className="w-3.5 h-3.5 text-amber-700" />
            උපන් නගරය (ශ්‍රී ලංකාව)
          </label>
          <select
            value={cityId}
            onChange={(e) => setCityId(e.target.value)}
            className="w-full rounded-xl border border-amber-200 bg-amber-50/30 px-3.5 py-2.5 text-sm text-stone-900 focus:outline-none focus:ring-2 focus:ring-amber-500/40 focus:border-amber-500"
          >
            {filteredCities.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name_si} ({c.name_en}) — {c.district_si}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Historical Timezone Live Banner + Node Type + Submit */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pt-2 border-t border-amber-100">
        <div className="flex flex-wrap items-center gap-3">
          {tzPreview && (
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-950">
              <span className="font-bold text-red-900">
                UTC{tzPreview.offset_str}
              </span>
              <span className="text-amber-800">{tzPreview.period_si}</span>
            </div>
          )}

          <div className="inline-flex items-center gap-2 text-xs text-stone-700">
            <span className="font-medium">රාහු/කේතු:</span>
            <button
              type="button"
              onClick={() => setNodeType("true")}
              className={`px-2.5 py-1 rounded-lg border transition-colors ${
                nodeType === "true"
                  ? "bg-amber-900 text-white border-amber-900"
                  : "bg-white text-stone-700 border-amber-200 hover:bg-amber-50"
              }`}
            >
              සත්‍ය (True Node)
            </button>
            <button
              type="button"
              onClick={() => setNodeType("mean")}
              className={`px-2.5 py-1 rounded-lg border transition-colors ${
                nodeType === "mean"
                  ? "bg-amber-900 text-white border-amber-900"
                  : "bg-white text-stone-700 border-amber-200 hover:bg-amber-50"
              }`}
            >
              මධ්‍යන්‍ය (Mean)
            </button>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-xl bg-gradient-to-r from-red-900 to-amber-800 hover:from-red-800 hover:to-amber-700 text-white font-semibold text-sm shadow-sm transition-all disabled:opacity-60 cursor-pointer"
        >
          <Sparkles className="w-4 h-4" />
          {loading ? "ගණනය වෙමින් පවතී..." : "කේන්දරය සකසන්න"}
        </button>
      </div>
    </form>
  );
}
