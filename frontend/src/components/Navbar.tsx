"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Sun } from "lucide-react";

export default function Navbar() {
  const pathname = usePathname();

  const navLinkClass = (href: string) => {
    const active = pathname === href;
    return active
      ? "px-3 py-1.5 rounded-lg bg-amber-500/30 border border-amber-400/60 text-amber-50 font-semibold transition-colors"
      : "px-3 py-1.5 rounded-lg bg-white/10 hover:bg-white/15 text-amber-100/90 border border-white/15 transition-colors";
  };

  return (
    <header className="no-print bg-gradient-to-r from-red-950 via-amber-950 to-red-950 text-amber-50 border-b border-amber-700/40 shadow-md">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <Link href="/" className="flex items-center gap-3 group">
          <div className="w-10 h-10 rounded-xl bg-amber-500/20 border border-amber-400/40 flex items-center justify-center text-amber-300 group-hover:bg-amber-500/30 transition-colors">
            <Sun className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-amber-100">
              ලංකා නැකැත් සහ කේන්දර
            </h1>
            <p className="text-xs text-amber-200/80">
              ශ්‍රී ලංකා සිංහල ජ්‍යොතිෂය • Swiss Ephemeris (Lahiri Sidereal)
            </p>
          </div>
        </Link>

        <nav className="flex flex-wrap gap-1.5 text-xs">
          <Link href="/" className={navLinkClass("/")}>
            කේන්දරය (Kendara)
          </Link>
          <Link href="/panchanga" className={navLinkClass("/panchanga")}>
            පංචාංගය & නැකැත්
          </Link>
          <Link href="/dasha" className={navLinkClass("/dasha")}>
            විංශෝත්තරී දශා
          </Link>
          <Link href="/porondam" className={navLinkClass("/porondam")}>
            විසි පොරොන්දම්
          </Link>
          <Link href="/report" className={navLinkClass("/report")}>
            PDF වාර්තාව
          </Link>
        </nav>
      </div>
    </header>
  );
}
