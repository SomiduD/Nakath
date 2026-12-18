"""
Sri Lankan 20 Porondam (Visi Porondam) & Kuja / Shani Mangala Dosha Engine.
Uses exact Swiss Ephemeris (Lahiri Sidereal) horoscopes for Bride & Groom.
"""

from datetime import datetime
from typing import List, Tuple

from app.core.ephemeris import calculate_horoscope
from app.data.panchanga_constants import VARAS
from app.data.porondam_constants import (
    BHUTA_MAP,
    BHUTA_SI,
    GANA_MAP,
    GANA_SI,
    GOTRA_LIST,
    KIRI_VRUKSHA_NAKS,
    MALE_NAKS,
    NADI_MAP,
    NADI_SI,
    PAKSHI_ENEMIES,
    PAKSHI_MAP,
    PAKSHI_SI,
    RAJJU_MAP,
    RAJJU_SI,
    RASHI_VARNA,
    VASHYA_MAP,
    VEDHA_PAIRS,
    YONI_ENEMIES,
    YONI_MAP,
    planetary_relationship,
)
from app.data.sinhala_constants import PLANETS, RASHIS
from app.models.horoscope import HoroscopeRequest, HoroscopeResponse
from app.models.porondam import (
    IndividualDoshaStatus,
    KujaDoshaComparison,
    PartnerSummary,
    PersonBirthInput,
    PorondamFactor,
    PorondamRequest,
    PorondamResponse,
    RahuKetuComparison,
    RahuKetuIndividual,
    ShaniMangalaComparison,
    ShaniMangalaIndividual,
)

KUJA_DOSHA_HOUSES = {1, 2, 4, 7, 8, 12}


def _status_si(status: str) -> str:
    return {"auspicious": "සුභ", "moderate": "මධ්‍යම", "inauspicious": "අසුභ"}[status]


def _evaluate_kuja_dosha(horo: HoroscopeResponse) -> IndividualDoshaStatus:
    planets = {p.key: p for p in horo.planets}
    mars = planets["mars"]
    moon = planets["moon"]
    venus = planets["venus"]
    jupiter = planets["jupiter"]

    h_lagna = mars.house
    h_moon = ((mars.rashi_id - moon.rashi_id) % 12) + 1
    h_venus = ((mars.rashi_id - venus.rashi_id) % 12) + 1

    has_lagna_kuja = h_lagna in KUJA_DOSHA_HOUSES
    has_moon_kuja = h_moon in KUJA_DOSHA_HOUSES
    has_dosha = has_lagna_kuja or has_moon_kuja

    cancellations: List[str] = []
    if has_dosha:
        # 1. Mars in Own Sign (Mesha=1, Vrischika=8) or Exalted (Makara=10)
        if mars.rashi_id in (1, 8, 10):
            cancellations.append(f"කුජ {mars.rashi_si} රාශියේ ස්වක්ෂේත්‍ර/උච්ච බලයෙන් සිටීම")
        # 2. Mars conjunct or aspected by Jupiter (1, 5, 7, 9 from Jupiter)
        jup_to_mars = ((mars.rashi_id - jupiter.rashi_id) % 12) + 1
        if jup_to_mars in (1, 5, 7, 9):
            cancellations.append("ගුරු ග්‍රහයාගේ සුභ දෘෂ්ටිය/සංයෝගය කුජ වෙත ලැබීම")
        # 3. Mars in 2nd in Mithuna/Kanya, 4th in Mesha/Vrischika, 7th in Makara/Kataka, 8th in Dhanu/Meena, 12th in Vrishabha/Thula
        if (h_lagna == 2 and mars.rashi_id in (3, 6)) or (
            h_lagna == 12 and mars.rashi_id in (2, 7)
        ) or (h_lagna == 8 and mars.rashi_id in (9, 12)):
            cancellations.append(f"කුජ {h_lagna} වැන්නේ විශේෂ දෝෂ භංග රාශියක සිටීම")

    is_cancelled = has_dosha and len(cancellations) > 0
    effective_dosha = has_dosha and not is_cancelled

    if not has_dosha:
        summary = f"කුජ ලග්නයෙන් {h_lagna} වැන්නේ සහ සඳුගෙන් {h_moon} වැන්නේ සිටින බැවින් කුජ දෝෂය නොමැත."
    elif is_cancelled:
        summary = f"කුජ ලග්නයෙන් {h_lagna} වැන්නේ සිටියද, දෝෂ භංග යෝග ඇති බැවින් කුජ දෝෂය සමනය වේ."
    else:
        summary = f"කුජ ලග්නයෙන් {h_lagna} වැන්නේ (සඳුගෙන් {h_moon} වැන්නේ) සිටින බැවින් කුජ දෝෂය පවතී."

    return IndividualDoshaStatus(
        has_dosha=has_dosha,
        is_cancelled=is_cancelled,
        effective_dosha=effective_dosha,
        mars_house_from_lagna=h_lagna,
        mars_house_from_moon=h_moon,
        mars_house_from_venus=h_venus,
        mars_rashi_si=mars.rashi_si,
        cancellations_si=cancellations,
        summary_si=summary,
    )


