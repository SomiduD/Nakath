"use client";

import React, { useEffect, useState } from "react";
import {
  Building2,
  Calendar,
  Clock,
  Crosshair,
  MapPin,
  Sparkles,
} from "lucide-react";
import {
  fetchCities,
  fetchHistoricalTimezone,
  fetchHospitals,
} from "@/lib/api";
import type {
  HoroscopeRequest,
  SriLankaCity,
  SriLankaHospital,
  TimezoneMeta,
} from "@/types/astrology";

interface BirthFormProps {
  onSubmit: (req: HoroscopeRequest) => void;
  loading: boolean;
}

type PlaceMode = "hospital" | "city" | "coordinates";

export default function BirthForm({ onSubmit, loading }: BirthFormProps) {
  const [name, setName] = useState("නිමල් පෙරේරා");
  const [dateStr, setDateStr] = useState("1996-07-15");
  const [timeStr, setTimeStr] = useState("08:30");
  const [nodeType, setNodeType] = useState<"true" | "mean">("true");

  // 3-mode Birth Place state
  const [placeMode, setPlaceMode] = useState<PlaceMode>("hospital");
  const [cities, setCities] = useState<SriLankaCity[]>([]);
  const [hospitals, setHospitals] = useState<SriLankaHospital[]>([]);
  const [cityId, setCityId] = useState("colombo");
  const [hospitalId, setHospitalId] = useState("hosp-castle-street");
  const [hospitalSearch, setHospitalSearch] = useState("");

  // Custom exact coordinates state
  const [customLat, setCustomLat] = useState("6.9114");
  const [customLon, setCustomLon] = useState("79.8828");
  const [customPlaceName, setCustomPlaceName] = useState("");
  const [mapsPaste, setMapsPaste] = useState("");

  const [tzPreview, setTzPreview] = useState<TimezoneMeta | null>(null);

  useEffect(() => {
    fetchCities()
      .then(setCities)
      .catch(() => {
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

    fetchHospitals()
      .then(setHospitals)
      .catch(() => {});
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

  const filteredHospitals = hospitalSearch.trim()
    ? hospitals.filter(
        (h) =>
          h.name_en.toLowerCase().includes(hospitalSearch.toLowerCase()) ||
          h.name_si.includes(hospitalSearch) ||
          h.city_en.toLowerCase().includes(hospitalSearch.toLowerCase()) ||
          h.district_si.includes(hospitalSearch)
      )
    : hospitals;

  const selectedHospital = hospitals.find((h) => h.id === hospitalId);
  const selectedCity = cities.find((c) => c.id === cityId);

  const handleMapsPasteChange = (val: string) => {
    setMapsPaste(val);
    // Match Google Maps "lat, lon" format e.g. "6.9114, 79.8828"
    const match = val.match(/(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)/);
    if (match) {
      setCustomLat(match[1]);
      setCustomLon(match[2]);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const [year, month, day] = dateStr.split("-").map(Number);
    const [hour, minute] = timeStr.split(":").map(Number);

    if (placeMode === "hospital" && selectedHospital) {
      onSubmit({
        name: name.trim() || undefined,
        year,
        month,
        day,
        hour,
        minute,
        second: 0,
        city_id: selectedHospital.id,
        latitude: selectedHospital.latitude,
        longitude: selectedHospital.longitude,
        location_name: selectedHospital.name_si,
        node_type: nodeType,
      });
    } else if (placeMode === "coordinates") {
      const latNum = parseFloat(customLat);
      const lonNum = parseFloat(customLon);
      onSubmit({
        name: name.trim() || undefined,
        year,
        month,
        day,
        hour,
        minute,
        second: 0,
        city_id: undefined,
        latitude: Number.isFinite(latNum) ? latNum : 6.9271,
        longitude: Number.isFinite(lonNum) ? lonNum : 79.8612,
        location_name: customPlaceName.trim() || undefined,
        node_type: nodeType,
      });
    } else {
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
    }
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
          1940–2006 ශ්‍රී ලංකා ඓතිහාසික වේලා වෙනස්කම් සහ රෝහල් / GPS ඛණ්ඩාංක නිවැරදිව ගණනය වේ
        </p>
      </div>

      {/* Row 1: Name, Date, Time */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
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
      </div>

      {/* Row 2: Precision Birth Place Selector (Hospital / City / Exact Coordinates) */}
      <div className="rounded-xl bg-amber-50/40 border border-amber-200/80 p-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="text-xs font-bold text-amber-950 flex items-center gap-1.5">
            <MapPin className="w-4 h-4 text-red-800" />
            උපන් ස්ථානය (ඉහළ නිරවද්‍යතාව සඳහා රෝහල හෝ GPS ඛණ්ඩාංක තෝරන්න)
          </span>

          <div className="inline-flex rounded-lg bg-white p-0.5 border border-amber-200 text-xs">
            <button
              type="button"
              onClick={() => setPlaceMode("hospital")}
              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md font-semibold cursor-pointer transition-colors ${
                placeMode === "hospital"
                  ? "bg-red-900 text-white"
                  : "text-amber-950 hover:bg-amber-50"
              }`}
            >
              <Building2 className="w-3.5 h-3.5" />
              රෝහල
            </button>
            <button
              type="button"
              onClick={() => setPlaceMode("city")}
              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md font-semibold cursor-pointer transition-colors ${
                placeMode === "city"
                  ? "bg-red-900 text-white"
                  : "text-amber-950 hover:bg-amber-50"
              }`}
            >
              <MapPin className="w-3.5 h-3.5" />
              නගරය
            </button>
            <button
              type="button"
              onClick={() => setPlaceMode("coordinates")}
              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md font-semibold cursor-pointer transition-colors ${
                placeMode === "coordinates"
                  ? "bg-red-900 text-white"
                  : "text-amber-950 hover:bg-amber-50"
              }`}
            >
              <Crosshair className="w-3.5 h-3.5" />
              ඛණ්ඩාංක (GPS)
            </button>
          </div>
        </div>

        {/* Mode A: Sri Lankan Hospitals */}
        {placeMode === "hospital" && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3 items-end">
            <div>
              <label className="block text-[11px] font-semibold text-stone-600 mb-1">
                රෝහල සොයන්න (සිංහල / English)
              </label>
              <input
                type="text"
                value={hospitalSearch}
                onChange={(e) => setHospitalSearch(e.target.value)}
                placeholder="උදා: Castle, කාසල්, Kandy, Karapitiya..."
                className="w-full rounded-xl border border-amber-200 bg-white px-3 py-2 text-sm text-stone-900"
              />
            </div>

            <div className="md:col-span-2">
              <label className="block text-[11px] font-semibold text-stone-600 mb-1">
                ශ්‍රී ලංකා රෝහල තෝරන්න ({filteredHospitals.length})
              </label>
              <select
                value={hospitalId}
                onChange={(e) => setHospitalId(e.target.value)}
                className="w-full rounded-xl border border-amber-200 bg-white px-3 py-2 text-sm text-stone-900"
              >
                {filteredHospitals.map((h) => (
                  <option key={h.id} value={h.id}>
                    {h.name_si} — {h.name_en} ({h.latitude.toFixed(4)}°N,{" "}
                    {h.longitude.toFixed(4)}°E)
                  </option>
                ))}
              </select>
            </div>

            {selectedHospital && (
              <div className="md:col-span-3 text-[11px] text-amber-900 font-mono">
                තෝරාගත් රෝහලේ GPS ඛණ්ඩාංක: {selectedHospital.latitude.toFixed(4)}°N,{" "}
                {selectedHospital.longitude.toFixed(4)}°E ({selectedHospital.district_si} දිස්ත්‍රික්කය)
              </div>
            )}
          </div>
        )}

        {/* Mode B: Sri Lankan Cities */}
        {placeMode === "city" && (
          <div className="space-y-1.5">
            <select
              value={cityId}
              onChange={(e) => setCityId(e.target.value)}
              className="w-full rounded-xl border border-amber-200 bg-white px-3.5 py-2.5 text-sm text-stone-900"
            >
              {cities.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name_si} ({c.name_en}) — {c.district_si}
                </option>
              ))}
            </select>
            {selectedCity && (
              <div className="text-[11px] text-amber-900 font-mono">
                නගර ඛණ්ඩාංක: {selectedCity.latitude.toFixed(4)}°N,{" "}
                {selectedCity.longitude.toFixed(4)}°E
              </div>
            )}
          </div>
        )}

        {/* Mode C: Exact Coordinates + Google Maps Paste */}
        {placeMode === "coordinates" && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <div>
              <label className="block text-[11px] font-semibold text-stone-600 mb-1">
                Google Maps Paste (විකල්ප)
              </label>
              <input
                type="text"
                value={mapsPaste}
                onChange={(e) => handleMapsPasteChange(e.target.value)}
                placeholder="6.9114, 79.8828"
                className="w-full rounded-xl border border-amber-200 bg-white px-3 py-2 text-sm font-mono text-stone-900"
              />
            </div>

            <div>
              <label className="block text-[11px] font-semibold text-stone-600 mb-1">
                අක්ෂාංශ (Latitude °N)
              </label>
              <input
                type="number"
                step="0.0001"
                min="-90"
                max="90"
                required
                value={customLat}
                onChange={(e) => setCustomLat(e.target.value)}
                className="w-full rounded-xl border border-amber-200 bg-white px-3 py-2 text-sm font-mono text-stone-900"
              />
            </div>

            <div>
              <label className="block text-[11px] font-semibold text-stone-600 mb-1">
                දේශාංශ (Longitude °E)
              </label>
              <input
                type="number"
                step="0.0001"
                min="-180"
                max="180"
                required
                value={customLon}
                onChange={(e) => setCustomLon(e.target.value)}
                className="w-full rounded-xl border border-amber-200 bg-white px-3 py-2 text-sm font-mono text-stone-900"
              />
            </div>

            <div>
              <label className="block text-[11px] font-semibold text-stone-600 mb-1">
                ස්ථානයේ නම (විකල්ප)
              </label>
              <input
                type="text"
                value={customPlaceName}
                onChange={(e) => setCustomPlaceName(e.target.value)}
                placeholder="උදා: රෝහල / ගම"
                className="w-full rounded-xl border border-amber-200 bg-white px-3 py-2 text-sm text-stone-900"
              />
            </div>
          </div>
        )}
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
              className={`px-2.5 py-1 rounded-lg border transition-colors cursor-pointer ${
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
              className={`px-2.5 py-1 rounded-lg border transition-colors cursor-pointer ${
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
