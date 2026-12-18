"""
Simple Sinhala Life Predictions, Apala & Remedies Engine (Additive Layer).
Consumes existing Horoscope (Lagna & Planetary Positions) and Vimshottari Dasha
calculations + real-time Swiss Ephemeris Gochara (transits) without modifying
any core calculation engines.
"""

from datetime import date, datetime, timedelta
import os
from typing import Dict, List, Optional, Set, Tuple
import httpx
import swisseph as swe

from app.core.dasha import (
    calculate_dasha_from_balance,
    calculate_vimshottari_dasha,
    nakshatra_pada_to_moon_rashi,
)
from app.core.ephemeris import calculate_horoscope, longitude_to_rashi
from app.data.remedies_sinhala import (
    PLANET_REMEDIES,
    SEVERITY_LABELS_SI,
    STATUS_LABELS_SI,
)
from app.data.sinhala_constants import NAKSHATRAS, PLANETS, RASHIS
from app.models.dasha import DashaRequest, ManualDashaRequest
from app.models.horoscope import HoroscopeRequest, HoroscopeResponse
from app.models.predictions import (
    BodhiPoojaPlan,
    DetectedApala,
    GocharaHighlight,
    LifeAreaGuidance,
    ManualPredictionSummaryRequest,
    PredictionSummaryRequest,
    PredictionSummaryResponse,
    RemedyGuidance,
    StatusLevel,
    TimelinePeriod,
)

swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
SIDEREAL_FLAGS = swe.FLG_SWIEPH | swe.FLG_SIDEREAL

BENEFIC_PLANETS = {"jupiter", "venus", "mercury", "moon"}
MALEFIC_PLANETS = {"saturn", "mars", "rahu", "ketu"}


def _date_to_jd(d: date) -> float:
    return swe.julday(d.year, d.month, d.day, 6.5, swe.GREG_CAL)  # ~12:00 SLST


def _transit_rashi(planet_key: str, d: date) -> int:
    """Return 1..12 Sidereal (Lahiri) Rashi of a planet on date `d`."""
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    jd = _date_to_jd(d)
    if planet_key == "ketu":
        xx, _ = swe.calc_ut(jd, swe.TRUE_NODE, SIDEREAL_FLAGS)
        lon = (xx[0] + 180.0) % 360.0
    elif planet_key == "rahu":
        xx, _ = swe.calc_ut(jd, swe.TRUE_NODE, SIDEREAL_FLAGS)
        lon = xx[0] % 360.0
    else:
        swe_id = PLANETS[planet_key]["swe_id"]
        xx, _ = swe.calc_ut(jd, swe_id, SIDEREAL_FLAGS)
        lon = xx[0] % 360.0
    rashi_id, _ = longitude_to_rashi(lon)
    return rashi_id


