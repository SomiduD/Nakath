"use client";

import React from "react";
import type { LagnaInfo, PlanetPosition } from "@/types/astrology";

interface PlanetaryTableProps {
  lagna: LagnaInfo;
  planets: PlanetPosition[];
}

export default function PlanetaryTable({ lagna, planets }: PlanetaryTableProps) {
  return (
    <div className="bg-white/95 border border-amber-200/90 rounded-2xl shadow-sm overflow-hidden">
      <div className="px-5 py-4 border-b border-amber-100 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="text-lg font-bold text-amber-950">
            ග්‍රහ ස්ඵුට සටහන (Planetary Longitudes)
          </h3>
          <p className="text-xs text-amber-800/75">
            ලහිරි අයනාංශය (SE_SIDM_LAHIRI) අනුව නිවැරදි නිරයන ග්‍රහ පිහිටීම්
          </p>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left border-collapse">
          <thead>
            <tr className="bg-amber-50/90 text-amber-950 border-b border-amber-200/80 text-xs uppercase tracking-wide">
              <th className="py-3 px-4 font-semibold">ග්‍රහයා</th>
              <th className="py-3 px-4 font-semibold">රාශිය</th>
              <th className="py-3 px-4 font-semibold">අංශක (DMS)</th>
              <th className="py-3 px-4 font-semibold text-center">භාවය</th>
              <th className="py-3 px-4 font-semibold">නවාංශකය (D9)</th>
              <th className="py-3 px-4 font-semibold">නැකත / පාදය</th>
              <th className="py-3 px-4 font-semibold text-center">චලනය</th>
              <th className="py-3 px-4 font-semibold text-center">තත්ත්වය</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-amber-100/90">
            {/* Lagna Row */}
            <tr className="bg-red-50/40 font-medium">
              <td className="py-3 px-4 text-red-900 font-bold">
                ලග්නය (ල)
              </td>
              <td className="py-3 px-4 text-amber-950">
                {lagna.rashi_si}{" "}
                <span className="text-xs text-amber-700/80">
                  ({lagna.rashi_id})
                </span>
              </td>
              <td className="py-3 px-4 font-mono text-xs text-amber-950">
                {lagna.dms_in_rashi.formatted}
              </td>
              <td className="py-3 px-4 text-center font-semibold text-red-900">
                1
              </td>
              <td className="py-3 px-4 text-amber-950">
                {lagna.navamsa_rashi_si}
              </td>
              <td className="py-3 px-4 text-amber-950">
                {lagna.nakshatra_si} — පාද {lagna.nakshatra_pada}
              </td>
              <td className="py-3 px-4 text-center text-xs text-amber-700">—</td>
              <td className="py-3 px-4 text-center text-xs text-red-800 font-semibold">
                උදය ලග්නය
              </td>
            </tr>

            {/* 9 Planets */}
            {planets.map((p) => (
              <tr
                key={p.key}
                className="hover:bg-amber-50/50 transition-colors"
              >
                <td className="py-3 px-4 font-semibold text-amber-950">
                  {p.name_si}{" "}
                  <span className="text-xs font-normal text-amber-700">
                    ({p.abbr_si})
                  </span>
                </td>
                <td className="py-3 px-4 text-stone-800">
                  {p.rashi_si}{" "}
                  <span className="text-xs text-stone-500">({p.rashi_id})</span>
                </td>
                <td className="py-3 px-4 font-mono text-xs text-stone-800">
                  {p.dms_in_rashi.formatted}
                </td>
                <td className="py-3 px-4 text-center font-medium text-stone-800">
                  {p.house}
                </td>
                <td className="py-3 px-4 text-stone-800">
                  {p.navamsa_rashi_si}
                </td>
                <td className="py-3 px-4 text-stone-800">
                  {p.nakshatra_si} — පාද {p.nakshatra_pada}
                </td>
                <td className="py-3 px-4 text-center">
                  {p.is_retrograde ? (
                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-orange-100 text-orange-900">
                      වක්‍ර
                    </span>
                  ) : (
                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-emerald-50 text-emerald-800">
                      සෘජු
                    </span>
                  )}
                </td>
                <td className="py-3 px-4 text-center">
                  <span
                    className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                      p.dignity === "exalted"
                        ? "bg-amber-100 text-amber-900 border border-amber-300"
                        : p.dignity === "own"
                        ? "bg-emerald-100 text-emerald-900"
                        : p.dignity === "debilitated"
                        ? "bg-red-100 text-red-900"
                        : "bg-stone-100 text-stone-700"
                    }`}
                  >
                    {p.dignity_si}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
