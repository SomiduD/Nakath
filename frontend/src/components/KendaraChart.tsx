"use client";

import React, { useState } from "react";
import type { HouseChartCell } from "@/types/astrology";

interface KendaraChartProps {
  titleSi: string;
  subtitleEn: string;
  lagnaMarkerSi: string; // "ල" for Lagna, "න.ල" for Navamsa
  houses: HouseChartCell[];
  centerLabelSi: string;
}

/**
 * Coordinates for the 12 houses of the traditional Sri Lankan square-diamond Kendara chart
 * (viewBox 0 0 400 400, counter-clockwise starting from House 1 at top-center diamond).
 */
const HOUSE_COORDS: Record<
  number,
  {
    cx: number;
    cy: number;
    rashiX: number;
    rashiY: number;
    polygon: string;
  }
> = {
  1: {
    cx: 200,
    cy: 112,
    rashiX: 200,
    rashiY: 36,
    polygon: "200,10 105,105 200,200 295,105",
  },
  2: {
    cx: 105,
    cy: 52,
    rashiX: 34,
    rashiY: 28,
    polygon: "10,10 200,10 105,105",
  },
  3: {
    cx: 54,
    cy: 108,
    rashiX: 25,
    rashiY: 50,
    polygon: "10,10 105,105 10,200",
  },
  4: {
    cx: 105,
    cy: 202,
    rashiX: 32,
    rashiY: 204,
    polygon: "105,105 10,200 105,295 200,200",
  },
  5: {
    cx: 54,
    cy: 294,
    rashiX: 25,
    rashiY: 358,
    polygon: "10,200 105,295 10,390",
  },
  6: {
    cx: 105,
    cy: 348,
    rashiX: 34,
    rashiY: 380,
    polygon: "10,390 105,295 200,390",
  },
  7: {
    cx: 200,
    cy: 292,
    rashiX: 200,
    rashiY: 374,
    polygon: "200,200 105,295 200,390 295,295",
  },
  8: {
    cx: 295,
    cy: 348,
    rashiX: 366,
    rashiY: 380,
    polygon: "200,390 295,295 390,390",
  },
  9: {
    cx: 346,
    cy: 294,
    rashiX: 375,
    rashiY: 358,
    polygon: "390,200 295,295 390,390",
  },
  10: {
    cx: 295,
    cy: 202,
    rashiX: 368,
    rashiY: 204,
    polygon: "200,200 295,105 390,200 295,295",
  },
  11: {
    cx: 346,
    cy: 108,
    rashiX: 375,
    rashiY: 50,
    polygon: "390,10 295,105 390,200",
  },
  12: {
    cx: 295,
    cy: 52,
    rashiX: 366,
    rashiY: 28,
    polygon: "200,10 390,10 295,105",
  },
};

