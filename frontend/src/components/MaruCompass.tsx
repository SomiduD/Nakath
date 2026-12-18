"use client";

import React from "react";

interface MaruCompassProps {
  maruDirectionEn: string;
  maruDirectionSi: string;
  safeDirectionSi: string;
}

const DIRECTIONS = [
  { en: "North", si: "උතුර", x: 110, y: 24, angle: 0 },
  { en: "North-East", si: "ඊසාන", x: 174, y: 48, angle: 45 },
  { en: "East", si: "නැගෙනහිර", x: 192, y: 110, angle: 90 },
  { en: "South-East", si: "ගිනිකොණ", x: 174, y: 174, angle: 135 },
  { en: "South", si: "දකුණ", x: 110, y: 198, angle: 180 },
  { en: "South-West", si: "නිරිත", x: 46, y: 174, angle: 225 },
  { en: "West", si: "බස්නාහිර", x: 28, y: 110, angle: 270 },
  { en: "North-West", si: "වයඹ", x: 46, y: 48, angle: 315 },
];

export default function MaruCompass({
  maruDirectionEn,
  maruDirectionSi,
  safeDirectionSi,
}: MaruCompassProps) {
  const activeDir =
    DIRECTIONS.find((d) => d.en === maruDirectionEn) || DIRECTIONS[0];

  return (
    <div className="flex flex-col items-center">
      <svg
        viewBox="0 0 220 220"
        className="w-44 h-44"
        role="img"
        aria-label={`මරු සිටින දිශාව: ${maruDirectionSi}`}
      >
        {/* Outer compass ring */}
        <circle
          cx="110"
          cy="110"
          r="70"
          fill="#fffdf6"
          stroke="#d97706"
          strokeWidth="1.5"
        />
        <circle
          cx="110"
          cy="110"
          r="52"
          fill="none"
          stroke="#fde68a"
          strokeWidth="1"
          strokeDasharray="3 3"
        />

        {/* Crosshairs */}
        <line x1="110" y1="42" x2="110" y2="178" stroke="#fcd34d" strokeWidth="1" />
        <line x1="42" y1="110" x2="178" y2="110" stroke="#fcd34d" strokeWidth="1" />
        <line x1="62" y1="62" x2="158" y2="158" stroke="#fef3c7" strokeWidth="1" />
        <line x1="158" y1="62" x2="62" y2="158" stroke="#fef3c7" strokeWidth="1" />

        {/* Pointer arrow toward Maru direction */}
        <g transform={`rotate(${activeDir.angle} 110 110)`}>
          <polygon points="110,48 103,110 117,110" fill="#dc2626" opacity="0.88" />
          <polygon points="110,162 105,110 115,110" fill="#059669" opacity="0.55" />
        </g>

        <circle cx="110" cy="110" r="8" fill="#7c2d12" />

        {/* 8 Sinhala Direction Labels */}
        {DIRECTIONS.map((d) => {
          const isMaru = d.en === maruDirectionEn;
          return (
            <text
              key={d.en}
              x={d.x}
              y={d.y}
              textAnchor="middle"
              dominantBaseline="middle"
              fontSize={isMaru ? "11.5" : "9.5"}
              fontWeight={isMaru ? "700" : "500"}
              fill={isMaru ? "#b91c1c" : "#78350f"}
            >
              {d.si}
            </text>
          );
        })}
      </svg>
      <div className="text-center mt-1 space-y-0.5">
        <div className="text-sm font-bold text-red-800">
          මරු සිටින දිශාව: {maruDirectionSi}
        </div>
        <div className="text-xs text-emerald-800">
          සුභ දිශාව: {safeDirectionSi}
        </div>
      </div>
    </div>
  );
}
