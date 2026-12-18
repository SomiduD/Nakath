"use client";

import React, { useState } from "react";
import {
  Activity,
  AlertTriangle,
  Briefcase,
  Calendar,
  CheckCircle2,
  CheckSquare,
  Download,
  Flame,
  Heart,
  ShieldAlert,
  Sparkles,
  Square,
  Wallet,
} from "lucide-react";
import type {
  LifeAreaGuidance,
  PredictionSummaryResponse,
  StatusLevel,
} from "@/types/predictions";

interface SimplePredictionsPanelProps {
  summary: PredictionSummaryResponse;
  onDownloadPdf?: () => void;
  showPdfButton?: boolean;
}

function statusColors(status: StatusLevel) {
  if (status === "favorable") {
    return {
      cardBg: "bg-gradient-to-br from-emerald-50 to-teal-50/50 border-emerald-200",
      badge: "bg-emerald-100 text-emerald-900 border border-emerald-300",
      dot: "bg-emerald-500",
      border: "border-emerald-200",
    };
  }
  if (status === "challenging") {
    return {
      cardBg: "bg-gradient-to-br from-red-50 to-orange-50/70 border-red-200",
      badge: "bg-red-100 text-red-900 border border-red-300",
      dot: "bg-red-500",
      border: "border-red-200",
    };
  }
  return {
    cardBg: "bg-gradient-to-br from-amber-50 to-yellow-50/50 border-amber-200",
    badge: "bg-amber-100 text-amber-950 border border-amber-300",
    dot: "bg-amber-500",
    border: "border-amber-200",
  };
}

function lifeAreaIcon(key: LifeAreaGuidance["key"]) {
  switch (key) {
    case "career":
      return <Briefcase className="w-5 h-5 text-amber-800" />;
    case "finance":
      return <Wallet className="w-5 h-5 text-emerald-800" />;
    case "family":
      return <Heart className="w-5 h-5 text-rose-700" />;
    case "health":
      return <Activity className="w-5 h-5 text-sky-800" />;
  }
}

