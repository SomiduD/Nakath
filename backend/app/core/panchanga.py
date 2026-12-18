"""
Swiss Ephemeris Daily Panchanga & Personalized Nakath Engine.
100% accurate Sri Lankan Sunrise/Sunset, Tithi, Vara, Nakshatra, Yoga, Karana
(with exact end-time root-finding), Rahu Kalaya, Maru Sitina Dishawa,
Subha Hora, and Tarabala + Chandrabala Personalized Nakath.
"""

from datetime import datetime, timedelta, timezone
from typing import Callable, List, Tuple
import swisseph as swe

from app.core.ephemeris import (
    NAKSHATRA_SPAN,
    calculate_horoscope,
    compute_julian_day_ut,
    longitude_to_nakshatra,
    longitude_to_rashi,
)
from app.core.timezone_sl import get_sri_lanka_utc_offset
from app.data.panchanga_constants import (
    FIXED_KARANAS,
    HORA_QUALITY,
    HORA_SEQUENCE,
    MOVABLE_KARANAS,
    RIKTA_TITHIS,
    TARABALA_TABLE,
    TITHI_BASE_EN,
    TITHI_BASE_SI,
    VARAS,
    YOGAS,
)
from app.data.sinhala_constants import NAKSHATRAS, PLANETS, RASHIS
from app.data.sri_lanka_cities import get_city_by_id
from app.data.sri_lanka_hospitals import get_hospital_by_id
from app.models.horoscope import HoroscopeRequest
from app.models.panchanga import (
    ChandrabalaResult,
    HoraSlot,
    KaranaInfo,
    MaruInfo,
    NakshatraPanchangaInfo,
    PanchangaRequest,
    PanchangaResponse,
    PersonalizedNakathRequest,
    PersonalizedNakathResponse,
    RecommendedWindow,
    TarabalaResult,
    TimeWindow,
    TithiInfo,
    VaraPanchangaInfo,
    YogaInfo,
)

# Ensure Lahiri Ayanamsa is active
swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
SIDEREAL_FLAGS = swe.FLG_SWIEPH | swe.FLG_SIDEREAL


def _jd_ut_to_local_dt(jd_ut: float, offset_minutes: int) -> datetime:
    """Convert Julian Day UT to timezone-aware local datetime."""
    year, month, day, hour_float = swe.revjul(jd_ut, swe.GREG_CAL)
    total_seconds = round(hour_float * 3600)
    base_utc = datetime(year, month, day, 0, 0, 0, tzinfo=timezone.utc) + timedelta(
        seconds=total_seconds
    )
    tz = timezone(timedelta(minutes=offset_minutes))
    return base_utc.astimezone(tz)


def _sun_moon_sidereal(jd_ut: float) -> Tuple[float, float]:
    """Return sidereal (Lahiri) longitudes of Sun and Moon in [0, 360)."""
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    sun_xx, _ = swe.calc_ut(jd_ut, swe.SUN, SIDEREAL_FLAGS)
    moon_xx, _ = swe.calc_ut(jd_ut, swe.MOON, SIDEREAL_FLAGS)
    return sun_xx[0] % 360.0, moon_xx[0] % 360.0