def _evaluate_shani_mangala(horo: HoroscopeResponse) -> ShaniMangalaIndividual:
    planets = {p.key: p for p in horo.planets}
    mars = planets["mars"]
    saturn = planets["saturn"]

    sat_to_mars = ((mars.rashi_id - saturn.rashi_id) % 12) + 1
    mars_to_sat = ((saturn.rashi_id - mars.rashi_id) % 12) + 1

    if sat_to_mars == 1:
        has_sm = True
        rel_si = f"ශනි සහ කුජ {mars.house} වැන්නේ සංයෝග වී ඇත"
    elif sat_to_mars == 7:
        has_sm = True
        rel_si = f"ශනි ({saturn.house} වැන්න) සහ කුජ ({mars.house} වැන්න) සප්තම දෘෂ්ටියෙන් පෙනේ"
    elif sat_to_mars in (3, 10):
        has_sm = True
        rel_si = f"ශනිගේ විශේෂ දෘෂ්ටිය කුජ ({mars.house} වැන්න) වෙත වැටේ"
    elif mars_to_sat in (4, 8):
        has_sm = True
        rel_si = f"කුජගේ විශේෂ දෘෂ්ටිය ශනි ({saturn.house} වැන්න) වෙත වැටේ"
    else:
        has_sm = False
        rel_si = "ශනි සහ කුජ අතර ඍජු සංයෝගයක් හෝ දෘෂ්ටියක් නොමැත"

    summary = (
        f"ශනි මංගල යෝගය පවතී ({rel_si})."
        if has_sm
        else "ශනි මංගල දෝෂය නොමැත."
    )
    return ShaniMangalaIndividual(
        has_shani_mangala=has_sm,
        saturn_house=saturn.house,
        mars_house=mars.house,
        relationship_si=rel_si,
        summary_si=summary,
    )


def _evaluate_rahu_ketu_dosha(horo: HoroscopeResponse) -> RahuKetuIndividual:
    planets = {p.key: p for p in horo.planets}
    rahu = planets["rahu"]
    ketu = planets["ketu"]
    has_rk = rahu.house in (1, 2, 7, 8) or ketu.house in (1, 2, 7, 8)
    summary = (
        f"රාහු {rahu.house} වැන්නේ සහ කේතු {ketu.house} වැන්නේ සිටින බැවින් රාහු/කේතු විවාහ දෝෂ බලපෑමක් පවතී."
        if has_rk
        else f"රාහු {rahu.house} වැන්නේ සහ කේතු {ketu.house} වැන්නේ සිටින බැවින් ප්‍රබල රාහු/කේතු දෝෂයක් නොමැත."
    )
    return RahuKetuIndividual(
        has_rahu_ketu_dosha=has_rk,
        rahu_house=rahu.house,
        ketu_house=ketu.house,
        summary_si=summary,
    )


