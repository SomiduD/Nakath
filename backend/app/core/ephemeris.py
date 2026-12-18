"""
Swiss Ephemeris Sidereal Calculation Engine (Lahiri Ayanamsa).
100% accurate planetary longitudes, Lagna (Ascendant), Navamsa (D9),
Nakshatra Pada, and Sri Lankan 12-house chart generation.
"""

from datetime import datetime
from typing import List, Tuple
import swisseph as swe

from app.core.timezone_sl import get_sri_lanka_utc_offset
from app.data.sinhala_constants import (
    DIGNITY_SINHALA,
    NAKSHATRAS,
    PLANET_DIGNITY,
    PLANET_ORDER,
    PLANETS,
    RASHIS,
)
from app.data.sri_lanka_cities import get_city_by_id
from app.data.sri_lanka_hospitals import get_hospital_by_id
from app.models.horoscope import (
    DMS,
    HoroscopeRequest,
    HoroscopeResponse,
    HouseChartCell,
    LagnaInfo,
    LocationMeta,
    PlanetPosition,
    TimezoneMeta,
)

# Configure Swiss Ephemeris to Lahiri (Chitrapaksha) Ayanamsa — standard in Sri Lanka
swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)

NAKSHATRA_SPAN = 360.0 / 27.0  # 13°20' = 13.333333333333334°
PADA_SPAN = 360.0 / 108.0      # 3°20'  = 3.3333333333333335°


def format_dms(deg: float) -> DMS:
    """Convert decimal degrees into degrees, arcminutes, arcseconds."""
    total_seconds = round(abs(deg) * 3600)
    d = total_seconds // 3600
    rem = total_seconds % 3600
    m = rem // 60
    s = rem % 60
    return DMS(
        degrees=int(d),
        minutes=int(m),
        seconds=int(s),
        formatted=f"{int(d):02d}° {int(m):02d}' {int(s):02d}\"",
    )