export default function SimplePredictionsPanel({
  summary,
  onDownloadPdf,
  showPdfButton = true,
}: SimplePredictionsPanelProps) {
  const [checkedItems, setCheckedItems] = useState<Record<string, boolean>>({});
  const overallStyle = statusColors(summary.overall_status);

  const toggleCheck = (key: string) => {
    setCheckedItems((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  return (
    <div className="space-y-6">
      {/* 1. Executive Summary Card */}
      <section
        className={`rounded-2xl border p-5 sm:p-6 shadow-xs print-avoid-break ${overallStyle.cardBg}`}
      >
        <div className="flex flex-wrap items-start justify-between gap-4 border-b border-black/10 pb-4">
          <div className="space-y-1.5">
            <div className="text-xs font-semibold text-stone-600 flex items-center gap-1.5">
              <Sparkles className="w-4 h-4 text-amber-600" />
              සරල පලාපල සාරාංශය ({summary.reference_date})
            </div>
            <h2 className="text-xl sm:text-2xl font-bold text-stone-900">
              ඔබේ වර්තමාන කාලය කෙසේද?
            </h2>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <span
              className={`inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-sm font-bold ${overallStyle.badge}`}
            >
              <span className={`w-2.5 h-2.5 rounded-full ${overallStyle.dot}`} />
              {summary.overall_status_si}
            </span>

            {showPdfButton && onDownloadPdf && (
              <button
                type="button"
                onClick={onDownloadPdf}
                className="no-print inline-flex items-center gap-1.5 px-4 py-1.5 rounded-xl bg-red-900 hover:bg-red-800 text-white text-xs font-semibold shadow-2xs cursor-pointer transition-colors"
              >
                <Download className="w-3.5 h-3.5" />
                PDF ලෙස බාගත කරන්න
              </button>
            )}
          </div>
        </div>

        <p className="mt-4 text-sm sm:text-base text-stone-800 leading-relaxed">
          {summary.executive_summary_si}
        </p>

        {/* Active Dasha & Major Gochara Pills */}
        <div className="mt-4 pt-4 border-t border-black/10 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-2.5 text-xs">
          <div className="bg-white/85 rounded-xl px-3 py-2 border border-amber-200/80">
            <div className="text-stone-500 text-[11px]">වර්තමාන දශාව</div>
            <div className="font-bold text-amber-950 mt-0.5">
              {summary.current_dasha_label_si}
            </div>
            <div className="font-mono text-[10px] text-stone-500">
              {summary.current_antar_period}
            </div>
          </div>

          {summary.gochara_highlights.map((g) => {
            const gs = statusColors(g.status);
            return (
              <div
                key={g.planet_key}
                className="bg-white/85 rounded-xl px-3 py-2 border border-amber-200/70"
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-stone-900">{g.planet_si}</span>
                  <span className={`w-2 h-2 rounded-full ${gs.dot}`} />
                </div>
                <div className="text-[11px] text-stone-600 mt-0.5">
                  {g.transit_rashi_si} රාශියේ ({g.house_from_moon} වැන්න)
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* 2. Detected Apala Alerts (Exact Dates) */}
      {summary.detected_apalas.length > 0 && (
        <section className="bg-white/95 border border-red-200/90 rounded-2xl p-5 shadow-xs space-y-3 print-avoid-break">
          <h3 className="text-base font-bold text-red-950 flex items-center gap-2">
            <ShieldAlert className="w-5 h-5 text-red-700" />
            හඳුනාගත් අපල තත්ත්වයන් සහ කාල සීමාවන්
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {summary.detected_apalas.map((apala) => (
              <div
                key={apala.code}
                className="rounded-xl bg-red-50/60 border border-red-200/80 p-4 space-y-1.5"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-bold text-sm text-red-950">
                    {apala.title_si}
                  </span>
                  <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-red-100 text-red-900">
                    {apala.severity_si}
                  </span>
                </div>
                <div className="text-xs font-mono text-red-900/90 flex items-center gap-1.5">
                  <Calendar className="w-3.5 h-3.5" />
                  {apala.start_date} සිට {apala.end_date} දක්වා
                </div>
                <p className="text-xs text-stone-700 leading-relaxed pt-1">
                  {apala.simple_explanation_si}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* 3. Good vs. Apala 12-Month Visual Timeline */}
      <section className="bg-white/95 border border-amber-200/90 rounded-2xl p-5 shadow-xs space-y-4 print-avoid-break">
        <div>
          <h3 className="text-lg font-bold text-amber-950 flex items-center gap-2">
            <Calendar className="w-5 h-5 text-amber-700" />
            ඉදිරි මාස 12 — සුබ සහ අපල කාල සටහන (Good vs. Apala Timeline)
          </h3>
          <p className="text-xs text-stone-600 mt-0.5">
            ඉදිරි වසර තුළ ඔබට සුබ කාල සහ ප්‍රවේශම් විය යුතු කාල සරලව හඳුනාගන්න
          </p>
        </div>

        <div className="relative pl-6 space-y-4 before:content-[''] before:absolute before:left-2.5 before:top-2 before:bottom-2 before:w-0.5 before:bg-amber-200">
          {summary.timeline.map((item, idx) => {
            const st = statusColors(item.status);
            return (
              <div key={idx} className="relative">
                <span
                  className={`absolute -left-[21px] top-4 w-3.5 h-3.5 rounded-full ring-4 ring-white ${st.dot}`}
                />
                <div
                  className={`rounded-xl border p-4 bg-white ${st.border} space-y-1.5`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="font-mono text-xs font-bold text-stone-800">
                      {item.start_date} — {item.end_date}
                    </div>
                    <span
                      className={`text-xs font-semibold px-2.5 py-0.5 rounded-full ${st.badge}`}
                    >
                      {item.status_si}
                    </span>
                  </div>
                  <div className="text-sm font-bold text-amber-950">
                    {item.label_si}
                  </div>
                  <p className="text-xs text-stone-700">{item.reason_si}</p>
                  <p className="text-xs text-amber-900 bg-amber-50/70 rounded-lg px-2.5 py-1.5 mt-1">
                    <strong>උපදෙස:</strong> {item.advice_si}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* 4. Four Life-Area Cards */}
      <section className="space-y-3 print-avoid-break">
        <h3 className="text-lg font-bold text-amber-950">
          ජීවිතයේ ප්‍රධාන අංශ 4 පිළිබඳ සරල විස්තරය
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {summary.life_areas.map((area) => {
            const st = statusColors(area.status);
            return (
              <div
                key={area.key}
                className="bg-white/95 border border-amber-200/90 rounded-2xl p-5 shadow-xs space-y-3"
              >
                <div className="flex items-center justify-between border-b border-amber-100 pb-2.5">
                  <div className="flex items-center gap-2 font-bold text-amber-950">
                    {lifeAreaIcon(area.key)}
                    {area.title_si}
                  </div>
                  <span
                    className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full ${st.badge}`}
                  >
                    {area.status_si}
                  </span>
                </div>

                <div className="space-y-2 text-xs">
                  <div>
                    <div className="font-semibold text-emerald-900 mb-1 flex items-center gap-1">
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      බලාපොරොත්තු විය හැකි දේ:
                    </div>
                    <ul className="list-disc pl-5 space-y-1 text-stone-700">
                      {area.what_to_expect_si.map((pt, i) => (
                        <li key={i}>{pt}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="pt-1">
                    <div className="font-semibold text-red-900 mb-1 flex items-center gap-1">
                      <AlertTriangle className="w-3.5 h-3.5" />
                      ප්‍රවේශම් විය යුතු / වළකින්න:
                    </div>
                    <ul className="list-disc pl-5 space-y-1 text-stone-700">
                      {area.what_to_avoid_si.map((pt, i) => (
                        <li key={i}>{pt}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* 5. Remedies & Bodhi Pooja Action Box */}
      <section className="bg-gradient-to-br from-amber-50/90 to-white border-2 border-amber-300/80 rounded-2xl p-5 sm:p-6 shadow-xs space-y-5 print-avoid-break">
        <div className="border-b border-amber-200 pb-3">
          <h3 className="text-lg font-bold text-amber-950 flex items-center gap-2">
            <Flame className="w-5 h-5 text-amber-600" />
            කළ යුතු පිළියම් සහ බෝධි පූජා (ශාන්තිකර්ම සහ උපදෙස්)
          </h3>
          <p className="text-xs text-amber-900/80 mt-0.5">
            ඔබේ වර්තමාන ග්‍රහ තත්ත්වයට අනුව නිර්දේශිත සරල බෞද්ධ වතාවත්, පිරිත් සහ දෛනික උපදෙස්
          </p>
        </div>

        {summary.remedies.map((rem, rIdx) => (
          <div
            key={rIdx}
            className="bg-white rounded-2xl border border-amber-200 p-4 sm:p-5 space-y-4"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-amber-100 pb-2.5">
              <h4 className="font-bold text-red-950 text-base">
                {rem.apala_title_si}
              </h4>
              <span className="text-xs px-2.5 py-1 rounded-full bg-amber-100 text-amber-950 font-semibold">
                දින {rem.bodhi_pooja.recommended_days_count} ක බෝධි පූජාව •{" "}
                {rem.bodhi_pooja.best_weekday_si}
              </span>
            </div>

            {/* Bodhi Pooja Quick Specs */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              <div className="rounded-xl bg-amber-50/70 border border-amber-200/70 p-3">
                <div className="text-amber-900 font-semibold">
                  සුදුසු මල් සහ වර්ණ:
                </div>
                <div className="text-stone-800 mt-0.5">
                  {rem.bodhi_pooja.flowers_and_colors_si}
                </div>
              </div>
              <div className="rounded-xl bg-amber-50/70 border border-amber-200/70 p-3">
                <div className="text-amber-900 font-semibold">
                  පහන් දැල්වීම:
                </div>
                <div className="text-stone-800 mt-0.5">
                  {rem.bodhi_pooja.oil_lamp_si}
                </div>
              </div>
            </div>

            {/* Interactive Checklist of Bodhi Pooja Steps */}
            <div className="space-y-2">
              <div className="text-xs font-bold text-amber-950">
                බෝධි පූජා පියවර (Checklist):
              </div>
              <div className="space-y-1.5">
                {rem.bodhi_pooja.steps_si.map((step, sIdx) => {
                  const key = `${rIdx}-step-${sIdx}`;
                  const checked = !!checkedItems[key];
                  return (
                    <button
                      key={key}
                      type="button"
                      onClick={() => toggleCheck(key)}
                      className={`w-full text-left flex items-start gap-2.5 p-2 rounded-lg border text-xs transition-colors cursor-pointer ${
                        checked
                          ? "bg-emerald-50/70 border-emerald-200 text-emerald-950 line-through"
                          : "bg-amber-50/20 border-amber-100 text-stone-800 hover:bg-amber-50/60"
                      }`}
                    >
                      {checked ? (
                        <CheckSquare className="w-4 h-4 text-emerald-700 shrink-0 mt-0.5" />
                      ) : (
                        <Square className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
                      )}
                      <span>{step}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Pirith, Meritorious Deeds & Daily Advice */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs pt-1">
              <div className="rounded-xl bg-amber-50/40 border border-amber-100 p-3 space-y-1.5">
                <div className="font-bold text-amber-950">
                  ශ්‍රවණය / සජ්ඣායනා කළ යුතු පිරිත්
                </div>
                <ul className="list-disc pl-4 space-y-1 text-stone-700">
                  {rem.pirith_si.map((p, i) => (
                    <li key={i}>{p}</li>
                  ))}
                </ul>
              </div>

              <div className="rounded-xl bg-emerald-50/40 border border-emerald-100 p-3 space-y-1.5">
                <div className="font-bold text-emerald-950">
                  කළ හැකි පින්කම් (දාන / උපකාර)
                </div>
                <ul className="list-disc pl-4 space-y-1 text-stone-700">
                  {rem.meritorious_deeds_si.map((d, i) => (
                    <li key={i}>{d}</li>
                  ))}
                </ul>
              </div>

              <div className="rounded-xl bg-stone-50 border border-stone-200/80 p-3 space-y-1.5">
                <div className="font-bold text-stone-900">
                  දෛනික ජීවිතයට සරල උපදෙස්
                </div>
                <ul className="list-disc pl-4 space-y-1 text-stone-700">
                  {rem.daily_advice_si.map((a, i) => (
                    <li key={i}>{a}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