export default function KendaraChart({
  titleSi,
  subtitleEn,
  lagnaMarkerSi,
  houses,
  centerLabelSi,
}: KendaraChartProps) {
  const [hoveredHouse, setHoveredHouse] = useState<HouseChartCell | null>(null);

  const renderHouseTokens = (cell: HouseChartCell) => {
    const tokens: { text: string; isLagna?: boolean; isRetro?: boolean }[] = [];
    if (cell.house === 1) {
      tokens.push({ text: lagnaMarkerSi, isLagna: true });
    }
    for (const p of cell.planets) {
      tokens.push({
        text: p.is_retrograde ? `${p.abbr_si}(ව)` : p.abbr_si,
        isRetro: p.is_retrograde,
      });
    }

    if (tokens.length === 0) return null;

    // Split tokens cleanly into rows of max 3 items so text never overflows triangles
    const rows: (typeof tokens)[] = [];
    const maxPerRow = [1, 4, 7, 10].includes(cell.house) ? 3 : 2;
    for (let i = 0; i < tokens.length; i += maxPerRow) {
      rows.push(tokens.slice(i, i + maxPerRow));
    }

    const { cx, cy } = HOUSE_COORDS[cell.house];
    const lineHeight = 18;
    const startY = cy - ((rows.length - 1) * lineHeight) / 2;

    return rows.map((row, rowIdx) => (
      <text
        key={rowIdx}
        x={cx}
        y={startY + rowIdx * lineHeight}
        textAnchor="middle"
        dominantBaseline="middle"
        className="select-none pointer-events-none"
        fontSize={tokens.length > 4 ? "12.5" : "14.5"}
        fontWeight="600"
      >
        {row.map((tok, i) => (
          <tspan
            key={i}
            fill={tok.isLagna ? "#991b1b" : tok.isRetro ? "#9a3412" : "#1c1917"}
            dx={i === 0 ? 0 : 6}
          >
            {tok.text}
          </tspan>
        ))}
      </text>
    ));
  };

  return (
    <div className="bg-white/95 border border-amber-200/90 rounded-2xl shadow-sm p-4 sm:p-5 flex flex-col items-center">
      <div className="w-full flex items-baseline justify-between mb-3 border-b border-amber-100 pb-2">
        <div>
          <h3 className="text-lg font-bold text-amber-950">{titleSi}</h3>
          <p className="text-xs text-amber-800/75">{subtitleEn}</p>
        </div>
        <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-amber-50 text-amber-900 border border-amber-200">
          කොටු 12 සටහන
        </span>
      </div>

      <div className="w-full max-w-[380px] aspect-square relative">
        <svg
          viewBox="0 0 400 400"
          className="w-full h-full drop-shadow-xs"
          role="img"
          aria-label={titleSi}
        >
          {/* Traditional Palm-Leaf / Parchment Background */}
          <rect
            x="6"
            y="6"
            width="388"
            height="388"
            rx="4"
            fill="#fffdf6"
            stroke="#854d0e"
            strokeWidth="2.5"
          />
          <rect
            x="10"
            y="10"
            width="380"
            height="380"
            fill="#fffcf2"
            stroke="#991b1b"
            strokeWidth="1.8"
          />

          {/* Interactive 12-house polygons */}
          {houses.map((cell) => {
            const coords = HOUSE_COORDS[cell.house];
            const isHovered = hoveredHouse?.house === cell.house;
            const isLagna = cell.house === 1;
            return (
              <g
                key={cell.house}
                onMouseEnter={() => setHoveredHouse(cell)}
                onMouseLeave={() => setHoveredHouse(null)}
                className="cursor-pointer"
              >
                <polygon
                  points={coords.polygon}
                  fill={
                    isHovered
                      ? "#fef3c7"
                      : isLagna
                      ? "#fff7ed"
                      : "transparent"
                  }
                  stroke="#991b1b"
                  strokeWidth="1.4"
                  className="transition-colors duration-150"
                />

                {/* Rashi Number Indicator (1-12) */}
                <text
                  x={coords.rashiX}
                  y={coords.rashiY}
                  textAnchor="middle"
                  dominantBaseline="middle"
                  fontSize="10.5"
                  fontWeight="600"
                  fill="#b45309"
                  className="select-none pointer-events-none"
                >
                  {cell.rashi_id}
                </text>

                {/* Planets & Lagna marker */}
                {renderHouseTokens(cell)}
              </g>
            );
          })}

          {/* Subtle Center Emblem */}
          <circle
            cx="200"
            cy="200"
            r="22"
            fill="#fffdf6"
            stroke="#b45309"
            strokeWidth="1.2"
          />
          <text
            x="200"
            y="200"
            textAnchor="middle"
            dominantBaseline="middle"
            fontSize="10.5"
            fontWeight="700"
            fill="#991b1b"
            className="select-none pointer-events-none"
          >
            {centerLabelSi}
          </text>
        </svg>
      </div>

      {/* Interactive House Inspector Footer */}
      <div className="w-full mt-3 min-h-[44px] rounded-xl bg-amber-50/70 border border-amber-200/70 px-3 py-2 text-xs text-amber-950 flex items-center justify-between">
        {hoveredHouse ? (
          <>
            <span className="font-semibold">
              {hoveredHouse.house} වන භාවය — {hoveredHouse.rashi_si} රාශිය (
              {hoveredHouse.rashi_en.split(" ")[0]})
            </span>
            <span className="text-amber-800">
              {hoveredHouse.planets.length > 0
                ? hoveredHouse.planets
                    .map((p) =>
                      p.is_retrograde ? `${p.name_si} (වක්‍ර)` : p.name_si
                    )
                    .join(", ")
                : "ග්‍රහයන් නොමැත"}
            </span>
          </>
        ) : (
          <span className="text-amber-800/80">
            විස්තර බැලීමට කොටුවක් මතට මවුසය ගෙන යන්න • (ව) = වක්‍ර ග්‍රහයා
          </span>
        )}
      </div>
    </div>
  );
}
