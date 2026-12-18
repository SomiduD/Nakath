"""
Vimshottari Dasha Engine (120-Year Cycle) — 100% Accurate.
Computes Balance of Dasha at Birth (ගර්භ ශේෂය), Maha Dasha (මහා දශා),
Antardasha (අතුරු දශා), and Pratyantardasha (විදශා) down to exact dates.
"""

from datetime import datetime, timedelta
from typing import List, Optional, Tuple

from app.core.ephemeris import NAKSHATRA_SPAN, calculate_horoscope
from app.data.sinhala_constants import NAKSHATRAS, PLANETS
from app.models.dasha import (
    AntardashaItem,
    CurrentDashaSummary,
    DashaBalance,
    DashaRequest,
    DashaResponse,
    MahaDashaItem,
    ManualDashaRequest,
    PratyantardashaItem,
)
from app.models.horoscope import HoroscopeRequest

# Exact Vimshottari sequence & planetary durations (Sum = 120 years)
VIMSHOTTARI_ORDER: List[Tuple[str, int]] = [
    ("ketu", 7),
    ("venus", 20),
    ("sun", 6),
    ("moon", 10),
    ("mars", 7),
    ("rahu", 18),
    ("jupiter", 16),
    ("saturn", 19),
    ("mercury", 17),
]

VIMSHOTTARI_YEARS = dict(VIMSHOTTARI_ORDER)
VIMSHOTTARI_KEYS = [k for k, _ in VIMSHOTTARI_ORDER]

# Standard Gregorian solar year length used for exact calendar date mapping
DAYS_PER_YEAR = 365.2425