def _find_rashi_set_window(
    planet_key: str,
    ref_date: date,
    target_rashis: Set[int],
    max_years: int = 8,
) -> Tuple[date, date]:
    """
    Find exact calendar start and end dates when `planet_key` occupies `target_rashis`
    containing `ref_date`. Handles retrograde re-entries cleanly.
    """
    step = 28
    max_days = max_years * 366

    # Walk backward to find when planet entered the target set
    back = ref_date
    days_walked = 0
    while days_walked < max_days and _transit_rashi(planet_key, back) in target_rashis:
        back -= timedelta(days=step)
        days_walked += step
    lo_b, hi_b = back, min(ref_date, back + timedelta(days=step))
    while (hi_b - lo_b).days > 1:
        mid = lo_b + timedelta(days=(hi_b - lo_b).days // 2)
        if _transit_rashi(planet_key, mid) in target_rashis:
            hi_b = mid
        else:
            lo_b = mid
    start_d = hi_b

    # Walk forward to find when planet leaves the target set
    fwd = ref_date
    days_walked = 0
    while days_walked < max_days and _transit_rashi(planet_key, fwd) in target_rashis:
        fwd += timedelta(days=step)
        days_walked += step
    lo_f, hi_f = max(ref_date, fwd - timedelta(days=step)), fwd
    while (hi_f - lo_f).days > 1:
        mid = lo_f + timedelta(days=(hi_f - lo_f).days // 2)
        if _transit_rashi(planet_key, mid) in target_rashis:
            lo_f = mid
        else:
            hi_f = mid
    end_d = lo_f

    return start_d, end_d


def _house_from(target_rashi: int, base_rashi: int) -> int:
    return ((target_rashi - base_rashi) % 12) + 1


def _dusthana_lords(lagna_rashi_id: int) -> Set[str]:
    """Lords of 6th, 8th, and 12th houses from Lagna (classical Dasha Apala indicators)."""
    lords: Set[str] = set()
    for h in (6, 8, 12):
        r_id = ((lagna_rashi_id - 1 + h - 1) % 12) + 1
        lords.add(RASHIS[r_id - 1]["lord"])
    return lords


def _score_to_status(score: float) -> StatusLevel:
    if score >= 1.5:
        return "favorable"
    if score <= -1.5:
        return "challenging"
    return "balanced"


def _build_remedy_for(planet_key: str, apala_title_si: str) -> RemedyGuidance:
    tpl = PLANET_REMEDIES.get(planet_key, PLANET_REMEDIES["general"])
    return RemedyGuidance(
        apala_title_si=apala_title_si,
        planet_key=planet_key,
        bodhi_pooja=BodhiPoojaPlan(
            planet_si=tpl["planet_si"],
            recommended_days_count=tpl["days"],
            best_weekday_si=tpl["weekday_si"],
            flowers_and_colors_si=tpl["flowers_si"],
            oil_lamp_si=tpl["oil_lamp_si"],
            steps_si=tpl["steps_si"],
        ),
        pirith_si=tpl["pirith_si"],
        meritorious_deeds_si=tpl["deeds_si"],
        daily_advice_si=tpl["daily_advice_si"],
    )


def _evaluate_gochara_at_date(
    d: date, moon_rashi_id: int, lagna_rashi_id: int
) -> Tuple[float, Dict[str, Tuple[int, int, int]]]:
    """
    Return net Gochara score and transit map {planet_key: (rashi_id, house_from_moon, house_from_lagna)}
    for Saturn, Jupiter, Rahu, Ketu on date `d`.
    """
    score = 0.0
    transits: Dict[str, Tuple[int, int, int]] = {}

    for pk in ("saturn", "jupiter", "rahu", "ketu"):
        r_id = _transit_rashi(pk, d)
        h_moon = _house_from(r_id, moon_rashi_id)
        h_lagna = _house_from(r_id, lagna_rashi_id)
        transits[pk] = (r_id, h_moon, h_lagna)

    # Saturn (ශනි)
    _, sat_m, sat_l = transits["saturn"]
    if sat_m in (12, 1, 2):  # Janma Erashtaka (Sade Sati)
        score -= 2.2
    elif sat_m == 8 or sat_l == 8:  # Ashtama Erashtaka
        score -= 2.0
    elif sat_m == 4:  # Kantaka Shani
        score -= 1.2
    elif sat_m in (3, 6, 11):
        score += 1.5

    # Jupiter (ගුරු)
    _, jup_m, _ = transits["jupiter"]
    if jup_m in (2, 5, 7, 9, 11):
        score += 2.0
    elif jup_m in (6, 8, 12):
        score -= 1.0
    else:
        score += 0.3

    # Rahu / Ketu
    _, rahu_m, rahu_l = transits["rahu"]
    if rahu_m in (3, 6, 11):
        score += 0.8
    elif rahu_m in (1, 2, 7, 8, 12) or rahu_l in (1, 8):
        score -= 1.0

    return score, transits


def _optional_gemini_polish(
    deterministic_summary: str,
    facts: Dict[str, object],
) -> Tuple[str, bool]:
    """
    Optional toggleable Gemini API summarizer.
    Strictly grounded in calculated facts; automatically falls back to deterministic Sinhala.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return deterministic_summary, False

    prompt = (
        "ඔබ ශ්‍රී ලාංකික සාමාන්‍ය ජනතාවට ජ්‍යොතිෂ විස්තර ඉතා සරල, කරුණාවන්ත හා පැහැදිලි සිංහලෙන් "
        "පැහැදිලි කරන උපදේශකයෙකි. පහත ගණනය කරන ලද සත්‍ය දත්ත පමණක් භාවිතා කර, බරපතල සංස්කෘත හෝ "
        "තාක්ෂණික ජ්‍යොතිෂ වචන නොමැතිව, වාක්‍ය 3-4 ක සරල සාරාංශයක් ලියන්න. "
        "කිසිදු නව දිනයක් හෝ අමතර අනාවැකියක් නිර්මාණය නොකරන්න.\n\n"
        f"දත්ත: {facts}"
    )

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={api_key}"
    )
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.post(
                url,
                json={"contents": [{"parts": [{"text": prompt}]}]},
            )
            if resp.status_code == 200:
                data = resp.json()
                text = (
                    data.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                if text:
                    return text, True
    except Exception:
        pass

    return deterministic_summary, False


def generate_prediction_summary(
    req: PredictionSummaryRequest,
) -> PredictionSummaryResponse:
    """
    Build the complete Simple Sinhala Life Predictions, Apala & Remedies Summary.
    """
    ref_date = (
        datetime.strptime(req.reference_date, "%Y-%m-%d").date()
        if req.reference_date
        else date.today()
    )
    ref_str = ref_date.strftime("%Y-%m-%d")

    # 1. Reuse existing Horoscope & Vimshottari Dasha engines (read-only)
    horo: HoroscopeResponse = calculate_horoscope(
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
    dasha = calculate_vimshottari_dasha(
        DashaRequest(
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
            reference_date=ref_str,
        )
    )

    planets_map = {p.key: p for p in horo.planets}
    moon_rashi_id = planets_map["moon"].rashi_id
    lagna_rashi_id = horo.lagna.rashi_id
    dusthana_lords = _dusthana_lords(lagna_rashi_id)

    # Identify active Maha & Antardasha objects
    active_maha = next((m for m in dasha.maha_dashas if m.is_current), dasha.maha_dashas[0])
    active_antar = next(
        (a for a in active_maha.antardashas if a.is_current),
        active_maha.antardashas[0],
    )

    maha_planet = planets_map[active_maha.lord_key]
    antar_planet = planets_map[active_antar.lord_key]

    # Score active Dasha favorability
    dasha_score = 0.0
    if active_maha.lord_key in BENEFIC_PLANETS and maha_planet.dignity != "debilitated":
        dasha_score += 1.2
    if maha_planet.dignity in ("exalted", "own"):
        dasha_score += 1.0
    if maha_planet.house in (6, 8, 12) or active_maha.lord_key in dusthana_lords:
        dasha_score -= 1.0
    if maha_planet.dignity == "debilitated":
        dasha_score -= 1.0

    if active_antar.lord_key in BENEFIC_PLANETS:
        dasha_score += 0.6
    if antar_planet.house in (6, 8, 12) or active_antar.lord_key in dusthana_lords:
        dasha_score -= 0.8

    # 2. Current Gochara (Saturn, Jupiter, Rahu, Ketu)
    gochara_score, transits = _evaluate_gochara_at_date(
        ref_date, moon_rashi_id, lagna_rashi_id
    )

    gochara_highlights: List[GocharaHighlight] = []
    detected_apalas: List[DetectedApala] = []

    # --- Saturn (ශනි) ---
    sat_r, sat_m, sat_l = transits["saturn"]
    sat_r_si = RASHIS[sat_r - 1]["si"]
    if sat_m in (12, 1, 2):
        sade_rashis = {
            ((moon_rashi_id - 2) % 12) + 1,
            moon_rashi_id,
            (moon_rashi_id % 12) + 1,
        }
        s_start, s_end = _find_rashi_set_window("saturn", ref_date, sade_rashis, max_years=8)
        sat_status: StatusLevel = "challenging"
        sat_sum = f"සෙනසුරු {sat_r_si} රාශියේ ගමන් කරමින් ජන්ම ඒරාෂ්ටක කාලයක් ගත කරයි. ඉවසීමෙන් කටයුතු කිරීම වැදගත්."
        detected_apalas.append(
            DetectedApala(
                code="shani_janma_erashtaka",
                title_si="ශනි ජන්ම ඒරාෂ්ටක අපලය",
                planet_key="saturn",
                planet_si="ශනි (සෙනසුරු)",
                severity="high",
                severity_si=SEVERITY_LABELS_SI["high"],
                start_date=s_start.strftime("%Y-%m-%d"),
                end_date=s_end.strftime("%Y-%m-%d"),
                is_active=True,
                simple_explanation_si=(
                    "මෙම කාලයේදී වැඩකටයුතු තරමක් ප්‍රමාද වීමට හෝ මානසික පීඩනයක් දැනීමට ඉඩ ඇත. "
                    "නමුත් කලබල නොවී, ඉවසීමෙන් හා අවංකව වැඩ කිරීමෙන් මෙම කාලය සාර්ථකව ජයගත හැක."
                ),
            )
        )
    elif sat_m == 8 or sat_l == 8:
        s_start, s_end = _find_rashi_set_window("saturn", ref_date, {sat_r}, max_years=4)
        sat_status = "challenging"
        sat_sum = f"සෙනසුරු {sat_r_si} රාශියේ (අෂ්ටම ඒරාෂ්ටකය) ගමන් කරයි. සෞඛ්‍ය හා මුදල් ගැන ප්‍රවේශම් වන්න."
        detected_apalas.append(
            DetectedApala(
                code="shani_ashtama_erashtaka",
                title_si="ශනි අෂ්ටම ඒරාෂ්ටක අපලය",
                planet_key="saturn",
                planet_si="ශනි (සෙනසුරු)",
                severity="high",
                severity_si=SEVERITY_LABELS_SI["high"],
                start_date=s_start.strftime("%Y-%m-%d"),
                end_date=s_end.strftime("%Y-%m-%d"),
                is_active=True,
                simple_explanation_si=(
                    "මෙය හදිසි වියදම්, ශරීර වෙහෙස හෝ වැඩ ප්‍රමාද ඇතිවිය හැකි කාලයකි. "
                    "නව අවදානම් නොගෙන ආරක්ෂිතව කටයුතු කිරීම ඉතා වැදගත්."
                ),
            )
        )
    elif sat_m == 4:
        s_start, s_end = _find_rashi_set_window("saturn", ref_date, {sat_r}, max_years=4)
        sat_status = "balanced"
        sat_sum = f"සෙනසුරු {sat_r_si} රාශියේ (කණ්ටක ශනි) සිටී. නිවසේ සහ රැකියාවේ වගකීම් වැඩි වේ."
        detected_apalas.append(
            DetectedApala(
                code="shani_kantaka",
                title_si="කණ්ටක ශනි අපලය (මධ්‍යම)",
                planet_key="saturn",
                planet_si="ශනි (සෙනසුරු)",
                severity="medium",
                severity_si=SEVERITY_LABELS_SI["medium"],
                start_date=s_start.strftime("%Y-%m-%d"),
                end_date=s_end.strftime("%Y-%m-%d"),
                is_active=True,
                simple_explanation_si="නිවසේ හෝ රැකියා ස්ථානයේ වගකීම් වැඩි විය හැකි බැවින් විවේකය හා සමබරතාවය රැකගන්න.",
            )
        )
    elif sat_m in (3, 6, 11):
        sat_status = "favorable"
        sat_sum = f"සෙනසුරු {sat_r_si} රාශියේ ඉතා සුබ ස්ථානයක ගමන් කරයි — උත්සාහයේ ප්‍රතිඵල සහ දියුණුව ලැබේ."
    else:
        sat_status = "balanced"
        sat_sum = f"සෙනසුරු {sat_r_si} රාශියේ සාමාන්‍ය ලෙස ගමන් කරයි — විශේෂ ඒරාෂ්ටක බාධාවක් නොමැත."

    gochara_highlights.append(
        GocharaHighlight(
            planet_key="saturn",
            planet_si="ශනි (සෙනසුරු)",
            transit_rashi_id=sat_r,
            transit_rashi_si=sat_r_si,
            house_from_moon=sat_m,
            house_from_lagna=sat_l,
            status=sat_status,
            status_si=STATUS_LABELS_SI[sat_status],
            summary_si=sat_sum,
        )
    )

    # --- Jupiter (ගුරු මාරුව) ---
    jup_r, jup_m, jup_l = transits["jupiter"]
    jup_r_si = RASHIS[jup_r - 1]["si"]
    if jup_m in (2, 5, 7, 9, 11):
        jup_status: StatusLevel = "favorable"
        jup_sum = f"ගුරු ග්‍රහයා {jup_r_si} රාශියේ සුබ ස්ථානයක සිටින බැවින් වාසනාව, ආදායම් සහ සුභ කටයුතු සඳහා ආශිර්වාද ලැබේ."
    elif jup_m in (6, 8, 12):
        jup_status = "challenging"
        jup_sum = f"ගුරු {jup_r_si} රාශියේ තරමක් දුර්වලව සිටී — වියදම් පාලනය සහ සෞඛ්‍යය ගැන සැලකිලිමත් වන්න."
    else:
        jup_status = "balanced"
        jup_sum = f"ගුරු {jup_r_si} රාශියේ සමබරව ගමන් කරයි — උත්සාහය අනුව යහපත් ප්‍රතිඵල ලැබේ."

    gochara_highlights.append(
        GocharaHighlight(
            planet_key="jupiter",
            planet_si="ගුරු (බ්‍රහස්පති)",
            transit_rashi_id=jup_r,
            transit_rashi_si=jup_r_si,
            house_from_moon=jup_m,
            house_from_lagna=jup_l,
            status=jup_status,
            status_si=STATUS_LABELS_SI[jup_status],
            summary_si=jup_sum,
        )
    )

    # --- Rahu & Ketu (රාහු / කේතු මාරුව) ---
    rahu_r, rahu_m, rahu_l = transits["rahu"]
    rahu_r_si = RASHIS[rahu_r - 1]["si"]
    ketu_r, ketu_m, ketu_l = transits["ketu"]
    ketu_r_si = RASHIS[ketu_r - 1]["si"]

    if rahu_m in (1, 2, 7, 8, 12) or rahu_l in (1, 8):
        r_start, r_end = _find_rashi_set_window("rahu", ref_date, {rahu_r}, max_years=3)
        rahu_status: StatusLevel = "challenging"
        rahu_sum = f"රාහු {rahu_r_si} රාශියේ ගමන් කරන බැවින් හදිසි තීරණ සහ අනවශ්‍ය ව්‍යාකූලතා වලින් ප්‍රවේශම් වන්න."
        detected_apalas.append(
            DetectedApala(
                code="rahu_gochara_apala",
                title_si="රාහු ගෝචර අපලය",
                planet_key="rahu",
                planet_si="රාහු",
                severity="medium",
                severity_si=SEVERITY_LABELS_SI["medium"],
                start_date=r_start.strftime("%Y-%m-%d"),
                end_date=r_end.strftime("%Y-%m-%d"),
                is_active=True,
                simple_explanation_si=(
                    "මෙම කාලයේදී සිතේ නොසන්සුන්කම හෝ ඉක්මන් තීරණ නිසා පාඩු සිදුවිය හැක. "
                    "වැදගත් ගනුදෙනු කිරීමේදී හොඳින් සොයා බලා කටයුතු කරන්න."
                ),
            )
        )
    elif rahu_m in (3, 6, 11):
        rahu_status = "favorable"
        rahu_sum = f"රාහු {rahu_r_si} රාශියේ සුබ ස්ථානයක සිටී — නව අවස්ථා සහ විදේශ/ව්‍යාපාර දියුණුවට හිතකරයි."
    else:
        rahu_status = "balanced"
        rahu_sum = f"රාහු {rahu_r_si} රාශියේ සාමාන්‍ය ලෙස ගමන් කරයි."

    gochara_highlights.append(
        GocharaHighlight(
            planet_key="rahu",
            planet_si="රාහු",
            transit_rashi_id=rahu_r,
            transit_rashi_si=rahu_r_si,
            house_from_moon=rahu_m,
            house_from_lagna=rahu_l,
            status=rahu_status,
            status_si=STATUS_LABELS_SI[rahu_status],
            summary_si=rahu_sum,
        )
    )

    ketu_status: StatusLevel = "challenging" if ketu_m in (1, 2, 7, 8, 12) or ketu_l in (1, 8) else "balanced"
    if ketu_status == "challenging":
        k_start, k_end = _find_rashi_set_window("ketu", ref_date, {ketu_r}, max_years=3)
        detected_apalas.append(
            DetectedApala(
                code="ketu_gochara_apala",
                title_si="කේතු ගෝචර අපලය",
                planet_key="ketu",
                planet_si="කේතු",
                severity="medium",
                severity_si=SEVERITY_LABELS_SI["medium"],
                start_date=k_start.strftime("%Y-%m-%d"),
                end_date=k_end.strftime("%Y-%m-%d"),
                is_active=True,
                simple_explanation_si=(
                    "මෙම කාලයේදී සිතේ කලකිරීම, හුදකලා බව හෝ සෞඛ්‍ය පිළිබඳ සුළු ගැටලු ඇතිවිය හැක. "
                    "පවුලේ අය සමඟ සමීපව සිටීම සහ බොජ්ඣංග පිරිත ශ්‍රවණය කිරීම ඉතා ගුණදායකයි."
                ),
            )
        )
    gochara_highlights.append(
        GocharaHighlight(
            planet_key="ketu",
            planet_si="කේතු",
            transit_rashi_id=ketu_r,
            transit_rashi_si=ketu_r_si,
            house_from_moon=ketu_m,
            house_from_lagna=ketu_l,
            status=ketu_status,
            status_si=STATUS_LABELS_SI[ketu_status],
            summary_si=(
                f"කේතු {ketu_r_si} රාශියේ ගමන් කරයි — ආධ්‍යාත්මික කටයුතු හා සන්සුන්ව වැඩ කිරීමට යෝග්‍යයි."
                if ketu_status == "balanced"
                else f"කේතු {ketu_r_si} රාශියේ සිටින බැවින් සෞඛ්‍යය හා මානසික සුවය ගැන සැලකිලිමත් වන්න."
            ),
        )
    )

    # --- Kala Sarpa Yoga (කාල සර්ප යෝගය) check ---
    rahu_lon = planets_map["rahu"].longitude
    ketu_lon = planets_map["ketu"].longitude
    seven_lons = [
        planets_map[k].longitude
        for k in ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
    ]
    all_rahu_to_ketu = all(((lon - rahu_lon) % 360.0) <= 180.0 for lon in seven_lons)
    all_ketu_to_rahu = all(((lon - ketu_lon) % 360.0) <= 180.0 for lon in seven_lons)
    if all_rahu_to_ketu or all_ketu_to_rahu:
        detected_apalas.append(
            DetectedApala(
                code="kala_sarpa_yoga",
                title_si="කාල සර්ප යෝගය (රාහු–කේතු බලපෑම)",
                planet_key="rahu",
                planet_si="රාහු / කේතු",
                severity="medium",
                severity_si=SEVERITY_LABELS_SI["medium"],
                start_date=f"{req.year:04d}-{req.month:02d}-{req.day:02d}",
                end_date="ජීවිත කාලය පුරා (ක්‍රමයෙන් සමනය වේ)",
                is_active=True,
                simple_explanation_si=(
                    "සියලුම ග්‍රහයන් රාහු සහ කේතු අතර පිහිටා ඇති බැවින් ජීවිතයේ උත්සාහයෙන් හා ඉවසීමෙන් "
                    "ඉදිරියට යාම වැදගත්. බෝධි පූජා සහ පිරිත් භාවිතයෙන් මෙහි බාධක සමනය වී උසස් දියුණුවක් ලැබේ."
                ),
            )
        )

    # --- Rahu / Ketu Maha Dasha or Antardasha Apala ---
    for rk_key, rk_title in (("rahu", "රාහු දශා / අතුරු දශා අපලය"), ("ketu", "කේතු දශා / අතුරු දශා අපලය")):
        if (active_maha.lord_key == rk_key or active_antar.lord_key == rk_key) and not any(
            a.planet_key == rk_key for a in detected_apalas
        ):
            is_m = active_maha.lord_key == rk_key
            detected_apalas.append(
                DetectedApala(
                    code=f"{rk_key}_dasha_apala",
                    title_si=rk_title,
                    planet_key=rk_key,
                    planet_si=PLANETS[rk_key]["si"],
                    severity="medium",
                    severity_si=SEVERITY_LABELS_SI["medium"],
                    start_date=active_maha.start_date if is_m else active_antar.start_date,
                    end_date=active_maha.end_date if is_m else active_antar.end_date,
                    is_active=True,
                    simple_explanation_si=(
                        "රාහු/කේතු දශා කාලයේදී අනපේක්ෂිත වෙනස්කම් සහ මානසික නොසන්සුන්තා ඇතිවිය හැක. "
                        "හදිසි තීරණ නොගෙන ආගමික වතාවත් වල යෙදීමෙන් සුබ ප්‍රතිඵල ලබාගත හැක."
                    ),
                )
            )

    # --- Dasha / Kuja / Antardasha Apala ---
    if active_maha.lord_key == "mars" or active_antar.lord_key == "mars":
        mars_p = planets_map["mars"]
        if mars_p.house in (1, 2, 4, 6, 7, 8, 12) or mars_p.dignity == "debilitated":
            is_maha = active_maha.lord_key == "mars"
            detected_apalas.append(
                DetectedApala(
                    code="kuja_dasha_apala",
                    title_si="කුජ දශා / අතුරු දශා අපලය",
                    planet_key="mars",
                    planet_si="කුජ (අඟහරු)",
                    severity="medium",
                    severity_si=SEVERITY_LABELS_SI["medium"],
                    start_date=active_maha.start_date if is_maha else active_antar.start_date,
                    end_date=active_maha.end_date if is_maha else active_antar.end_date,
                    is_active=True,
                    simple_explanation_si=(
                        "මෙම කාලයේදී ඉක්මන් කෝපය, හදිසි අනතුරු හෝ පවුලේ සුළු වාද විවාද ඇතිවිය හැක. "
                        "ඉවසීමෙන් කටයුතු කිරීම සහ ආරක්ෂාකාරීව ගමන් බිමන් යෑම ඉතා සුදුසුයි."
                    ),
                )
            )

    if (
        active_antar.lord_key in dusthana_lords
        or antar_planet.house in (6, 8, 12)
        or antar_planet.dignity == "debilitated"
    ) and not any(a.planet_key == active_antar.lord_key for a in detected_apalas):
        detected_apalas.append(
            DetectedApala(
                code=f"dasha_apala_{active_antar.lord_key}",
                title_si=f"{active_antar.lord_si} අතුරු දශා අපලය",
                planet_key=active_antar.lord_key,
                planet_si=active_antar.lord_si,
                severity="medium" if active_antar.lord_key in MALEFIC_PLANETS else "low",
                severity_si=SEVERITY_LABELS_SI[
                    "medium" if active_antar.lord_key in MALEFIC_PLANETS else "low"
                ],
                start_date=active_antar.start_date,
                end_date=active_antar.end_date,
                is_active=True,
                simple_explanation_si=(
                    f"දැනට ගතවන {active_maha.lord_si} මහා දශාවේ {active_antar.lord_si} අතුරු දශාව "
                    f"තරමක් අභියෝගාත්මක බැවින් අනවශ්‍ය අවදානම් නොගෙන සැලසුම්සහගතව වැඩ කරන්න."
                ),
            )
        )

    # 3. Overall Status & Executive Summary (3-4 plain Sinhala sentences)
    combined_score = dasha_score + gochara_score
    overall_status = _score_to_status(combined_score)
    overall_status_si = STATUS_LABELS_SI[overall_status]

    current_dasha_label = f"{active_maha.lord_si} මහා දශාව — {active_antar.lord_si} අතුරු දශාව"

    if overall_status == "favorable":
        exec_summary = (
            f"ඔබ දැනට ගත කරන්නේ {overall_status_si}කි. "
            f"වර්තමානයේ ක්‍රියාත්මක {current_dasha_label} සහ ප්‍රධාන ග්‍රහ ගමන් ඔබේ දියුණුවට හිතකර ලෙස බලපායි. "
            f"රැකියාව, ව්‍යාපාර හා අධ්‍යාපන කටයුතු වලින් යහපත් ප්‍රතිඵල ලබා ගැනීමට මෙය හොඳම අවස්ථාවකි. "
            f"පවුලේ සමගිය රැකගනිමින් අනාගතය සඳහා මුදල් ඉතිරි කිරීමට මෙම සුබ කාලය ප්‍රයෝජනයට ගන්න."
        )
    elif overall_status == "challenging":
        apala_names = ", ".join(a.title_si for a in detected_apalas[:2]) or "ග්‍රහ අපල තත්ත්වයන්"
        exec_summary = (
            f"ඔබ දැනට {overall_status_si}ක් ගත කරමින් සිටී. "
            f"විශේෂයෙන්ම {apala_names} හේතුවෙන් වැඩකටයුතු වල සුළු ප්‍රමාදයන්, අමතර වියදම් හෝ මානසික වෙහෙසක් දැනිය හැක. "
            f"කෙසේ වෙතත් බිය වීමට අවශ්‍ය නැත — කලබල නොවී ඉවසීමෙන් තීරණ ගැනීමෙන් හා පහත සඳහන් සරල බෝධි පූජා සහ පිරිත් භාවිතයෙන් මෙම අපල බොහෝ දුරට සමනය කරගත හැක. "
            f"වැදගත් මුදල් ගනුදෙනු හා සෞඛ්‍යය පිළිබඳ විශේෂ අවධානයක් යොමු කරන්න."
        )
    else:
        exec_summary = (
            f"ඔබේ වර්තමාන කාලය {overall_status_si}කි. "
            f"දැනට ක්‍රියාත්මක {current_dasha_label} තුළ සුබ අවස්ථා මෙන්ම සුළු අභියෝගද මිශ්‍රව පවතී. "
            f"ඔබේ උත්සාහය හා නිවැරදි සැලසුම් අනුව රැකියාවේ සහ ආර්ථිකයේ ස්ථාවර දියුණුවක් ලබාගත හැක. "
            f"අනවශ්‍ය අවදානම් මඟහැර සන්සුන්ව කටයුතු කිරීමෙන් ඉදිරි මාස කිහිපය සාර්ථක කරගත හැක."
        )

    ai_polished = False
    if req.use_ai_polish:
        exec_summary, ai_polished = _optional_gemini_polish(
            exec_summary,
            {
                "overall_status": overall_status_si,
                "current_dasha": current_dasha_label,
                "maha_period": f"{active_maha.start_date} to {active_maha.end_date}",
                "antar_period": f"{active_antar.start_date} to {active_antar.end_date}",
                "apalas": [
                    {"title": a.title_si, "start": a.start_date, "end": a.end_date}
                    for a in detected_apalas
                ],
                "jupiter_status": jup_status,
                "saturn_status": sat_status,
            },
        )

    # 4. Good vs. Apala 12-Month Visual Timeline
    horizon_end = ref_date + timedelta(days=365)
    cut_dates: Set[date] = {ref_date, horizon_end}

    # Include Antardasha change dates within next 12 months
    for m in dasha.maha_dashas:
        for a in m.antardashas:
            a_end = datetime.strptime(a.end_date, "%Y-%m-%d").date()
            if ref_date < a_end < horizon_end:
                cut_dates.add(a_end)

    # Ensure at least quarterly checkpoints so the 12-month timeline is always clear & structured
    for q_days in (90, 180, 270):
        q_d = ref_date + timedelta(days=q_days)
        if all(abs((q_d - c).days) > 25 for c in cut_dates):
            cut_dates.add(q_d)

    sorted_cuts = sorted(cut_dates)
    timeline: List[TimelinePeriod] = []

    for i in range(len(sorted_cuts) - 1):
        seg_start = sorted_cuts[i]
        seg_end = sorted_cuts[i + 1]
        if (seg_end - seg_start).days < 10:
            continue
        mid_d = seg_start + timedelta(days=(seg_end - seg_start).days // 2)
        seg_gochara, _ = _evaluate_gochara_at_date(mid_d, moon_rashi_id, lagna_rashi_id)

        # Find active Antardasha at segment midpoint
        seg_antar_lord_si = active_antar.lord_si
        seg_antar_key = active_antar.lord_key
        for m in dasha.maha_dashas:
            for a in m.antardashas:
                a_s = datetime.strptime(a.start_date, "%Y-%m-%d").date()
                a_e = datetime.strptime(a.end_date, "%Y-%m-%d").date()
                if a_s <= mid_d < a_e:
                    seg_antar_lord_si = a.lord_si
                    seg_antar_key = a.lord_key
                    break

        seg_d_score = 0.8 if seg_antar_key in BENEFIC_PLANETS else (-0.8 if seg_antar_key in dusthana_lords else 0.0)
        seg_status = _score_to_status(seg_gochara + seg_d_score)

        if seg_status == "favorable":
            reason = f"{seg_antar_lord_si} අතුරු දශාව සහ හිතකර ග්‍රහ පිහිටීම නිසා නව වැඩ හා දියුණුවට ඉතා සුබයි."
            advice = "වැදගත් තීරණ, ඉගෙනීම් හා ආදායම් මාර්ග ආරම්භ කිරීමට මෙම කාලය භාවිතා කරන්න."
        elif seg_status == "challenging":
            reason = f"{seg_antar_lord_si} අතුරු දශාව සහ අපල ග්‍රහ බලපෑම් හේතුවෙන් බාධක හා වියදම් ඇතිවිය හැක."
            advice = "අවදානම් ගනුදෙනු වළක්වා ඉවසීමෙන් හා ආගමික වතාවත් වලින් ආරක්ෂා වන්න."
        else:
            reason = f"{seg_antar_lord_si} අතුරු දශාව යටතේ සුබ අසුබ මිශ්‍ර සාමාන්‍ය කාලයකි."
            advice = "සැලසුම්සහගතව එදිනෙදා කටයුතු කරගෙන යන්න; හදිසි තීරණ නොගන්න."

        timeline.append(
            TimelinePeriod(
                label_si=f"{seg_antar_lord_si} අතුරු දශා කාලය",
                start_date=seg_start.strftime("%Y-%m-%d"),
                end_date=seg_end.strftime("%Y-%m-%d"),
                status=seg_status,
                status_si=STATUS_LABELS_SI[seg_status],
                reason_si=reason,
                advice_si=advice,
            )
        )

    # 5. Four Plain-Sinhala Life-Area Cards
    career_status: StatusLevel = (
        "favorable"
        if (jup_status == "favorable" or sat_status == "favorable" or active_antar.lord_key in ("jupiter", "mercury", "sun"))
        and overall_status != "challenging"
        else ("challenging" if sat_status == "challenging" and jup_status != "favorable" else "balanced")
    )
    finance_status: StatusLevel = (
        "favorable"
        if jup_status == "favorable" and sat_status != "challenging"
        else ("challenging" if sat_status == "challenging" or rahu_status == "challenging" else "balanced")
    )
    family_status: StatusLevel = (
        "favorable"
        if jup_status == "favorable" and not any(a.planet_key == "mars" for a in detected_apalas)
        else ("challenging" if any(a.planet_key in ("mars", "rahu") for a in detected_apalas) else "balanced")
    )
    health_status: StatusLevel = (
        "challenging"
        if sat_status == "challenging" or ketu_status == "challenging"
        else ("favorable" if overall_status == "favorable" else "balanced")
    )

    life_areas: List[LifeAreaGuidance] = [
        LifeAreaGuidance(
            key="career",
            title_si="අධ්‍යාපනය සහ රැකියාව",
            status=career_status,
            status_si=STATUS_LABELS_SI[career_status],
            what_to_expect_si=(
                [
                    "රැකියාවේ හෝ ව්‍යාපාරයේ නව අවස්ථා සහ ප්‍රගතියක් බලාපොරොත්තු විය හැක.",
                    "අධ්‍යාපන කටයුතු හා විභාග සඳහා හොඳ අවධානයක් හා මතක ශක්තියක් ලැබේ.",
                ]
                if career_status == "favorable"
                else [
                    "රැකියා ස්ථානයේ වගකීම් වැඩි වීමට හෝ වැඩ ප්‍රමාද වීමට ඉඩ ඇත.",
                    "අඛණ්ඩ උත්සාහය තුළින් ක්‍රමයෙන් ස්ථාවර දියුණුවක් ලබාගත හැක.",
                ]
            ),
            what_to_avoid_si=[
                "රැකියාවේ ප්‍රධානීන් හෝ සගයන් සමඟ අනවශ්‍ය වාද විවාද ඇති කර නොගන්න.",
                "හොඳින් සිතා නොබලා හදිසියේ රැකියාව වෙනස් කිරීමෙන් වළකින්න.",
            ],
        ),
        LifeAreaGuidance(
            key="finance",
            title_si="මුදල් සහ ආර්ථිකය",
            status=finance_status,
            status_si=STATUS_LABELS_SI[finance_status],
            what_to_expect_si=(
                [
                    "ආදායම් මාර්ග ස්ථාවර වන අතර අමතර ලාභ හෝ ඉතිරි කිරීම් සඳහා අවස්ථාව ලැබේ.",
                    "පැරණි ණය හෝ මූල්‍ය ගැටලු ක්‍රමයෙන් විසඳා ගැනීමට හැකි වේ.",
                ]
                if finance_status == "favorable"
                else [
                    "නොසිතූ හදිසි වියදම් කිහිපයක් ඇතිවිය හැකි බැවින් අයවැය පාලනය වැදගත්.",
                    "මුදල් ලැබීම් තරමක් ප්‍රමාද වුවද අත්‍යවශ්‍ය කටයුතු කරගෙන යාමට හැකි වේ.",
                ]
            ),
            what_to_avoid_si=[
                "අධික අවදානම් ඇති ආයෝජන සහ ඇපකරුවන් වී ණය ගැනීමෙන් වළකින්න.",
                "අනවශ්‍ය සුඛෝපභෝගී වියදම් සීමා කරන්න.",
            ],
        ),
        LifeAreaGuidance(
            key="family",
            title_si="පවුල් ජීවිතය සහ ආදරය",
            status=family_status,
            status_si=STATUS_LABELS_SI[family_status],
            what_to_expect_si=(
                [
                    "පවුලේ අය අතර සමගිය, ආදරය සහ අන්‍යෝන්‍ය අවබෝධය වර්ධනය වේ.",
                    "නිවසේ සුභ කටයුතු හෝ ප්‍රීතිමත් අවස්ථා සැලසුම් කිරීමට හොඳ කාලයකි.",
                ]
                if family_status == "favorable"
                else [
                    "කුඩා කරුණු නිසා පවුලේ අය සමඟ සුළු සිත් අමනාපකම් ඇතිවිය හැක.",
                    "විවෘතව හා ආදරයෙන් කතාබහ කිරීමෙන් සියලු ගැටලු පහසුවෙන් විසඳා ගත හැක.",
                ]
            ),
            what_to_avoid_si=[
                "කෝපයෙන් කතා කිරීම සහ තෙවන පාර්ශවයක කේළාම් විශ්වාස කිරීමෙන් වළකින්න.",
                "පවුලේ අය සමඟ ගත කරන කාලය අතපසු නොකරන්න.",
            ],
        ),
        LifeAreaGuidance(
            key="health",
            title_si="සෞඛ්‍යය",
            status=health_status,
            status_si=STATUS_LABELS_SI[health_status],
            what_to_expect_si=(
                [
                    "සාමාන්‍යයෙන් යහපත් ශාරීරික සුවයක් සහ ප්‍රබෝධමත් මානසික තත්ත්වයක් පවතී.",
                    "නිතිපතා ව්‍යායාම හා පෝෂ්‍යදායී ආහාර මගින් සෞඛ්‍යය තවත් ශක්තිමත් වේ.",
                ]
                if health_status == "favorable"
                else [
                    "වෙහෙස, නින්ද අඩු වීම, සන්ධි/කොන්දේ අමාරු හෝ සුළු ආමාශ ආබාධ ගැන සැලකිලිමත් වන්න.",
                    "මානසික ආතතිය අඩු කර ගැනීමට විවේකය ලබා ගැනීම ඉතා වැදගත්.",
                ]
            ),
            what_to_avoid_si=[
                "රාත්‍රී නිදි වැරීම සහ අවිධිමත් ආහාර රටා වලින් වළකින්න.",
                "සුළු රෝග ලක්ෂණ නොසලකා නොහැර නිසි වේලාවට වෛද්‍ය උපදෙස් ලබා ගන්න.",
            ],
        ),
    ]

    # 6. Traditional Sri Lankan Remedies & Bodhi Pooja Action Box
    remedies: List[RemedyGuidance] = []
    seen_planets: Set[str] = set()
    for apala in detected_apalas:
        if apala.planet_key not in seen_planets:
            seen_planets.add(apala.planet_key)
            remedies.append(_build_remedy_for(apala.planet_key, apala.title_si))

    if not remedies:
        remedies.append(
            _build_remedy_for(
                "general",
                "ඔබේ සුබ කාලය තවත් ශක්තිමත් කර ගැනීමට සාමාන්‍ය ආශිර්වාද පිළියම්",
            )
        )

    return PredictionSummaryResponse(
        name=req.name,
        reference_date=ref_str,
        lagna_si=horo.lagna.rashi_si,
        moon_rashi_si=horo.moon_rashi_si,
        janma_nakshatra_si=horo.janma_nakshatra_si,
        overall_status=overall_status,
        overall_status_si=overall_status_si,
        executive_summary_si=exec_summary,
        ai_polished=ai_polished,
        current_dasha_label_si=current_dasha_label,
        current_maha_period=f"{active_maha.start_date} – {active_maha.end_date}",
        current_antar_period=f"{active_antar.start_date} – {active_antar.end_date}",
        gochara_highlights=gochara_highlights,
        detected_apalas=detected_apalas,
        timeline=timeline,
        life_areas=life_areas,
        remedies=remedies,
    )


def generate_manual_prediction_summary(
    req: ManualPredictionSummaryRequest,
) -> PredictionSummaryResponse:
    """
    Generate the Simple Sinhala Life Predictions, Apala & Remedies Summary
    directly from Birth Date + Janma Nakshatra & Pada + Dasha Balance (ගර්භ ශේෂය)
    + optional Lagna, without requiring exact birth time.
    """
    ref_date = (
        datetime.strptime(req.reference_date, "%Y-%m-%d").date()
        if req.reference_date
        else date.today()
    )
    ref_str = ref_date.strftime("%Y-%m-%d")

    dasha = calculate_dasha_from_balance(
        ManualDashaRequest(
            name=req.name,
            year=req.year,
            month=req.month,
            day=req.day,
            nakshatra_id=req.nakshatra_id,
            nakshatra_pada=req.nakshatra_pada,
            balance_years=req.balance_years,
            balance_months=req.balance_months,
            balance_days=req.balance_days,
            reference_date=ref_str,
        )
    )

    moon_rashi_id = nakshatra_pada_to_moon_rashi(req.nakshatra_id, req.nakshatra_pada)
    lagna_rashi_id = req.lagna_rashi_id or moon_rashi_id
    moon_rashi_si = RASHIS[moon_rashi_id - 1]["si"]
    lagna_si = (
        RASHIS[req.lagna_rashi_id - 1]["si"]
        if req.lagna_rashi_id
        else f"{moon_rashi_si} (චන්ද්‍ර ලග්නය)"
    )
    janma_nak_si = NAKSHATRAS[req.nakshatra_id - 1]["si"]
    dusthana_lords = _dusthana_lords(lagna_rashi_id)

    active_maha = next((m for m in dasha.maha_dashas if m.is_current), dasha.maha_dashas[0])
    active_antar = next(
        (a for a in active_maha.antardashas if a.is_current),
        active_maha.antardashas[0],
    )

    dasha_score = 0.0
    if active_maha.lord_key in BENEFIC_PLANETS:
        dasha_score += 1.0
    if active_maha.lord_key in dusthana_lords:
        dasha_score -= 1.0
    if active_antar.lord_key in BENEFIC_PLANETS:
        dasha_score += 0.6
    if active_antar.lord_key in dusthana_lords:
        dasha_score -= 0.8

    gochara_score, transits = _evaluate_gochara_at_date(
        ref_date, moon_rashi_id, lagna_rashi_id
    )

    gochara_highlights: List[GocharaHighlight] = []
    detected_apalas: List[DetectedApala] = []

    # Saturn
    sat_r, sat_m, sat_l = transits["saturn"]
    sat_r_si = RASHIS[sat_r - 1]["si"]
    if sat_m in (12, 1, 2):
        sade_rashis = {
            ((moon_rashi_id - 2) % 12) + 1,
            moon_rashi_id,
            (moon_rashi_id % 12) + 1,
        }
        s_start, s_end = _find_rashi_set_window("saturn", ref_date, sade_rashis, max_years=8)
        sat_status: StatusLevel = "challenging"
        sat_sum = f"සෙනසුරු {sat_r_si} රාශියේ ගමන් කරමින් ජන්ම ඒරාෂ්ටක කාලයක් ගත කරයි."
        detected_apalas.append(
            DetectedApala(
                code="shani_janma_erashtaka",
                title_si="ශනි ජන්ම ඒරාෂ්ටක අපලය",
                planet_key="saturn",
                planet_si="ශනි (සෙනසුරු)",
                severity="high",
                severity_si=SEVERITY_LABELS_SI["high"],
                start_date=s_start.strftime("%Y-%m-%d"),
                end_date=s_end.strftime("%Y-%m-%d"),
                is_active=True,
                simple_explanation_si=(
                    "මෙම කාලයේදී වැඩකටයුතු තරමක් ප්‍රමාද වීමට හෝ මානසික පීඩනයක් දැනීමට ඉඩ ඇත. "
                    "ඉවසීමෙන් කටයුතු කිරීමෙන් හා සෙනසුරාදා බෝධි පූජා මගින් මෙම අපලය සමනය වේ."
                ),
            )
        )
    elif sat_m == 8 or sat_l == 8:
        s_start, s_end = _find_rashi_set_window("saturn", ref_date, {sat_r}, max_years=4)
        sat_status = "challenging"
        sat_sum = f"සෙනසුරු {sat_r_si} රාශියේ (අෂ්ටම ඒරාෂ්ටකය) ගමන් කරයි."
        detected_apalas.append(
            DetectedApala(
                code="shani_ashtama_erashtaka",
                title_si="ශනි අෂ්ටම ඒරාෂ්ටක අපලය",
                planet_key="saturn",
                planet_si="ශනි (සෙනසුරු)",
                severity="high",
                severity_si=SEVERITY_LABELS_SI["high"],
                start_date=s_start.strftime("%Y-%m-%d"),
                end_date=s_end.strftime("%Y-%m-%d"),
                is_active=True,
                simple_explanation_si="හදිසි වියදම්, වෙහෙස හා වැඩ ප්‍රමාද ඇතිවිය හැකි බැවින් අවදානම් කටයුතු වලින් වළකින්න.",
            )
        )
    elif sat_m == 4:
        s_start, s_end = _find_rashi_set_window("saturn", ref_date, {sat_r}, max_years=4)
        sat_status = "balanced"
        sat_sum = f"සෙනසුරු {sat_r_si} රාශියේ (කණ්ටක ශනි) ගමන් කරයි."
        detected_apalas.append(
            DetectedApala(
                code="shani_kantaka",
                title_si="කණ්ටක ශනි අපලය (මධ්‍යම)",
                planet_key="saturn",
                planet_si="ශනි (සෙනසුරු)",
                severity="medium",
                severity_si=SEVERITY_LABELS_SI["medium"],
                start_date=s_start.strftime("%Y-%m-%d"),
                end_date=s_end.strftime("%Y-%m-%d"),
                is_active=True,
                simple_explanation_si="නිවසේ හා රැකියාවේ වගකීම් වැඩි වන කාලයකි — විවේකය රැකගන්න.",
            )
        )
    elif sat_m in (3, 6, 11):
        sat_status = "favorable"
        sat_sum = f"සෙනසුරු {sat_r_si} රාශියේ සුබ ස්ථානයක ගමන් කරයි."
    else:
        sat_status = "balanced"
        sat_sum = f"සෙනසුරු {sat_r_si} රාශියේ සාමාන්‍ය ලෙස ගමන් කරයි."

    gochara_highlights.append(
        GocharaHighlight(
            planet_key="saturn",
            planet_si="ශනි (සෙනසුරු)",
            transit_rashi_id=sat_r,
            transit_rashi_si=sat_r_si,
            house_from_moon=sat_m,
            house_from_lagna=sat_l,
            status=sat_status,
            status_si=STATUS_LABELS_SI[sat_status],
            summary_si=sat_sum,
        )
    )

    # Jupiter
    jup_r, jup_m, jup_l = transits["jupiter"]
    jup_r_si = RASHIS[jup_r - 1]["si"]
    jup_status: StatusLevel = (
        "favorable"
        if jup_m in (2, 5, 7, 9, 11)
        else ("challenging" if jup_m in (6, 8, 12) else "balanced")
    )
    gochara_highlights.append(
        GocharaHighlight(
            planet_key="jupiter",
            planet_si="ගුරු (බ්‍රහස්පති)",
            transit_rashi_id=jup_r,
            transit_rashi_si=jup_r_si,
            house_from_moon=jup_m,
            house_from_lagna=jup_l,
            status=jup_status,
            status_si=STATUS_LABELS_SI[jup_status],
            summary_si=f"ගුරු {jup_r_si} රාශියේ (ජන්ම රාශියෙන් {jup_m} වැන්නේ) ගමන් කරයි.",
        )
    )

    # Rahu & Ketu
    rahu_r, rahu_m, rahu_l = transits["rahu"]
    rahu_r_si = RASHIS[rahu_r - 1]["si"]
    ketu_r, ketu_m, ketu_l = transits["ketu"]
    ketu_r_si = RASHIS[ketu_r - 1]["si"]

    if rahu_m in (1, 2, 7, 8, 12):
        r_start, r_end = _find_rashi_set_window("rahu", ref_date, {rahu_r}, max_years=3)
        rahu_status: StatusLevel = "challenging"
        detected_apalas.append(
            DetectedApala(
                code="rahu_gochara_apala",
                title_si="රාහු ගෝචර අපලය",
                planet_key="rahu",
                planet_si="රාහු",
                severity="medium",
                severity_si=SEVERITY_LABELS_SI["medium"],
                start_date=r_start.strftime("%Y-%m-%d"),
                end_date=r_end.strftime("%Y-%m-%d"),
                is_active=True,
                simple_explanation_si="හදිසි තීරණ සහ අනවශ්‍ය මුදල් ගනුදෙනු වලින් ප්‍රවේශම් වන්න.",
            )
        )
    elif rahu_m in (3, 6, 11):
        rahu_status = "favorable"
    else:
        rahu_status = "balanced"

    gochara_highlights.append(
        GocharaHighlight(
            planet_key="rahu",
            planet_si="රාහු",
            transit_rashi_id=rahu_r,
            transit_rashi_si=rahu_r_si,
            house_from_moon=rahu_m,
            house_from_lagna=rahu_l,
            status=rahu_status,
            status_si=STATUS_LABELS_SI[rahu_status],
            summary_si=f"රාහු {rahu_r_si} රාශියේ ({rahu_m} වැන්නේ) ගමන් කරයි.",
        )
    )

    ketu_status: StatusLevel = "challenging" if ketu_m in (1, 8, 12) else "balanced"
    gochara_highlights.append(
        GocharaHighlight(
            planet_key="ketu",
            planet_si="කේතු",
            transit_rashi_id=ketu_r,
            transit_rashi_si=ketu_r_si,
            house_from_moon=ketu_m,
            house_from_lagna=ketu_l,
            status=ketu_status,
            status_si=STATUS_LABELS_SI[ketu_status],
            summary_si=f"කේතු {ketu_r_si} රාශියේ ({ketu_m} වැන්නේ) ගමන් කරයි.",
        )
    )

    # Dasha Apala check
    if active_antar.lord_key in dusthana_lords and not any(
        a.planet_key == active_antar.lord_key for a in detected_apalas
    ):
        detected_apalas.append(
            DetectedApala(
                code=f"dasha_apala_{active_antar.lord_key}",
                title_si=f"{active_antar.lord_si} අතුරු දශා අපලය",
                planet_key=active_antar.lord_key,
                planet_si=active_antar.lord_si,
                severity="medium" if active_antar.lord_key in MALEFIC_PLANETS else "low",
                severity_si=SEVERITY_LABELS_SI[
                    "medium" if active_antar.lord_key in MALEFIC_PLANETS else "low"
                ],
                start_date=active_antar.start_date,
                end_date=active_antar.end_date,
                is_active=True,
                simple_explanation_si=(
                    f"{active_maha.lord_si} මහා දශාවේ {active_antar.lord_si} අතුරු දශාව තරමක් අභියෝගාත්මක බැවින් "
                    f"සැලසුම්සහගතව කටයුතු කරන්න."
                ),
            )
        )

    overall_status = _score_to_status(dasha_score + gochara_score)
    overall_status_si = STATUS_LABELS_SI[overall_status]
    current_dasha_label = f"{active_maha.lord_si} මහා දශාව — {active_antar.lord_si} අතුරු දශාව"

    if overall_status == "favorable":
        exec_summary = (
            f"ඔබේ හඳහනේ දශා ශේෂය සහ ජන්ම නැකත ({janma_nak_si} පාද {req.nakshatra_pada} — {moon_rashi_si} රාශිය) අනුව "
            f"ඔබ දැනට ගත කරන්නේ {overall_status_si}කි. "
            f"වර්තමාන {current_dasha_label} ඔබේ දියුණුවට හිතකර ලෙස බලපාන බැවින් අලුත් වැඩ, ඉගෙනීම් හා ඉතිරි කිරීම් සඳහා මෙය ඉතා සුදුසුයි."
        )
    elif overall_status == "challenging":
        apala_names = ", ".join(a.title_si for a in detected_apalas[:2]) or "ග්‍රහ අපල තත්ත්වයන්"
        exec_summary = (
            f"ඔබේ ජන්ම නැකත ({janma_nak_si} පාද {req.nakshatra_pada} — {moon_rashi_si} රාශිය) සහ දශා ශේෂය අනුව "
            f"ඔබ දැනට {overall_status_si}ක් ගත කරයි ({apala_names}). "
            f"වැඩ ප්‍රමාද හෝ අමතර වියදම් ඇතිවිය හැකි නමුත් කලබල නොවී පහත සරල බෝධි පූජා සහ පිරිත් භාවිතයෙන් අපල සමනය කරගත හැක."
        )
    else:
        exec_summary = (
            f"ඔබේ ජන්ම නැකත ({janma_nak_si} පාද {req.nakshatra_pada} — {moon_rashi_si} රාශිය) සහ දශා ශේෂය අනුව "
            f"දැනට ක්‍රියාත්මක {current_dasha_label} {overall_status_si}කි. "
            f"සුබ අවස්ථා මෙන්ම සුළු අභියෝගද මිශ්‍රව පවතින බැවින් සන්සුන්ව හා සැලසුම්සහගතව කටයුතු කිරීමෙන් යහපත් ප්‍රතිඵල ලැබේ."
        )

    # 12-Month Timeline
    horizon_end = ref_date + timedelta(days=365)
    cut_dates: Set[date] = {ref_date, horizon_end}
    for m in dasha.maha_dashas:
        for a in m.antardashas:
            a_end = datetime.strptime(a.end_date, "%Y-%m-%d").date()
            if ref_date < a_end < horizon_end:
                cut_dates.add(a_end)
    for q_days in (90, 180, 270):
        q_d = ref_date + timedelta(days=q_days)
        if all(abs((q_d - c).days) > 25 for c in cut_dates):
            cut_dates.add(q_d)

    sorted_cuts = sorted(cut_dates)
    timeline: List[TimelinePeriod] = []
    for i in range(len(sorted_cuts) - 1):
        seg_start, seg_end = sorted_cuts[i], sorted_cuts[i + 1]
        if (seg_end - seg_start).days < 10:
            continue
        mid_d = seg_start + timedelta(days=(seg_end - seg_start).days // 2)
        seg_gochara, _ = _evaluate_gochara_at_date(mid_d, moon_rashi_id, lagna_rashi_id)
        seg_antar_lord_si, seg_antar_key = active_antar.lord_si, active_antar.lord_key
        for m in dasha.maha_dashas:
            for a in m.antardashas:
                a_s = datetime.strptime(a.start_date, "%Y-%m-%d").date()
                a_e = datetime.strptime(a.end_date, "%Y-%m-%d").date()
                if a_s <= mid_d < a_e:
                    seg_antar_lord_si, seg_antar_key = a.lord_si, a.lord_key
                    break
        seg_d_score = 0.8 if seg_antar_key in BENEFIC_PLANETS else (-0.8 if seg_antar_key in dusthana_lords else 0.0)
        seg_status = _score_to_status(seg_gochara + seg_d_score)
        timeline.append(
            TimelinePeriod(
                label_si=f"{seg_antar_lord_si} අතුරු දශා කාලය",
                start_date=seg_start.strftime("%Y-%m-%d"),
                end_date=seg_end.strftime("%Y-%m-%d"),
                status=seg_status,
                status_si=STATUS_LABELS_SI[seg_status],
                reason_si=(
                    f"{seg_antar_lord_si} අතුරු දශාව සහ හිතකර ග්‍රහ පිහිටීම නිසා දියුණුවට සුබයි."
                    if seg_status == "favorable"
                    else (
                        f"{seg_antar_lord_si} අතුරු දශාව සහ අපල බලපෑම් නිසා ප්‍රවේශම් වන්න."
                        if seg_status == "challenging"
                        else f"{seg_antar_lord_si} අතුරු දශාව යටතේ සුබ අසුබ මිශ්‍ර කාලයකි."
                    )
                ),
                advice_si=(
                    "වැදගත් තීරණ හා නව ආරම්භයන් සඳහා යෝග්‍යයි."
                    if seg_status == "favorable"
                    else (
                        "අවදානම් වළක්වා ආගමික වතාවත් වලින් ආරක්ෂා වන්න."
                        if seg_status == "challenging"
                        else "සැලසුම්සහගතව එදිනෙදා කටයුතු කරගෙන යන්න."
                    )
                ),
            )
        )

    # 4 Life Areas
    career_st: StatusLevel = "favorable" if jup_status == "favorable" and overall_status != "challenging" else ("challenging" if sat_status == "challenging" else "balanced")
    finance_st: StatusLevel = "favorable" if jup_status == "favorable" and sat_status != "challenging" else ("challenging" if sat_status == "challenging" or rahu_status == "challenging" else "balanced")
    family_st: StatusLevel = "favorable" if jup_status == "favorable" else ("challenging" if rahu_status == "challenging" else "balanced")
    health_st: StatusLevel = "challenging" if sat_status == "challenging" or ketu_status == "challenging" else ("favorable" if overall_status == "favorable" else "balanced")

    life_areas = [
        LifeAreaGuidance(
            key="career",
            title_si="අධ්‍යාපනය සහ රැකියාව",
            status=career_st,
            status_si=STATUS_LABELS_SI[career_st],
            what_to_expect_si=(
                ["රැකියාවේ හා අධ්‍යාපන කටයුතු වල යහපත් ප්‍රගතියක් බලාපොරොත්තු විය හැක."]
                if career_st == "favorable"
                else ["වගකීම් වැඩි වීමට හෝ වැඩ ප්‍රමාද වීමට ඉඩ ඇති බැවින් ඉවසීමෙන් කටයුතු කරන්න."]
            ),
            what_to_avoid_si=["හදිසියේ රැකියා වෙනස් කිරීම හෝ ප්‍රධානීන් සමඟ ගැටුම් ඇති කර ගැනීමෙන් වළකින්න."],
        ),
        LifeAreaGuidance(
            key="finance",
            title_si="මුදල් සහ ආර්ථිකය",
            status=finance_st,
            status_si=STATUS_LABELS_SI[finance_st],
            what_to_expect_si=(
                ["ආදායම් ස්ථාවර වන අතර ඉතිරි කිරීම් සඳහා අවස්ථාව ලැබේ."]
                if finance_st == "favorable"
                else ["නොසිතූ වියදම් ඇතිවිය හැකි බැවින් අයවැය පාලනය වැදගත්."]
            ),
            what_to_avoid_si=["අධික අවදානම් ආයෝජන සහ ඇපකරුවන් වීමෙන් වළකින්න."],
        ),
        LifeAreaGuidance(
            key="family",
            title_si="පවුල් ජීවිතය සහ ආදරය",
            status=family_st,
            status_si=STATUS_LABELS_SI[family_st],
            what_to_expect_si=(
                ["පවුලේ සමගිය හා අන්‍යෝන්‍ය අවබෝධය වර්ධනය වේ."]
                if family_st == "favorable"
                else ["කුඩා කරුණු නිසා සුළු සිත් අමනාපකම් ඇතිවිය හැක — සන්සුන්ව කතාබහ කරන්න."]
            ),
            what_to_avoid_si=["කෝපයෙන් කතා කිරීම සහ කේළාම් විශ්වාස කිරීමෙන් වළකින්න."],
        ),
        LifeAreaGuidance(
            key="health",
            title_si="සෞඛ්‍යය",
            status=health_st,
            status_si=STATUS_LABELS_SI[health_st],
            what_to_expect_si=(
                ["සාමාන්‍යයෙන් යහපත් ශාරීරික සුවයක් පවතී."]
                if health_st == "favorable"
                else ["වෙහෙස, නින්ද අඩු වීම හෝ සන්ධි/කොන්දේ අමාරු ගැන සැලකිලිමත් වන්න."]
            ),
            what_to_avoid_si=["රාත්‍රී නිදි වැරීම සහ අවිධිමත් ආහාර රටා වලින් වළකින්න."],
        ),
    ]

    remedies: List[RemedyGuidance] = []
    seen_p: Set[str] = set()
    for apala in detected_apalas:
        if apala.planet_key not in seen_p:
            seen_p.add(apala.planet_key)
            remedies.append(_build_remedy_for(apala.planet_key, apala.title_si))
    if not remedies:
        remedies.append(_build_remedy_for("general", "සාමාන්‍ය ආශිර්වාද පිළියම්"))

    return PredictionSummaryResponse(
        name=req.name,
        reference_date=ref_str,
        lagna_si=lagna_si,
        moon_rashi_si=moon_rashi_si,
        janma_nakshatra_si=f"{janma_nak_si} (පාද {req.nakshatra_pada})",
        overall_status=overall_status,
        overall_status_si=overall_status_si,
        executive_summary_si=exec_summary,
        ai_polished=False,
        current_dasha_label_si=current_dasha_label,
        current_maha_period=f"{active_maha.start_date} – {active_maha.end_date}",
        current_antar_period=f"{active_antar.start_date} – {active_antar.end_date}",
        gochara_highlights=gochara_highlights,
        detected_apalas=detected_apalas,
        timeline=timeline,
        life_areas=life_areas,
        remedies=remedies,
    )