def calculate_porondam(req: PorondamRequest) -> PorondamResponse:
    """Compute complete Sri Lankan 20 Porondam + Kuja & Shani Mangala Dosha comparison."""

    def _to_horo(p: PersonBirthInput) -> HoroscopeResponse:
        return calculate_horoscope(
            HoroscopeRequest(
                name=p.name,
                year=p.year,
                month=p.month,
                day=p.day,
                hour=p.hour,
                minute=p.minute,
                city_id=p.city_id or "colombo",
            )
        )

    b_horo = _to_horo(req.bride)
    g_horo = _to_horo(req.groom)

    b_moon = next(p for p in b_horo.planets if p.key == "moon")
    g_moon = next(p for p in g_horo.planets if p.key == "moon")

    b_nak, g_nak = b_moon.nakshatra_id, g_moon.nakshatra_id
    b_rashi, g_rashi = b_moon.rashi_id, g_moon.rashi_id

    # Distance from Bride's Nakshatra to Groom's Nakshatra (1..27)
    nak_count_b_to_g = ((g_nak - b_nak) % 27) + 1
    nak_count_g_to_b = ((b_nak - g_nak) % 27) + 1
    rashi_count_b_to_g = ((g_rashi - b_rashi) % 12) + 1

    factors: List[PorondamFactor] = []

    def add_factor(
        fid: int,
        en: str,
        si: str,
        b_val: str,
        g_val: str,
        status: str,
        score: float,
        expl: str,
        critical: bool = False,
    ):
        factors.append(
            PorondamFactor(
                id=fid,
                name_en=en,
                name_si=si,
                bride_value_si=b_val,
                groom_value_si=g_val,
                status=status,
                status_si=_status_si(status),
                score=score,
                is_critical=critical,
                explanation_si=expl,
            )
        )

    # 1. Nakshatra Porondam (නැකැත් පොරොන්දම)
    tara_rem = ((nak_count_b_to_g - 1) % 9) + 1
    if tara_rem in (2, 4, 6, 8, 9):
        st, sc = "auspicious", 1.0
        ex = f"ස්ත්‍රී නැකතේ සිට පුරුෂ නැකත {nak_count_b_to_g} වැන්නයි (තාරා {tara_rem}) — ඉතා සුභයි."
    elif tara_rem == 1:
        st, sc = "moderate", 0.5
        ex = f"එකම නැකැත්/ජන්ම තාරාව ({nak_count_b_to_g} වැන්න) — මධ්‍යම ප්‍රතිඵල."
    else:
        st, sc = "inauspicious", 0.0
        ex = f"ස්ත්‍රී නැකතේ සිට පුරුෂ නැකත {nak_count_b_to_g} වැන්නයි (විපත්/ප්‍රත්‍යාරි/වධ) — අසුභයි."
    add_factor(1, "Nakshatra", "නැකැත් පොරොන්දම", b_moon.nakshatra_si, g_moon.nakshatra_si, st, sc, ex, critical=True)

    # 2. Gana Porondam (ගණ පොරොන්දම)
    b_gana, g_gana = GANA_MAP[b_nak], GANA_MAP[g_nak]
    if b_gana == g_gana:
        st, sc, ex = "auspicious", 1.0, "දෙදෙනාම එකම ගණයට අයත් බැවින් අදහස් ගැළපීම ඉතා යහපත්."
    elif {b_gana, g_gana} == {"deva", "manushya"}:
        st, sc, ex = "auspicious", 1.0, "දේව සහ මනුෂ්‍ය ගණ ගැළපීම සුභදායකයි."
    elif g_gana == "rakshasa" and b_gana in ("deva", "manushya") and nak_count_b_to_g > 14:
        st, sc, ex = "moderate", 0.5, "පුරුෂ රාක්ෂ ගණ වුවද නැකැත් දුර 14 ට වැඩි බැවින් මධ්‍යමයි."
    else:
        st, sc, ex = "inauspicious", 0.0, "ගණ ගැළපීම දුර්වලයි — අදහස් නොගැළපීම් ඇතිවිය හැක."
    add_factor(2, "Gana", "ගණ පොරොන්දම", GANA_SI[b_gana], GANA_SI[g_gana], st, sc, ex, critical=True)

    # 3. Mahendra Porondam (මහේන්ද්‍ර පොරොන්දම)
    if nak_count_b_to_g in (4, 7, 10, 13, 16, 19, 22, 25):
        st, sc, ex = "auspicious", 1.0, f"නැකැත් ගණන {nak_count_b_to_g} — දරු සම්පත් හා සෞභාග්‍යය සඳහා සුභයි."
    else:
        st, sc, ex = "inauspicious", 0.0, f"නැකැත් ගණන {nak_count_b_to_g} — මහේන්ද්‍ර පොරොන්දම නොසීහේ."
    add_factor(3, "Mahendra", "මහේන්ද්‍ර පොරොන්දම", b_moon.nakshatra_si, g_moon.nakshatra_si, st, sc, ex)

    # 4. Stree Deergha Porondam (ස්ත්‍රී දීර්ඝ පොරොන්දම)
    if nak_count_b_to_g >= 15:
        st, sc, ex = "auspicious", 1.0, f"නැකැත් පරතරය {nak_count_b_to_g} (15 ට වැඩි) — සුභයි."
    elif nak_count_b_to_g >= 8:
        st, sc, ex = "moderate", 0.5, f"නැකැත් පරතරය {nak_count_b_to_g} (8–14 අතර) — මධ්‍යමයි."
    else:
        st, sc, ex = "inauspicious", 0.0, f"නැකැත් පරතරය {nak_count_b_to_g} (7 ට අඩු) — අසුභයි."
    add_factor(4, "Stree Deergha", "ස්ත්‍රී දීර්ඝ පොරොන්දම", f"නැකැත {b_nak}", f"නැකැත {g_nak}", st, sc, ex)

    # 5. Yoni Porondam (යෝනි පොරොන්දම)
    b_y_en, b_y_si, b_y_gen = YONI_MAP[b_nak]
    g_y_en, g_y_si, g_y_gen = YONI_MAP[g_nak]
    if b_y_en == g_y_en:
        st, sc, ex = "auspicious", 1.0, f"දෙදෙනාම {b_y_si} යෝනියට අයත් බැවින් අති සුභයි."
    elif (b_y_en, g_y_en) in YONI_ENEMIES:
        st, sc, ex = "inauspicious", 0.0, f"{b_y_si} සහ {g_y_si} වෛරී යෝනි වේ — අසුභයි."
    elif g_y_gen == "M" and b_y_gen == "F":
        st, sc, ex = "auspicious", 1.0, "වෛරී නොවන පුරුෂ/ස්ත්‍රී යෝනි ගැළපීම සුභයි."
    else:
        st, sc, ex = "moderate", 0.5, "වෛරී නොවන මධ්‍යම යෝනි ගැළපීමකි."
    add_factor(5, "Yoni", "යෝනි පොරොන්දම", b_y_si, g_y_si, st, sc, ex, critical=True)

    # 6. Rashi Porondam (රාශි පොරොන්දම)
    b_r_lord = RASHIS[b_rashi - 1]["lord"]
    g_r_lord = RASHIS[g_rashi - 1]["lord"]
    r_lord_rel = planetary_relationship(b_r_lord, g_r_lord)
    if rashi_count_b_to_g in (1, 7, 9, 10, 11):
        st, sc, ex = "auspicious", 1.0, f"රාශි පරතරය {rashi_count_b_to_g} — රාශි පොරොන්දම සුභයි."
    elif rashi_count_b_to_g in (3, 4, 5, 12):
        st, sc, ex = "moderate", 0.5, f"රාශි පරතරය {rashi_count_b_to_g} — මධ්‍යම ගැළපීමකි."
    elif r_lord_rel == "friend":
        st, sc, ex = "moderate", 0.5, f"රාශි පරතරය {rashi_count_b_to_g} වුවද රාශ්‍යාධිපතීන් මිත්‍ර බැවින් දෝෂය සමනය වේ."
    else:
        st, sc, ex = "inauspicious", 0.0, f"රාශි පරතරය {rashi_count_b_to_g} (ෂෂ්ටාෂ්ටක/ද්විද්වාදශ) — අසුභයි."
    add_factor(6, "Rashi", "රාශි පොරොන්දම", b_moon.rashi_si, g_moon.rashi_si, st, sc, ex, critical=True)

    # 7. Rashyadhipathi Porondam (රාශ්‍යාධිපති පොරොන්දම)
    if r_lord_rel == "friend":
        st, sc, ex = "auspicious", 1.0, "ජන්ම රාශ්‍යාධිපතීන් මිත්‍ර බැවින් සමගිය හා අවබෝධය වර්ධනය වේ."
    elif r_lord_rel == "neutral":
        st, sc, ex = "moderate", 0.5, "රාශ්‍යාධිපතීන් සම සබඳතාවයක සිටී."
    else:
        st, sc, ex = "inauspicious", 0.0, "රාශ්‍යාධිපතීන් සතුරු බැවින් අසුභයි."
    add_factor(7, "Rashyadhipathi", "රාශ්‍යාධිපති පොරොන්දම", PLANETS[b_r_lord]["si"], PLANETS[g_r_lord]["si"], st, sc, ex)

    # 8. Vashya Porondam (වශ්‍ය පොරොන්දම)
    if b_rashi == g_rashi or g_rashi in VASHYA_MAP[b_rashi] or b_rashi in VASHYA_MAP[g_rashi]:
        st, sc, ex = "auspicious", 1.0, "රාශි අතර වශ්‍ය ආකර්ෂණය පවතී — සුභයි."
    elif RASHIS[b_rashi - 1]["element"] == RASHIS[g_rashi - 1]["element"]:
        st, sc, ex = "moderate", 0.5, "එකම තත්ත්වයේ රාශි බැවින් මධ්‍යම ගැළපීමකි."
    else:
        st, sc, ex = "inauspicious", 0.0, "වශ්‍ය පොරොන්දම නොසීහේ."
    add_factor(8, "Vashya", "වශ්‍ය පොරොන්දම", b_moon.rashi_si, g_moon.rashi_si, st, sc, ex)

    # 9. Rajju Porondam (රජ්ජු පොරොන්දම)
    b_rajju, g_rajju = RAJJU_MAP[b_nak], RAJJU_MAP[g_nak]
    if b_rajju != g_rajju:
        st, sc, ex = "auspicious", 1.0, "වෙනස් රජ්ජු දෙකකට අයත් බැවින් විවාහ ආයුෂ හා සතුට සුරක්ෂිතයි."
    else:
        st, sc, ex = "inauspicious", 0.0, f"දෙදෙනාම එකම {RAJJU_SI[b_rajju]} වලට අයත් බැවින් රජ්ජු දෝෂය පවතී."
    add_factor(9, "Rajju", "රජ්ජු පොරොන්දම", RAJJU_SI[b_rajju], RAJJU_SI[g_rajju], st, sc, ex, critical=True)

    # 10. Vedha Porondam (වේධ පොරොන්දම)
    if (b_nak, g_nak) not in VEDHA_PAIRS:
        st, sc, ex = "auspicious", 1.0, "නැකැත් අතර වේධ දෝෂයක් නොමැත — සුභයි."
    else:
        st, sc, ex = "inauspicious", 0.0, "නැකැත් අතර වේධ දෝෂය පවතී — අසුභයි."
    add_factor(10, "Vedha", "වේධ පොරොන්දම", b_moon.nakshatra_si, g_moon.nakshatra_si, st, sc, ex, critical=True)

    # 11. Vruksha Porondam (වෘක්ෂ පොරොන්දම)
    b_kiri = b_nak in KIRI_VRUKSHA_NAKS
    g_kiri = g_nak in KIRI_VRUKSHA_NAKS
    b_v_si = "කිරි වෘක්ෂ" if b_kiri else "හර වෘක්ෂ"
    g_v_si = "කිරි වෘක්ෂ" if g_kiri else "හර වෘක්ෂ"
    if b_kiri and g_kiri:
        st, sc, ex = "auspicious", 1.0, "දෙදෙනාම කිරි වෘක්ෂ බැවින් දරුඵල හා සමෘද්ධිය සඳහා සුභයි."
    elif b_kiri or g_kiri:
        st, sc, ex = "moderate", 0.5, "එක් අයෙකු කිරි වෘක්ෂ බැවින් මධ්‍යම ප්‍රතිඵල."
    else:
        st, sc, ex = "inauspicious", 0.0, "දෙදෙනාම හර වෘක්ෂ වේ."
    add_factor(11, "Vruksha", "වෘක්ෂ පොරොන්දම", b_v_si, g_v_si, st, sc, ex)

    # 12. Ayusha Porondam (ආයුෂ පොරොන්දම)
    ay_b = (nak_count_b_to_g * 7) % 27 or 27
    ay_g = (nak_count_g_to_b * 7) % 27 or 27
    if ay_b > ay_g:
        st, sc, ex = "auspicious", 1.0, f"ආයුෂ ශේෂය සුභයි (ස්ත්‍රී {ay_b} > පුරුෂ {ay_g})."
    elif ay_b == ay_g:
        st, sc, ex = "moderate", 0.5, f"ආයුෂ ශේෂය සමානයි ({ay_b})."
    else:
        st, sc, ex = "inauspicious", 0.0, f"ආයුෂ ශේෂය දුර්වලයි ({ay_b} < {ay_g})."
    add_factor(12, "Ayusha", "ආයුෂ පොරොන්දම", f"ශේෂය {ay_b}", f"ශේෂය {ay_g}", st, sc, ex)

    # 13. Pakshi Porondam (පක්ෂි පොරොන්දම)
    b_pak, g_pak = PAKSHI_MAP[b_nak], PAKSHI_MAP[g_nak]
    if b_pak == g_pak:
        st, sc, ex = "auspicious", 1.0, "දෙදෙනාම එකම පක්ෂියාට අයත් බැවින් සුභයි."
    elif (b_pak, g_pak) in PAKSHI_ENEMIES:
        st, sc, ex = "inauspicious", 0.0, f"{PAKSHI_SI[b_pak]} සහ {PAKSHI_SI[g_pak]} සතුරු පක්ෂීන් වේ."
    else:
        st, sc, ex = "moderate", 0.5, "මිත්‍රශීලී/සම පක්ෂි ගැළපීමකි."
    add_factor(13, "Pakshi", "පක්ෂි පොරොන්දම", PAKSHI_SI[b_pak], PAKSHI_SI[g_pak], st, sc, ex)

    # 14. Bhuta Porondam (භූත පොරොන්දම)
    b_bh, g_bh = BHUTA_MAP[b_nak], BHUTA_MAP[g_nak]
    if b_bh == g_bh or "ether" in (b_bh, g_bh) or {b_bh, g_bh} in ({"earth", "water"}, {"fire", "air"}):
        st, sc, ex = "auspicious", 1.0, "පංච මහා භූත ගැළපීම සුභදායකයි."
    elif {b_bh, g_bh} == {"water", "fire"}:
        st, sc, ex = "inauspicious", 0.0, "ජල සහ ගිනි භූත ගැටුමක් පවතී — අසුභයි."
    else:
        st, sc, ex = "moderate", 0.5, "මධ්‍යම භූත ගැළපීමකි."
    add_factor(14, "Bhuta", "භූත පොරොන්දම", BHUTA_SI[b_bh], BHUTA_SI[g_bh], st, sc, ex)

    # 15. Gotra Porondam (ගෝත්‍ර පොරොන්දම)
    b_gotra = GOTRA_LIST[(b_nak - 1) % 7]
    g_gotra = GOTRA_LIST[(g_nak - 1) % 7]
    if b_gotra[0] != g_gotra[0]:
        st, sc, ex = "auspicious", 1.0, "වෙනස් ගෝත්‍ර දෙකකට අයත් බැවින් සුභයි."
    else:
        st, sc, ex = "inauspicious", 0.0, "එකම ගෝත්‍රයට අයත් වේ."
    add_factor(15, "Gotra", "ගෝත්‍ර පොරොන්දම", b_gotra[1], g_gotra[1], st, sc, ex)

    # 16. Varna Porondam (වර්ණ පොරොන්දම)
    b_var_rank, b_var_si = RASHI_VARNA[b_rashi]
    g_var_rank, g_var_si = RASHI_VARNA[g_rashi]
    if g_var_rank >= b_var_rank:
        st, sc, ex = "auspicious", 1.0, "වර්ණ පොරොන්දම සුභදායකව ගැළපේ."
    else:
        st, sc, ex = "moderate", 0.5, "වර්ණ පොරොන්දම මධ්‍යම ප්‍රතිඵල ගෙනදේ."
    add_factor(16, "Varna", "වර්ණ පොරොන්දම", b_var_si, g_var_si, st, sc, ex)

    # 17. Linga Porondam (ලිංග පොරොන්දම)
    b_linga = "පුරුෂ" if b_nak in MALE_NAKS else "ස්ත්‍රී"
    g_linga = "පුරුෂ" if g_nak in MALE_NAKS else "ස්ත්‍රී"
    if g_linga == "පුරුෂ" and b_linga == "ස්ත්‍රී":
        st, sc, ex = "auspicious", 1.0, "පුරුෂ/ස්ත්‍රී ලිංග පොරොන්දම ඉතා සුභයි."
    elif b_linga == g_linga:
        st, sc, ex = "moderate", 0.5, "සමාන ලිංග නැකැත් — මධ්‍යමයි."
    else:
        st, sc, ex = "inauspicious", 0.0, "විරුද්ධ ලිංග පොරොන්දම — අසුභයි."
    add_factor(17, "Linga", "ලිංග පොරොන්දම", b_linga, g_linga, st, sc, ex)

    # 18. Nadi Porondam (නාඩි පොරොන්දම)
    b_nadi, g_nadi = NADI_MAP[b_nak], NADI_MAP[g_nak]
    if b_nadi != g_nadi:
        st, sc, ex = "auspicious", 1.0, "වෙනස් නාඩි දෙකකට අයත් බැවින් සෞඛ්‍යය හා දරුඵල සඳහා අති සුභයි."
    else:
        st, sc, ex = "inauspicious", 0.0, f"දෙදෙනාම එකම {NADI_SI[b_nadi]} බැවින් නාඩි දෝෂය පවතී."
    add_factor(18, "Nadi", "නාඩි පොරොන්දම", NADI_SI[b_nadi], NADI_SI[g_nadi], st, sc, ex, critical=True)

    # 19. Dina / Vara Porondam (දින පොරොන්දම)
    b_wd = (datetime(req.bride.year, req.bride.month, req.bride.day).weekday() + 1) % 7
    g_wd = (datetime(req.groom.year, req.groom.month, req.groom.day).weekday() + 1) % 7
    b_vara, g_vara = VARAS[b_wd], VARAS[g_wd]
    dina_rel = planetary_relationship(b_vara["lord_key"], g_vara["lord_key"])
    if dina_rel == "friend":
        st, sc, ex = "auspicious", 1.0, "උපන් දින අධිපතීන් මිත්‍ර බැවින් දින පොරොන්දම සුභයි."
    elif dina_rel == "neutral":
        st, sc, ex = "moderate", 0.5, "උපන් දින අධිපතීන් සම සබඳතාවයක සිටී."
    else:
        st, sc, ex = "inauspicious", 0.0, "උපන් දින අධිපතීන් සතුරු වේ."
    add_factor(19, "Dina (Vara)", "දින පොරොන්දම", b_vara["si"], g_vara["si"], st, sc, ex)

    # 20. Graha / Lagna Compatibility Porondam (ග්‍රහ / ලග්න පොරොන්දම)
    lagna_rel = planetary_relationship(b_horo.lagna.lord, g_horo.lagna.lord)
    if lagna_rel == "friend":
        st, sc, ex = "auspicious", 1.0, "දෙදෙනාගේ ලග්නාධිපතීන් මිත්‍ර බැවින් ජීවන ගමන සාර්ථක වේ."
    elif lagna_rel == "neutral":
        st, sc, ex = "moderate", 0.5, "ලග්නාධිපතීන් සම සබඳතාවයක සිටී."
    else:
        st, sc, ex = "inauspicious", 0.0, "ලග්නාධිපතීන් සතුරු බැවින් අවබෝධයෙන් කටයුතු කළ යුතුය."
    add_factor(20, "Graha (Lagna)", "ග්‍රහ / ලග්න පොරොන්දම", b_horo.lagna.rashi_si, g_horo.lagna.rashi_si, st, sc, ex)

    # Kuja Dosha & Shani Mangala Comparison
    b_kuja = _evaluate_kuja_dosha(b_horo)
    g_kuja = _evaluate_kuja_dosha(g_horo)
    if not b_kuja.effective_dosha and not g_kuja.effective_dosha:
        kuja_ok = True
        kuja_verdict = "දෙදෙනාටම ප්‍රබල කුජ දෝෂයක් නොමැති බැවින් කුජ ගැළපීම ඉතා සුභයි."
    elif b_kuja.effective_dosha and g_kuja.effective_dosha:
        kuja_ok = True
        kuja_verdict = "දෙදෙනාටම කුජ දෝෂය පවතින බැවින් අන්‍යෝන්‍ය වශයෙන් දෝෂය සමනය (භංග) වේ — සුභයි."
    else:
        kuja_ok = False
        kuja_verdict = "එක් අයෙකුට පමණක් ප්‍රබල කුජ දෝෂය පවතී — පළපුරුදු ජ්‍යොතිෂවේදියෙකු ලවා පාප සාම්‍යය පරීක්ෂා කරගන්න."

    b_sm = _evaluate_shani_mangala(b_horo)
    g_sm = _evaluate_shani_mangala(g_horo)
    if b_sm.has_shani_mangala == g_sm.has_shani_mangala:
        sm_ok = True
        sm_verdict = (
            "දෙදෙනාටම ශනි මංගල යෝගය සමානව ඇති බැවින් සමතුලිතයි."
            if b_sm.has_shani_mangala
            else "දෙදෙනාටම ශනි මංගල දෝෂය නොමැත — සුභයි."
        )
    else:
        sm_ok = False
        sm_verdict = "එක් කේන්දරයක පමණක් ශනි මංගල යෝගය පවතී — මධ්‍යස්ථව සැලකිලිමත් වන්න."

    b_rk = _evaluate_rahu_ketu_dosha(b_horo)
    g_rk = _evaluate_rahu_ketu_dosha(g_horo)
    if b_rk.has_rahu_ketu_dosha == g_rk.has_rahu_ketu_dosha:
        rk_ok = True
        rk_verdict = (
            "දෙදෙනාටම රාහු/කේතු දෝෂය සමානව පවතින බැවින් අන්‍යෝන්‍ය වශයෙන් සමනය වේ — සුභයි."
            if b_rk.has_rahu_ketu_dosha
            else "දෙදෙනාටම ප්‍රබල රාහු/කේතු විවාහ දෝෂයක් නොමැත — සුභයි."
        )
    else:
        rk_ok = False
        rk_verdict = "එක් අයෙකුගේ කේන්දරයේ රාහු/කේතු (1/2/7/8) පිහිටීම පවතී — සැලකිලිමත් වන්න."

    # Totals & Overall Verdict
    total_score = round(sum(f.score for f in factors), 1)
    max_score = 20.0
    percentage = round((total_score / max_score) * 100.0, 1)
    matched = sum(1 for f in factors if f.status == "auspicious")
    moderate = sum(1 for f in factors if f.status == "moderate")
    unmatched = sum(1 for f in factors if f.status == "inauspicious")

    if percentage >= 70.0 and kuja_ok:
        verdict = "excellent"
        verdict_si = "අති සුභ ගැළපීමකි (ඉතා යෝග්‍යයි)"
        summary_si = f"විසි පොරොන්දම් වලින් ලකුණු {total_score}/20 ({percentage}%) ලබා ඇති අතර කුජ දෝෂ ගැළපීමද යහපත් බැවින් විවාහය සඳහා ඉතාමත් ප්‍රශස්තයි."
    elif percentage >= 55.0 and kuja_ok:
        verdict = "good"
        verdict_si = "සුභ ගැළපීමකි (යෝග්‍යයි)"
        summary_si = f"ලකුණු {total_score}/20 ({percentage}%) ලබා ඇත. සමස්තයක් ලෙස විවාහය සඳහා යහපත් ගැළපීමකි."
    elif percentage >= 45.0:
        verdict = "moderate"
        verdict_si = "මධ්‍යම ගැළපීමකි"
        summary_si = f"ලකුණු {total_score}/20 ({percentage}%) ලබා ඇත. කුජ/රජ්ජු/නාඩි දෝෂ පිළිබඳ විශේෂ අවධානය යොමු කර තීරණයක් ගන්න."
    else:
        verdict = "not_recommended"
        verdict_si = "ගැළපීම දුර්වලයි (නිර්දේශ නොකෙරේ)"
        summary_si = f"ලකුණු {total_score}/20 ({percentage}%) ලබා ඇති බැවින් විවාහ ගැළපීම දුර්වල මට්ටමක පවතී."

    return PorondamResponse(
        bride=PartnerSummary(
            name=req.bride.name or "මනාලිය",
            lagna_si=b_horo.lagna.rashi_si,
            moon_rashi_si=b_moon.rashi_si,
            nakshatra_si=b_moon.nakshatra_si,
            nakshatra_pada=b_moon.nakshatra_pada,
            gana_si=GANA_SI[b_gana],
            nadi_si=NADI_SI[b_nadi],
            rajju_si=RAJJU_SI[b_rajju],
        ),
        groom=PartnerSummary(
            name=req.groom.name or "මනාලයා",
            lagna_si=g_horo.lagna.rashi_si,
            moon_rashi_si=g_moon.rashi_si,
            nakshatra_si=g_moon.nakshatra_si,
            nakshatra_pada=g_moon.nakshatra_pada,
            gana_si=GANA_SI[g_gana],
            nadi_si=NADI_SI[g_nadi],
            rajju_si=RAJJU_SI[g_rajju],
        ),
        total_score=total_score,
        max_score=max_score,
        percentage=percentage,
        matched_count=matched,
        moderate_count=moderate,
        unmatched_count=unmatched,
        overall_verdict=verdict,
        overall_verdict_si=verdict_si,
        overall_summary_si=summary_si,
        factors=factors,
        kuja_dosha=KujaDoshaComparison(
            bride=b_kuja,
            groom=g_kuja,
            is_compatible=kuja_ok,
            verdict_si=kuja_verdict,
        ),
        shani_mangala=ShaniMangalaComparison(
            bride=b_sm,
            groom=g_sm,
            is_compatible=sm_ok,
            verdict_si=sm_verdict,
        ),
        rahu_ketu_dosha=RahuKetuComparison(
            bride=b_rk,
            groom=g_rk,
            is_compatible=rk_ok,
            verdict_si=rk_verdict,
        ),
    )