def longitude_to_rashi(longitude: float) -> Tuple[int, float]:
    """Return 1-based Rashi ID (1=Mesha..12=Meena) and degree within sign [0, 30)."""
    norm = longitude % 360.0
    rashi_id = int(norm // 30.0) + 1
    deg_in_rashi = norm % 30.0
    return rashi_id, deg_in_rashi


def longitude_to_navamsa_rashi(longitude: float) -> int:
    """
    Calculate Navamsa (D9) Rashi ID (1..12).
    Mathematically equivalent to the classical Vedic Fire/Earth/Air/Water rule:
    108 equal padas of 3°20' cycling continuously from Mesha (1).
    """
    norm = longitude % 360.0
    total_pada_index = int(norm // PADA_SPAN)  # 0..107
    return (total_pada_index % 12) + 1


def longitude_to_nakshatra(longitude: float) -> Tuple[int, int]:
    """Return 1-based Nakshatra ID (1..27) and 1-based Pada (1..4)."""
    norm = longitude % 360.0
    nak_idx = int(norm // NAKSHATRA_SPAN)  # 0..26
    deg_in_nak = norm - (nak_idx * NAKSHATRA_SPAN)
    pada = int(deg_in_nak // PADA_SPAN) + 1
    if pada > 4:
        pada = 4
    return nak_idx + 1, pada


def get_planet_dignity(planet_key: str, rashi_id: int) -> Tuple[str, str]:
    """Determine planetary dignity (Exalted, Own, Debilitated, Neutral)."""
    rules = PLANET_DIGNITY.get(planet_key)
    if not rules:
        return "neutral", DIGNITY_SINHALA["neutral"]
    if rashi_id == rules["exalted"]:
        return "exalted", DIGNITY_SINHALA["exalted"]
    if rashi_id == rules["debilitated"]:
        return "debilitated", DIGNITY_SINHALA["debilitated"]
    if rashi_id in rules["own"]:
        return "own", DIGNITY_SINHALA["own"]
    return "neutral", DIGNITY_SINHALA["neutral"]


def compute_julian_day_ut(utc_dt: datetime) -> float:
    """Compute Julian Day in Universal Time (UT) for Swiss Ephemeris."""
    ut_hours = (
        utc_dt.hour
        + utc_dt.minute / 60.0
        + (utc_dt.second + utc_dt.microsecond / 1_000_000.0) / 3600.0
    )
    return swe.julday(utc_dt.year, utc_dt.month, utc_dt.day, ut_hours, swe.GREG_CAL)


def calculate_horoscope(req: HoroscopeRequest) -> HoroscopeResponse:
    """
    Compute complete Sri Lankan Vedic Horoscope (Lagna & Navamsa charts + Graha Sphuta).
    """
    # 1. Resolve location (Hospital, City, or Exact Custom Coordinates)
    city = get_city_by_id(req.city_id) if req.city_id else None
    hospital = get_hospital_by_id(req.city_id) if (req.city_id and city is None) else None

    if req.latitude is not None and req.longitude is not None:
        lat = req.latitude
        lon = req.longitude
        custom_label = (req.location_name or "").strip()
        if hospital is not None:
            name_en = custom_label or hospital["name_en"]
            name_si = custom_label or hospital["name_si"]
            district_si = hospital["district_si"]
        elif city is not None:
            name_en = custom_label or city["name_en"]
            name_si = custom_label or city["name_si"]
            district_si = city["district_si"]
        else:
            name_en = custom_label or f"Custom ({lat:.4f}°N, {lon:.4f}°E)"
            name_si = custom_label or f"ඛණ්ඩාංක ({lat:.4f}°N, {lon:.4f}°E)"
            district_si = None
        loc_meta = LocationMeta(
            city_id=req.city_id if (city or hospital) else None,
            name_en=name_en,
            name_si=name_si,
            district_si=district_si,
            latitude=lat,
            longitude=lon,
        )
    elif hospital is not None:
        lat = hospital["latitude"]
        lon = hospital["longitude"]
        loc_meta = LocationMeta(
            city_id=hospital["id"],
            name_en=hospital["name_en"],
            name_si=hospital["name_si"],
            district_si=hospital["district_si"],
            latitude=lat,
            longitude=lon,
        )
    elif city is not None:
        lat = city["latitude"]
        lon = city["longitude"]
        loc_meta = LocationMeta(
            city_id=city["id"],
            name_en=city["name_en"],
            name_si=city["name_si"],
            district_si=city["district_si"],
            latitude=lat,
            longitude=lon,
        )
    else:
        raise ValueError(f"Unknown Sri Lankan city/hospital ID: {req.city_id}")

    # 2. Resolve historical Sri Lankan timezone (1940-2006+ exact offsets)
    local_dt = datetime(req.year, req.month, req.day, req.hour, req.minute, req.second)
    tz_res = get_sri_lanka_utc_offset(local_dt)
    jd_ut = compute_julian_day_ut(tz_res.utc_dt)

    # 3. Ensure Lahiri Ayanamsa is active & read exact Ayanamsa value
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    ayanamsa_deg = swe.get_ayanamsa_ut(jd_ut)

    # 4. Calculate Sidereal Ascendant (Lagna)
    # Whole Sign house system ('W') with FLG_SIDEREAL gives exact Sidereal Ascendant in ascmc[0]
    _cusps, ascmc = swe.houses_ex(jd_ut, lat, lon, b"W", swe.FLG_SIDEREAL)
    lagna_lon = ascmc[0] % 360.0
    lagna_rashi_id, lagna_deg_in_rashi = longitude_to_rashi(lagna_lon)
    lagna_navamsa_id = longitude_to_navamsa_rashi(lagna_lon)
    lagna_nak_id, lagna_nak_pada = longitude_to_nakshatra(lagna_lon)

    lagna_rashi = RASHIS[lagna_rashi_id - 1]
    lagna_nav_rashi = RASHIS[lagna_navamsa_id - 1]
    lagna_nak = NAKSHATRAS[lagna_nak_id - 1]

    lagna_info = LagnaInfo(
        longitude=round(lagna_lon, 6),
        degree_in_rashi=round(lagna_deg_in_rashi, 6),
        dms_in_rashi=format_dms(lagna_deg_in_rashi),
        rashi_id=lagna_rashi_id,
        rashi_en=lagna_rashi["en"],
        rashi_si=lagna_rashi["si"],
        lord=lagna_rashi["lord"],
        navamsa_rashi_id=lagna_navamsa_id,
        navamsa_rashi_en=lagna_nav_rashi["en"],
        navamsa_rashi_si=lagna_nav_rashi["si"],
        nakshatra_id=lagna_nak_id,
        nakshatra_en=lagna_nak["en"],
        nakshatra_si=lagna_nak["si"],
        nakshatra_pada=lagna_nak_pada,
    )

    # 5. Calculate Planetary Longitudes (Sidereal Lahiri)
    calc_flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
    rahu_swe_id = swe.TRUE_NODE if req.node_type == "true" else swe.MEAN_NODE

    planets_out: List[PlanetPosition] = []
    rahu_lon = 0.0
    rahu_speed = 0.0
    moon_rashi_si = ""
    janma_nak_si = ""
    janma_nak_pada = 1

    for key in PLANET_ORDER:
        p_info = PLANETS[key]
        if key == "ketu":
            p_lon = (rahu_lon + 180.0) % 360.0
            p_speed = rahu_speed
        else:
            swe_id = rahu_swe_id if key == "rahu" else p_info["swe_id"]
            xx, _ret = swe.calc_ut(jd_ut, swe_id, calc_flags)
            p_lon = xx[0] % 360.0
            p_speed = xx[3]
            if key == "rahu":
                rahu_lon = p_lon
                rahu_speed = p_speed

        rashi_id, deg_in_rashi = longitude_to_rashi(p_lon)
        nav_rashi_id = longitude_to_navamsa_rashi(p_lon)
        nak_id, nak_pada = longitude_to_nakshatra(p_lon)

        house_num = ((rashi_id - lagna_rashi_id) % 12) + 1
        nav_house_num = ((nav_rashi_id - lagna_navamsa_id) % 12) + 1

        rashi_meta = RASHIS[rashi_id - 1]
        nav_meta = RASHIS[nav_rashi_id - 1]
        nak_meta = NAKSHATRAS[nak_id - 1]
        dignity, dignity_si = get_planet_dignity(key, rashi_id)

        # Sun and Moon are never retrograde; Rahu/Ketu are naturally retrograde
        is_retro = (p_speed < 0) if key not in ("sun", "moon") else False

        if key == "moon":
            moon_rashi_si = rashi_meta["si"]
            janma_nak_si = nak_meta["si"]
            janma_nak_pada = nak_pada

        planets_out.append(
            PlanetPosition(
                key=key,
                name_en=p_info["en"],
                name_si=p_info["si"],
                abbr_si=p_info["si_abbr"],
                longitude=round(p_lon, 6),
                degree_in_rashi=round(deg_in_rashi, 6),
                dms_in_rashi=format_dms(deg_in_rashi),
                rashi_id=rashi_id,
                rashi_en=rashi_meta["en"],
                rashi_si=rashi_meta["si"],
                house=house_num,
                navamsa_rashi_id=nav_rashi_id,
                navamsa_rashi_en=nav_meta["en"],
                navamsa_rashi_si=nav_meta["si"],
                navamsa_house=nav_house_num,
                nakshatra_id=nak_id,
                nakshatra_en=nak_meta["en"],
                nakshatra_si=nak_meta["si"],
                nakshatra_lord=nak_meta["lord"],
                nakshatra_pada=nak_pada,
                speed=round(p_speed, 6),
                is_retrograde=is_retro,
                dignity=dignity,
                dignity_si=dignity_si,
            )
        )

    # 6. Build 12-house Lagna Chart & Navamsa Chart data structures
    lagna_chart: List[HouseChartCell] = []
    navamsa_chart: List[HouseChartCell] = []

    for house in range(1, 13):
        l_rashi_id = ((lagna_rashi_id - 1 + house - 1) % 12) + 1
        l_rashi = RASHIS[l_rashi_id - 1]
        l_planets = [
            {
                "key": p.key,
                "abbr_si": p.abbr_si,
                "name_si": p.name_si,
                "is_retrograde": p.is_retrograde,
            }
            for p in planets_out
            if p.house == house
        ]
        lagna_chart.append(
            HouseChartCell(
                house=house,
                rashi_id=l_rashi_id,
                rashi_en=l_rashi["en"],
                rashi_si=l_rashi["si"],
                rashi_short_si=l_rashi["si_short"],
                planets=l_planets,
            )
        )

        n_rashi_id = ((lagna_navamsa_id - 1 + house - 1) % 12) + 1
        n_rashi = RASHIS[n_rashi_id - 1]
        n_planets = [
            {
                "key": p.key,
                "abbr_si": p.abbr_si,
                "name_si": p.name_si,
                "is_retrograde": p.is_retrograde,
            }
            for p in planets_out
            if p.navamsa_house == house
        ]
        navamsa_chart.append(
            HouseChartCell(
                house=house,
                rashi_id=n_rashi_id,
                rashi_en=n_rashi["en"],
                rashi_si=n_rashi["si"],
                rashi_short_si=n_rashi["si_short"],
                planets=n_planets,
            )
        )

    return HoroscopeResponse(
        name=req.name,
        julian_day_ut=round(jd_ut, 6),
        ayanamsa_name="Lahiri (Chitrapaksha)",
        ayanamsa_degrees=round(ayanamsa_deg, 6),
        ayanamsa_dms=format_dms(ayanamsa_deg),
        node_type=req.node_type,
        timezone=TimezoneMeta(
            offset_minutes=tz_res.offset_minutes,
            offset_str=tz_res.offset_str,
            period_en=tz_res.period_en,
            period_si=tz_res.period_si,
            local_iso=tz_res.local_dt.isoformat(),
            utc_iso=tz_res.utc_dt.isoformat(),
        ),
        location=loc_meta,
        lagna=lagna_info,
        moon_rashi_si=moon_rashi_si,
        janma_nakshatra_si=janma_nak_si,
        janma_nakshatra_pada=janma_nak_pada,
        planets=planets_out,
        lagna_chart=lagna_chart,
        navamsa_chart=navamsa_chart,
    )