def _years_to_ymd(years_float: float) -> Tuple[int, int, int]:
    """Convert fractional years into (years, months, days) for Sinhala ගර්භ ශේෂය display."""
    total_days = round(years_float * DAYS_PER_YEAR)
    y = int(total_days // DAYS_PER_YEAR)
    rem_days = total_days - round(y * DAYS_PER_YEAR)
    if rem_days < 0:
        rem_days = 0
    m = int(rem_days // 30.436875)
    d = int(round(rem_days - m * 30.436875))
    if d >= 30:
        d -= 30
        m += 1
    if m >= 12:
        m -= 12
        y += 1
    return y, m, d


def _cycle_from(start_key: str) -> List[str]:
    idx = VIMSHOTTARI_KEYS.index(start_key)
    return VIMSHOTTARI_KEYS[idx:] + VIMSHOTTARI_KEYS[:idx]


def calculate_vimshottari_dasha(req: DashaRequest) -> DashaResponse:
    """
    Calculate complete 120-year Vimshottari Maha Dasha, Antardasha, and Pratyantardasha
    starting from the exact Moon longitude at birth.
    """
    horo = calculate_horoscope(
        HoroscopeRequest(
            name=req.name,
            year=req.year,
            month=req.month,
            day=req.day,
            hour=req.hour,
            minute=req.minute,
            second=req.second,
            city_id=req.city_id,
            latitude=req.latitude,
            longitude=req.longitude,
        )
    )

    moon = next(p for p in horo.planets if p.key == "moon")
    moon_lon = moon.longitude
    nak_idx = moon.nakshatra_id - 1  # 0..26
    nak_meta = NAKSHATRAS[nak_idx]
    start_lord = nak_meta["lord"]
    start_maha_years = VIMSHOTTARI_YEARS[start_lord]

    # Exact elapsed and remaining fraction of Janma Nakshatra
    deg_into_nak = moon_lon - (nak_idx * NAKSHATRA_SPAN)
    elapsed_frac = max(0.0, min(1.0, deg_into_nak / NAKSHATRA_SPAN))
    remaining_frac = 1.0 - elapsed_frac
    balance_years_float = start_maha_years * remaining_frac

    bal_y, bal_m, bal_d = _years_to_ymd(balance_years_float)
    balance_obj = DashaBalance(
        lord_key=start_lord,
        lord_en=PLANETS[start_lord]["en"],
        lord_si=PLANETS[start_lord]["si"],
        years=bal_y,
        months=bal_m,
        days=bal_d,
        total_years=round(balance_years_float, 6),
        formatted_si=f"{PLANETS[start_lord]['si']} මහා දශාවෙන් වර්ෂ {bal_y}, මාස {bal_m}, දින {bal_d}",
    )

    # Exact birth datetime (naive local calendar date/time)
    birth_dt = datetime(req.year, req.month, req.day, req.hour, req.minute, req.second)

    # Reference date for highlighting active running Dasha
    if req.reference_date:
        ref_dt = datetime.strptime(req.reference_date, "%Y-%m-%d").replace(hour=12)
    else:
        ref_dt = datetime.now()
    ref_date_str = ref_dt.strftime("%Y-%m-%d")

    # Theoretical start of the 1st (birth) Maha Dasha before birth
    elapsed_days = elapsed_frac * start_maha_years * DAYS_PER_YEAR
    cursor_dt = birth_dt - timedelta(days=elapsed_days)

    maha_list: List[MahaDashaItem] = []
    current_summary: Optional[CurrentDashaSummary] = None

    for m_idx, m_lord in enumerate(_cycle_from(start_lord)):
        m_years = VIMSHOTTARI_YEARS[m_lord]
        m_days = m_years * DAYS_PER_YEAR
        m_start_raw = cursor_dt
        m_end_raw = cursor_dt + timedelta(days=m_days)
        is_birth_dasha = m_idx == 0

        # Effective displayed start for the 1st Maha Dasha is birth_dt
        m_start_eff = max(m_start_raw, birth_dt)
        m_is_current = m_start_eff <= ref_dt < m_end_raw

        antardashas: List[AntardashaItem] = []
        a_cursor = m_start_raw

        for a_lord in _cycle_from(m_lord):
            a_years = (m_years * VIMSHOTTARI_YEARS[a_lord]) / 120.0
            a_days = a_years * DAYS_PER_YEAR
            a_start_raw = a_cursor
            a_end_raw = a_cursor + timedelta(days=a_days)

            # Skip Antardashas that finished completely before birth
            if a_end_raw > birth_dt:
                a_start_eff = max(a_start_raw, birth_dt)
                a_is_current = a_start_eff <= ref_dt < a_end_raw

                pratyantars: List[PratyantardashaItem] = []
                p_cursor = a_start_raw

                for p_lord in _cycle_from(a_lord):
                    p_years = (
                        m_years
                        * VIMSHOTTARI_YEARS[a_lord]
                        * VIMSHOTTARI_YEARS[p_lord]
                    ) / 14400.0
                    p_days = p_years * DAYS_PER_YEAR
                    p_start_raw = p_cursor
                    p_end_raw = p_cursor + timedelta(days=p_days)

                    if p_end_raw > birth_dt:
                        p_start_eff = max(p_start_raw, birth_dt)
                        p_is_current = p_start_eff <= ref_dt < p_end_raw

                        p_item = PratyantardashaItem(
                            lord_key=p_lord,
                            lord_en=PLANETS[p_lord]["en"],
                            lord_si=PLANETS[p_lord]["si"],
                            start_date=p_start_eff.strftime("%Y-%m-%d"),
                            end_date=p_end_raw.strftime("%Y-%m-%d"),
                            duration_days=round(
                                (p_end_raw - p_start_eff).total_seconds() / 86400.0, 1
                            ),
                            is_current=p_is_current,
                        )
                        pratyantars.append(p_item)

                        if p_is_current:
                            current_summary = CurrentDashaSummary(
                                reference_date=ref_date_str,
                                maha_lord_si=PLANETS[m_lord]["si"],
                                maha_period=f"{m_start_eff.strftime('%Y-%m-%d')} – {m_end_raw.strftime('%Y-%m-%d')}",
                                antar_lord_si=PLANETS[a_lord]["si"],
                                antar_period=f"{a_start_eff.strftime('%Y-%m-%d')} – {a_end_raw.strftime('%Y-%m-%d')}",
                                pratyantar_lord_si=PLANETS[p_lord]["si"],
                                pratyantar_period=f"{p_start_eff.strftime('%Y-%m-%d')} – {p_end_raw.strftime('%Y-%m-%d')}",
                            )

                    p_cursor = p_end_raw

                antardashas.append(
                    AntardashaItem(
                        lord_key=a_lord,
                        lord_en=PLANETS[a_lord]["en"],
                        lord_si=PLANETS[a_lord]["si"],
                        start_date=a_start_eff.strftime("%Y-%m-%d"),
                        end_date=a_end_raw.strftime("%Y-%m-%d"),
                        duration_days=round(
                            (a_end_raw - a_start_eff).total_seconds() / 86400.0, 1
                        ),
                        is_current=a_is_current,
                        pratyantardashas=pratyantars,
                    )
                )

            a_cursor = a_end_raw

        maha_list.append(
            MahaDashaItem(
                lord_key=m_lord,
                lord_en=PLANETS[m_lord]["en"],
                lord_si=PLANETS[m_lord]["si"],
                years=m_years,
                start_date=m_start_eff.strftime("%Y-%m-%d"),
                end_date=m_end_raw.strftime("%Y-%m-%d"),
                is_birth_dasha=is_birth_dasha,
                is_current=m_is_current,
                antardashas=antardashas,
            )
        )

        cursor_dt = m_end_raw

    return DashaResponse(
        name=req.name,
        birth_date_str=birth_dt.strftime("%Y-%m-%d %H:%M"),
        janma_nakshatra_id=moon.nakshatra_id,
        janma_nakshatra_si=moon.nakshatra_si,
        janma_nakshatra_pada=moon.nakshatra_pada,
        moon_longitude=moon_lon,
        balance_at_birth=balance_obj,
        current_dasha=current_summary,
        maha_dashas=maha_list,
    )


def nakshatra_pada_to_moon_rashi(nakshatra_id: int, pada: int) -> int:
    """Exact 1-to-1 mapping of (Nakshatra 1..27, Pada 1..4) -> Moon Rashi (1..12)."""
    global_pada = (nakshatra_id - 1) * 4 + (pada - 1)  # 0..107
    return (global_pada // 9) + 1


def calculate_dasha_from_balance(req: ManualDashaRequest) -> DashaResponse:
    """
    Calculate complete 120-year Vimshottari Maha, Antar & Pratyantardasha
    directly from Birth Date + Janma Nakshatra/Pada + Balance of Dasha at Birth (ගර්භ ශේෂය),
    without requiring exact birth time.
    """
    nak_idx = req.nakshatra_id - 1
    nak_meta = NAKSHATRAS[nak_idx]
    start_lord = nak_meta["lord"]
    start_maha_years = VIMSHOTTARI_YEARS[start_lord]

    balance_years_float = (
        req.balance_years
        + (req.balance_months / 12.0)
        + (req.balance_days / DAYS_PER_YEAR)
    )
    if balance_years_float > start_maha_years + 0.01:
        raise ValueError(
            f"{nak_meta['si']} නැකතේ අධිපති {PLANETS[start_lord]['si']} මහා දශාවේ උපරිම කාලය "
            f"වර්ෂ {start_maha_years} කි. කරුණාකර නිවැරදි දශා ශේෂය ඇතුළත් කරන්න."
        )

    remaining_frac = max(0.0, min(1.0, balance_years_float / start_maha_years))
    elapsed_frac = 1.0 - remaining_frac
    moon_lon = round((nak_idx + elapsed_frac) * NAKSHATRA_SPAN, 6)

    balance_obj = DashaBalance(
        lord_key=start_lord,
        lord_en=PLANETS[start_lord]["en"],
        lord_si=PLANETS[start_lord]["si"],
        years=req.balance_years,
        months=req.balance_months,
        days=req.balance_days,
        total_years=round(balance_years_float, 6),
        formatted_si=(
            f"{PLANETS[start_lord]['si']} මහා දශාවෙන් වර්ෂ {req.balance_years}, "
            f"මාස {req.balance_months}, දින {req.balance_days}"
        ),
    )

    birth_dt = datetime(req.year, req.month, req.day, 12, 0, 0)
    if req.reference_date:
        ref_dt = datetime.strptime(req.reference_date, "%Y-%m-%d").replace(hour=12)
    else:
        ref_dt = datetime.now()
    ref_date_str = ref_dt.strftime("%Y-%m-%d")

    elapsed_days = elapsed_frac * start_maha_years * DAYS_PER_YEAR
    cursor_dt = birth_dt - timedelta(days=elapsed_days)

    maha_list: List[MahaDashaItem] = []
    current_summary: Optional[CurrentDashaSummary] = None

    for m_idx, m_lord in enumerate(_cycle_from(start_lord)):
        m_years = VIMSHOTTARI_YEARS[m_lord]
        m_days = m_years * DAYS_PER_YEAR
        m_start_raw = cursor_dt
        m_end_raw = cursor_dt + timedelta(days=m_days)
        is_birth_dasha = m_idx == 0

        m_start_eff = max(m_start_raw, birth_dt)
        m_is_current = m_start_eff <= ref_dt < m_end_raw

        antardashas: List[AntardashaItem] = []
        a_cursor = m_start_raw

        for a_lord in _cycle_from(m_lord):
            a_years = (m_years * VIMSHOTTARI_YEARS[a_lord]) / 120.0
            a_days = a_years * DAYS_PER_YEAR
            a_start_raw = a_cursor
            a_end_raw = a_cursor + timedelta(days=a_days)

            if a_end_raw > birth_dt:
                a_start_eff = max(a_start_raw, birth_dt)
                a_is_current = a_start_eff <= ref_dt < a_end_raw

                pratyantars: List[PratyantardashaItem] = []
                p_cursor = a_start_raw

                for p_lord in _cycle_from(a_lord):
                    p_years = (
                        m_years
                        * VIMSHOTTARI_YEARS[a_lord]
                        * VIMSHOTTARI_YEARS[p_lord]
                    ) / 14400.0
                    p_days = p_years * DAYS_PER_YEAR
                    p_start_raw = p_cursor
                    p_end_raw = p_cursor + timedelta(days=p_days)

                    if p_end_raw > birth_dt:
                        p_start_eff = max(p_start_raw, birth_dt)
                        p_is_current = p_start_eff <= ref_dt < p_end_raw

                        pratyantars.append(
                            PratyantardashaItem(
                                lord_key=p_lord,
                                lord_en=PLANETS[p_lord]["en"],
                                lord_si=PLANETS[p_lord]["si"],
                                start_date=p_start_eff.strftime("%Y-%m-%d"),
                                end_date=p_end_raw.strftime("%Y-%m-%d"),
                                duration_days=round(
                                    (p_end_raw - p_start_eff).total_seconds() / 86400.0,
                                    1,
                                ),
                                is_current=p_is_current,
                            )
                        )

                        if p_is_current:
                            current_summary = CurrentDashaSummary(
                                reference_date=ref_date_str,
                                maha_lord_si=PLANETS[m_lord]["si"],
                                maha_period=f"{m_start_eff.strftime('%Y-%m-%d')} – {m_end_raw.strftime('%Y-%m-%d')}",
                                antar_lord_si=PLANETS[a_lord]["si"],
                                antar_period=f"{a_start_eff.strftime('%Y-%m-%d')} – {a_end_raw.strftime('%Y-%m-%d')}",
                                pratyantar_lord_si=PLANETS[p_lord]["si"],
                                pratyantar_period=f"{p_start_eff.strftime('%Y-%m-%d')} – {p_end_raw.strftime('%Y-%m-%d')}",
                            )

                    p_cursor = p_end_raw

                antardashas.append(
                    AntardashaItem(
                        lord_key=a_lord,
                        lord_en=PLANETS[a_lord]["en"],
                        lord_si=PLANETS[a_lord]["si"],
                        start_date=a_start_eff.strftime("%Y-%m-%d"),
                        end_date=a_end_raw.strftime("%Y-%m-%d"),
                        duration_days=round(
                            (a_end_raw - a_start_eff).total_seconds() / 86400.0, 1
                        ),
                        is_current=a_is_current,
                        pratyantardashas=pratyantars,
                    )
                )

            a_cursor = a_end_raw

        maha_list.append(
            MahaDashaItem(
                lord_key=m_lord,
                lord_en=PLANETS[m_lord]["en"],
                lord_si=PLANETS[m_lord]["si"],
                years=m_years,
                start_date=m_start_eff.strftime("%Y-%m-%d"),
                end_date=m_end_raw.strftime("%Y-%m-%d"),
                is_birth_dasha=is_birth_dasha,
                is_current=m_is_current,
                antardashas=antardashas,
            )
        )

        cursor_dt = m_end_raw

    return DashaResponse(
        name=req.name,
        birth_date_str=birth_dt.strftime("%Y-%m-%d"),
        janma_nakshatra_id=req.nakshatra_id,
        janma_nakshatra_si=nak_meta["si"],
        janma_nakshatra_pada=req.nakshatra_pada,
        moon_longitude=moon_lon,
        balance_at_birth=balance_obj,
        current_dasha=current_summary,
        maha_dashas=maha_list,
    )