def _find_crossing_jd(
    jd_start: float,
    angle_fn: Callable[[float], float],
    span_deg: float,
    max_search_days: float = 2.0,
) -> float:
    """
    Find exact Julian Day UT when a monotonically increasing angular quantity
    `angle_fn(jd)` (in [0, 360)) crosses into the next discrete bucket of width `span_deg`.
    Uses bracket expansion + bisection for < 2 second precision.
    """
    start_val = angle_fn(jd_start) % 360.0
    start_bucket = int(start_val // span_deg)

    # Step forward in 1-hour increments until bucket changes
    step = 1.0 / 24.0
    lo = jd_start
    hi = jd_start + step
    while hi - jd_start <= max_search_days:
        cur_bucket = int((angle_fn(hi) % 360.0) // span_deg)
        if cur_bucket != start_bucket:
            break
        lo = hi
        hi += step

    # Binary search between lo and hi (24 iterations -> ~0.2 seconds precision)
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        mid_bucket = int((angle_fn(mid) % 360.0) // span_deg)
        if mid_bucket == start_bucket:
            lo = mid
        else:
            hi = mid

    return hi


def _compute_sunrise_sunset(
    year: int, month: int, day: int, lat: float, lon: float, elev: float, offset_minutes: int
) -> Tuple[float, float, float]:
    """
    Compute exact JD UT for today's sunrise, today's sunset, and next day's sunrise
    using Swiss Ephemeris `swe.rise_trans`.
    """
    # Start searching from local midnight (00:00) converted to UT
    tz = timezone(timedelta(minutes=offset_minutes))
    local_midnight = datetime(year, month, day, 0, 0, 0, tzinfo=tz)
    jd_midnight_ut = compute_julian_day_ut(local_midnight.astimezone(timezone.utc))

    geopos = (lon, lat, elev)
    # Apparent sunrise/sunset (upper limb + atmospheric refraction)
    _res1, rise_tret = swe.rise_trans(
        jd_midnight_ut, swe.SUN, swe.CALC_RISE, geopos, 1013.25, 28.0, swe.FLG_SWIEPH
    )
    jd_sunrise = rise_tret[0]

    _res2, set_tret = swe.rise_trans(
        jd_sunrise, swe.SUN, swe.CALC_SET, geopos, 1013.25, 28.0, swe.FLG_SWIEPH
    )
    jd_sunset = set_tret[0]

    _res3, next_rise_tret = swe.rise_trans(
        jd_sunset, swe.SUN, swe.CALC_RISE, geopos, 1013.25, 28.0, swe.FLG_SWIEPH
    )
    jd_next_sunrise = next_rise_tret[0]

    return jd_sunrise, jd_sunset, jd_next_sunrise


def _windows_overlap(a_start: float, a_end: float, b_start: float, b_end: float) -> bool:
    return a_start < b_end and b_start < a_end


def calculate_panchanga(req: PanchangaRequest) -> PanchangaResponse:
    """Compute complete Sri Lankan Daily Panchanga, Rahu Kalaya, Maru & 24 Horas."""
    city = get_city_by_id(req.city_id) if req.city_id else None
    hospital = get_hospital_by_id(req.city_id) if (req.city_id and city is None) else None
    if req.latitude is not None and req.longitude is not None:
        lat, lon, elev = req.latitude, req.longitude, 10.0
        loc_en = (hospital["name_en"] if hospital else (city["name_en"] if city else f"Custom ({lat:.4f}, {lon:.4f})"))
        loc_si = (hospital["name_si"] if hospital else (city["name_si"] if city else f"ඛණ්ඩාංක ({lat:.4f}, {lon:.4f})"))
    elif hospital is not None:
        lat, lon, elev = hospital["latitude"], hospital["longitude"], float(hospital["elevation_m"])
        loc_en, loc_si = hospital["name_en"], hospital["name_si"]
    elif city is not None:
        lat, lon, elev = city["latitude"], city["longitude"], float(city["elevation_m"])
        loc_en, loc_si = city["name_en"], city["name_si"]
    else:
        raise ValueError(f"Unknown Sri Lankan city/hospital ID: {req.city_id}")

    # Resolve historical Sri Lankan timezone for this date
    noon_local = datetime(req.year, req.month, req.day, 12, 0, 0)
    tz_res = get_sri_lanka_utc_offset(noon_local)
    offset_min = tz_res.offset_minutes

    # Exact local sunrise, sunset, next sunrise
    jd_sunrise, jd_sunset, jd_next_sunrise = _compute_sunrise_sunset(
        req.year, req.month, req.day, lat, lon, elev, offset_min
    )
    sunrise_dt = _jd_ut_to_local_dt(jd_sunrise, offset_min)
    sunset_dt = _jd_ut_to_local_dt(jd_sunset, offset_min)
    next_sunrise_dt = _jd_ut_to_local_dt(jd_next_sunrise, offset_min)

    # Reference time for Panchanga limbs: user-specified time or local Sunrise (Udaya Panchanga)
    if req.hour is not None:
        ref_local = datetime(req.year, req.month, req.day, req.hour, req.minute or 0, 0)
        ref_tz = get_sri_lanka_utc_offset(ref_local)
        jd_ref = compute_julian_day_ut(ref_tz.utc_dt)
        ref_dt = ref_tz.local_dt
    else:
        jd_ref = jd_sunrise
        ref_dt = sunrise_dt

    sun_lon, moon_lon = _sun_moon_sidereal(jd_ref)
    sun_rashi_id, _ = longitude_to_rashi(sun_lon)
    moon_rashi_id, _ = longitude_to_rashi(moon_lon)

    # 1. Vara (Weekday — Python Monday=0..Sunday=6 -> convert to Sunday=0..Saturday=6)
    weekday_sun0 = (datetime(req.year, req.month, req.day).weekday() + 1) % 7
    vara_meta = VARAS[weekday_sun0]
    vara_info = VaraPanchangaInfo(
        weekday_sun0=weekday_sun0,
        name_en=vara_meta["en"],
        name_si=vara_meta["si"],
        lord_key=vara_meta["lord_key"],
        lord_si=vara_meta["lord_si"],
    )

    # 2. Tithi (12° lunar-solar elongation)
    def tithi_angle(jd: float) -> float:
        s, m = _sun_moon_sidereal(jd)
        return (m - s) % 360.0

    tithi_diff = (moon_lon - sun_lon) % 360.0
    tithi_num = int(tithi_diff // 12.0) + 1  # 1..30
    is_shukla = tithi_num <= 15
    paksha_en = "Shukla Paksha" if is_shukla else "Krishna Paksha"
    paksha_si = "පුර පක්ෂය" if is_shukla else "අව පක්ෂය"
    paksha_prefix_si = "පුර" if is_shukla else "අව"

    if tithi_num == 30:
        tithi_en = "Amavasya"
        tithi_si = "අමාවක"
        full_tithi_si = "අමාවක"
    elif tithi_num == 15:
        tithi_en = "Purnima"
        tithi_si = "පසළොස්වක"
        full_tithi_si = "පුර පසළොස්වක"
    else:
        idx15 = (tithi_num - 1) % 15
        tithi_en = TITHI_BASE_EN[idx15]
        tithi_si = TITHI_BASE_SI[idx15]
        full_tithi_si = f"{paksha_prefix_si} {tithi_si}"

    jd_tithi_end = _find_crossing_jd(jd_ref, tithi_angle, 12.0)
    tithi_end_dt = _jd_ut_to_local_dt(jd_tithi_end, offset_min)

    tithi_info = TithiInfo(
        number=tithi_num,
        paksha_en=paksha_en,
        paksha_si=paksha_si,
        name_en=tithi_en,
        name_si=tithi_si,
        full_name_si=full_tithi_si,
        is_auspicious=tithi_num not in RIKTA_TITHIS,
        ends_at_time=tithi_end_dt.strftime("%H:%M"),
        ends_at_iso=tithi_end_dt.isoformat(),
    )

    # 3. Nakshatra (Moon's sidereal longitude / 13°20')
    def moon_angle(jd: float) -> float:
        _, m = _sun_moon_sidereal(jd)
        return m

    nak_id, nak_pada = longitude_to_nakshatra(moon_lon)
    nak_meta = NAKSHATRAS[nak_id - 1]
    jd_nak_end = _find_crossing_jd(jd_ref, moon_angle, NAKSHATRA_SPAN)
    nak_end_dt = _jd_ut_to_local_dt(jd_nak_end, offset_min)

    nakshatra_info = NakshatraPanchangaInfo(
        id=nak_id,
        name_en=nak_meta["en"],
        name_si=nak_meta["si"],
        pada=nak_pada,
        lord_key=nak_meta["lord"],
        lord_si=PLANETS[nak_meta["lord"]]["si"],
        ends_at_time=nak_end_dt.strftime("%H:%M"),
        ends_at_iso=nak_end_dt.isoformat(),
    )

    # 4. Yoga ((Sun + Moon) % 360 / 13°20')
    def yoga_angle(jd: float) -> float:
        s, m = _sun_moon_sidereal(jd)
        return (s + m) % 360.0

    yoga_idx = int(yoga_angle(jd_ref) // NAKSHATRA_SPAN)  # 0..26
    yoga_meta = YOGAS[yoga_idx]
    jd_yoga_end = _find_crossing_jd(jd_ref, yoga_angle, NAKSHATRA_SPAN)
    yoga_end_dt = _jd_ut_to_local_dt(jd_yoga_end, offset_min)

    yoga_info = YogaInfo(
        id=int(yoga_meta["id"]),
        name_en=str(yoga_meta["en"]),
        name_si=str(yoga_meta["si"]),
        is_auspicious=bool(yoga_meta["auspicious"]),
        ends_at_time=yoga_end_dt.strftime("%H:%M"),
        ends_at_iso=yoga_end_dt.isoformat(),
    )

    # 5. Karana (half-tithi = 6°)
    karana_slot = int(tithi_diff // 6.0)  # 0..59
    if karana_slot in FIXED_KARANAS:
        k_meta = FIXED_KARANAS[karana_slot]
    else:
        k_meta = MOVABLE_KARANAS[(karana_slot - 1) % 7]

    jd_karana_end = _find_crossing_jd(jd_ref, tithi_angle, 6.0)
    karana_end_dt = _jd_ut_to_local_dt(jd_karana_end, offset_min)

    karana_info = KaranaInfo(
        slot=karana_slot,
        name_en=str(k_meta["en"]),
        name_si=str(k_meta["si"]),
        is_auspicious=bool(k_meta["auspicious"]),
        ends_at_time=karana_end_dt.strftime("%H:%M"),
        ends_at_iso=karana_end_dt.isoformat(),
    )

    # 6. Rahu Kalaya (Day & Night — exact 1/8th of local sunrise-to-sunset & sunset-to-next-sunrise)
    seg = vara_meta["rahu_segment"]  # 1..8
    day_part = (jd_sunset - jd_sunrise) / 8.0
    rahu_day_start_jd = jd_sunrise + (seg - 1) * day_part
    rahu_day_end_jd = jd_sunrise + seg * day_part
    rd_s = _jd_ut_to_local_dt(rahu_day_start_jd, offset_min)
    rd_e = _jd_ut_to_local_dt(rahu_day_end_jd, offset_min)
    rahu_day = TimeWindow(
        start_time=rd_s.strftime("%H:%M"),
        end_time=rd_e.strftime("%H:%M"),
        start_iso=rd_s.isoformat(),
        end_iso=rd_e.isoformat(),
    )

    night_part = (jd_next_sunrise - jd_sunset) / 8.0
    rahu_night_start_jd = jd_sunset + (seg - 1) * night_part
    rahu_night_end_jd = jd_sunset + seg * night_part
    rn_s = _jd_ut_to_local_dt(rahu_night_start_jd, offset_min)
    rn_e = _jd_ut_to_local_dt(rahu_night_end_jd, offset_min)
    rahu_night = TimeWindow(
        start_time=rn_s.strftime("%H:%M"),
        end_time=rn_e.strftime("%H:%M"),
        start_iso=rn_s.isoformat(),
        end_iso=rn_e.isoformat(),
    )

    # 7. Maru Sitina Dishawa
    maru_info = MaruInfo(
        direction_en=vara_meta["maru_direction_en"],
        direction_si=vara_meta["maru_direction_si"],
        safe_direction_si=vara_meta["safe_direction_si"],
        advice_si=(
            f"{vara_meta['si']} දින මරු {vara_meta['maru_direction_si']} දිශාවේ සිටී. "
            f"සුභ ගමන් හා නැකැත් ආරම්භයේදී {vara_meta['maru_direction_si']} දිශාව බලා පිටත් නොවන්න."
        ),
    )

    # 8. 24 Horas (12 Day + 12 Night) & Subha Horas
    start_hora_idx = HORA_SEQUENCE.index(vara_meta["lord_key"])
    day_hora_len = (jd_sunset - jd_sunrise) / 12.0
    night_hora_len = (jd_next_sunrise - jd_sunset) / 12.0

    horas: List[HoraSlot] = []
    for i in range(24):
        lord_key = HORA_SEQUENCE[(start_hora_idx + i) % 7]
        lord_si = PLANETS[lord_key]["si"]
        hq = HORA_QUALITY[lord_key]
        if i < 12:
            h_start_jd = jd_sunrise + i * day_hora_len
            h_end_jd = jd_sunrise + (i + 1) * day_hora_len
            period = "day"
            period_si = "දිවා"
            overlaps_rahu = _windows_overlap(
                h_start_jd, h_end_jd, rahu_day_start_jd, rahu_day_end_jd
            )
        else:
            ni = i - 12
            h_start_jd = jd_sunset + ni * night_hora_len
            h_end_jd = jd_sunset + (ni + 1) * night_hora_len
            period = "night"
            period_si = "රාත්‍රී"
            overlaps_rahu = _windows_overlap(
                h_start_jd, h_end_jd, rahu_night_start_jd, rahu_night_end_jd
            )

        hs_dt = _jd_ut_to_local_dt(h_start_jd, offset_min)
        he_dt = _jd_ut_to_local_dt(h_end_jd, offset_min)
        horas.append(
            HoraSlot(
                index=i + 1,
                period=period,
                period_si=period_si,
                lord_key=lord_key,
                lord_si=lord_si,
                start_time=hs_dt.strftime("%H:%M"),
                end_time=he_dt.strftime("%H:%M"),
                quality=hq["quality"],
                quality_si=hq["quality_si"],
                purpose_si=hq["purpose_si"],
                overlaps_rahu_kalaya=overlaps_rahu,
            )
        )

    subha_horas = [
        h for h in horas if h.quality == "auspicious" and not h.overlaps_rahu_kalaya
    ]

    return PanchangaResponse(
        date_str=f"{req.year:04d}-{req.month:02d}-{req.day:02d}",
        reference_time=ref_dt.strftime("%H:%M"),
        timezone_offset_str=tz_res.offset_str,
        location_name_en=loc_en,
        location_name_si=loc_si,
        sunrise_time=sunrise_dt.strftime("%H:%M"),
        sunset_time=sunset_dt.strftime("%H:%M"),
        next_sunrise_time=next_sunrise_dt.strftime("%H:%M"),
        moon_rashi_id=moon_rashi_id,
        moon_rashi_si=RASHIS[moon_rashi_id - 1]["si"],
        sun_rashi_id=sun_rashi_id,
        sun_rashi_si=RASHIS[sun_rashi_id - 1]["si"],
        vara=vara_info,
        tithi=tithi_info,
        nakshatra=nakshatra_info,
        yoga=yoga_info,
        karana=karana_info,
        rahu_kalaya_day=rahu_day,
        rahu_kalaya_night=rahu_night,
        maru=maru_info,
        horas=horas,
        subha_horas=subha_horas,
    )


def calculate_personalized_nakath(
    req: PersonalizedNakathRequest,
) -> PersonalizedNakathResponse:
    """
    Calculate Personalized Nakath (Tarabala + Chandrabala + Subha Hora windows)
    tailored to the user's birth Janma Nakshatra & Moon Rashi.
    """
    # Resolve birth Janma Nakshatra & Moon Rashi
    if req.birth_nakshatra_id and req.birth_moon_rashi_id:
        birth_nak_id = req.birth_nakshatra_id
        birth_moon_rashi_id = req.birth_moon_rashi_id
    elif req.birth_year and req.birth_month and req.birth_day:
        horo = calculate_horoscope(
            HoroscopeRequest(
                year=req.birth_year,
                month=req.birth_month,
                day=req.birth_day,
                hour=req.birth_hour if req.birth_hour is not None else 12,
                minute=req.birth_minute if req.birth_minute is not None else 0,
                city_id=req.birth_city_id or "colombo",
            )
        )
        moon = next(p for p in horo.planets if p.key == "moon")
        birth_nak_id = moon.nakshatra_id
        birth_moon_rashi_id = moon.rashi_id
    else:
        raise ValueError(
            "Provide either (birth_nakshatra_id & birth_moon_rashi_id) or (birth_year, birth_month, birth_day)."
        )

    panchanga = calculate_panchanga(
        PanchangaRequest(
            year=req.target_year,
            month=req.target_month,
            day=req.target_day,
            city_id=req.city_id or "colombo",
        )
    )

    transit_nak_id = panchanga.nakshatra.id
    transit_moon_rashi_id = panchanga.moon_rashi_id

    # 1. Tarabala: ((transit - birth) % 27) % 9 + 1
    tara_idx = ((transit_nak_id - birth_nak_id) % 27) % 9  # 0..8
    t_meta = TARABALA_TABLE[tara_idx]
    tarabala = TarabalaResult(
        tara_id=t_meta["id"],
        name_en=t_meta["en"],
        name_si=t_meta["si"],
        status=t_meta["status"],
        status_si=t_meta["status_si"],
        description_si=t_meta["desc_si"],
    )

    # 2. Chandrabala: ((transit_rashi - birth_rashi) % 12) + 1
    chandra_house = ((transit_moon_rashi_id - birth_moon_rashi_id) % 12) + 1
    is_chandrashtama = chandra_house == 8
    if chandra_house in (1, 3, 6, 7, 10, 11):
        c_status, c_status_si = "auspicious", "සුභ"
        c_desc = f"සඳු ජන්ම රාශියෙන් {chandra_house} වැන්නේ ගමන් කරයි — චන්ද්‍රබලය ඉතා යහපත්."
    elif is_chandrashtama:
        c_status, c_status_si = "inauspicious", "චන්ද්‍රාෂ්ටමය (අසුභ)"
        c_desc = "සඳු 8 වැන්නේ (චන්ද්‍රාෂ්ටමය) ගමන් කරන බැවින් නව සුභ කටයුතු ආරම්භයෙන් වළකින්න."
    elif chandra_house in (4, 12):
        c_status, c_status_si = "inauspicious", "අසුභ"
        c_desc = f"සඳු {chandra_house} වැන්නේ ගමන් කරයි — වැදගත් නැකැත් සඳහා මධ්‍යස්ථව සලකා බලන්න."
    else:
        c_status, c_status_si = "moderate", "මධ්‍යම"
        c_desc = f"සඳු {chandra_house} වැන්නේ ගමන් කරයි — සාමාන්‍ය කටයුතු සඳහා යෝග්‍යයි."

    chandrabala = ChandrabalaResult(
        house_from_janma=chandra_house,
        is_chandrashtama=is_chandrashtama,
        status=c_status,
        status_si=c_status_si,
        description_si=c_desc,
    )

    # 3. Overall Personalized Day Rating
    if is_chandrashtama or tarabala.status == "inauspicious":
        overall_rating = "avoid"
        overall_rating_si = "නව සුභ කටයුතු සඳහා නුසුදුසුයි"
        summary_si = (
            f"මෙදින {tarabala.name_si} තාරාව සහ {chandrabala.status_si} චන්ද්‍රබලය පවතින බැවින් "
            f"වැදගත් නව සුභ කටයුතු ආරම්භ කිරීමට වෙනත් දිනයක් තෝරා ගැනීම වඩාත් සුදුසුයි."
        )
    elif (
        tarabala.status == "auspicious"
        and chandrabala.status == "auspicious"
        and panchanga.tithi.is_auspicious
    ):
        overall_rating = "excellent"
        overall_rating_si = "අති සුභ දිනයකි"
        summary_si = (
            f"ඔබගේ ජන්ම නැකතට {tarabala.name_si} තාරාවත්, {chandra_house} වැන්නේ සුභ චන්ද්‍රබලයත් "
            f"යෙදී ඇති බැවින් සියලු සුභ කටයුතු ආරම්භයට ඉතාමත් ප්‍රශස්ත දිනයකි."
        )
    elif tarabala.status == "auspicious" or chandrabala.status == "auspicious":
        overall_rating = "good"
        overall_rating_si = "සුභ දිනයකි"
        summary_si = (
            f"මෙදින {tarabala.name_si} තාරාව යෙදී ඇත. රාහු කාලය මඟහැර පහත සුභ හෝරා තුළ "
            f"ඔබගේ වැදගත් කටයුතු ආරම්භ කළ හැක."
        )
    else:
        overall_rating = "moderate"
        overall_rating_si = "මධ්‍යම දිනයකි"
        summary_si = "සාමාන්‍ය එදිනෙදා කටයුතු සඳහා සුදුසුයි. සුභ හෝරා පමණක් තෝරාගන්න."

    # Daytime Subha Horas excluding Rahu Kalaya
    recommended: List[RecommendedWindow] = []
    if overall_rating != "avoid":
        for h in panchanga.subha_horas:
            if h.period == "day":
                recommended.append(
                    RecommendedWindow(
                        start_time=h.start_time,
                        end_time=h.end_time,
                        hora_lord_si=h.lord_si,
                        quality_si=h.quality_si,
                        purpose_si=h.purpose_si,
                        avoid_direction_si=panchanga.maru.direction_si,
                    )
                )

    return PersonalizedNakathResponse(
        target_date_str=panchanga.date_str,
        birth_nakshatra_id=birth_nak_id,
        birth_nakshatra_si=NAKSHATRAS[birth_nak_id - 1]["si"],
        birth_moon_rashi_id=birth_moon_rashi_id,
        birth_moon_rashi_si=RASHIS[birth_moon_rashi_id - 1]["si"],
        transit_nakshatra_id=transit_nak_id,
        transit_nakshatra_si=panchanga.nakshatra.name_si,
        transit_moon_rashi_id=transit_moon_rashi_id,
        transit_moon_rashi_si=panchanga.moon_rashi_si,
        tarabala=tarabala,
        chandrabala=chandrabala,
        overall_rating=overall_rating,
        overall_rating_si=overall_rating_si,
        summary_si=summary_si,
        panchanga=panchanga,
        recommended_windows=recommended,
    )
