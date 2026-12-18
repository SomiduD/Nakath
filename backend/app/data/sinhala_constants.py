"""
Authentic Sri Lankan Sinhala Vedic Astrology constants (Unicode).
Covers 12 Rashis, 9 Grahas (Navagraha), 27 Nakshatras, Lords, Exaltation/Debilitation, etc.
"""

from typing import Dict, List, TypedDict


class RashiInfo(TypedDict):
    id: int  # 1..12 (1 = Mesha / Aries)
    en: str
    si: str
    si_short: str
    lord: str  # planet key
    element: str  # Fire, Earth, Air, Water
    modality: str  # Movable (Chara), Fixed (Sthira), Dual (Ubhaya)


RASHIS: List[RashiInfo] = [
    {"id": 1, "en": "Mesha (Aries)", "si": "මේෂ", "si_short": "මේ", "lord": "mars", "element": "Fire", "modality": "Movable"},
    {"id": 2, "en": "Vrishabha (Taurus)", "si": "වෘෂභ", "si_short": "වෘ", "lord": "venus", "element": "Earth", "modality": "Fixed"},
    {"id": 3, "en": "Mithuna (Gemini)", "si": "මිථුන", "si_short": "මි", "lord": "mercury", "element": "Air", "modality": "Dual"},
    {"id": 4, "en": "Kataka (Cancer)", "si": "කටක", "si_short": "ක", "lord": "moon", "element": "Water", "modality": "Movable"},
    {"id": 5, "en": "Simha (Leo)", "si": "සිංහ", "si_short": "සි", "lord": "sun", "element": "Fire", "modality": "Fixed"},
    {"id": 6, "en": "Kanya (Virgo)", "si": "කන්‍යා", "si_short": "කන්", "lord": "mercury", "element": "Earth", "modality": "Dual"},
    {"id": 7, "en": "Thula (Libra)", "si": "තුලා", "si_short": "තු", "lord": "venus", "element": "Air", "modality": "Movable"},
    {"id": 8, "en": "Vrischika (Scorpio)", "si": "වෘශ්චික", "si_short": "වෘශ්", "lord": "mars", "element": "Water", "modality": "Fixed"},
    {"id": 9, "en": "Dhanu (Sagittarius)", "si": "ධනු", "si_short": "ධ", "lord": "jupiter", "element": "Fire", "modality": "Dual"},
    {"id": 10, "en": "Makara (Capricorn)", "si": "මකර", "si_short": "ම", "lord": "saturn", "element": "Earth", "modality": "Movable"},
    {"id": 11, "en": "Kumbha (Aquarius)", "si": "කුම්භ", "si_short": "කු", "lord": "saturn", "element": "Air", "modality": "Fixed"},
    {"id": 12, "en": "Meena (Pisces)", "si": "මීන", "si_short": "මී", "lord": "jupiter", "element": "Water", "modality": "Dual"},
]


class PlanetInfo(TypedDict):
    key: str
    en: str
    si: str
    si_abbr: str  # Traditional Sri Lankan Kendara chart abbreviation
    swe_id: int  # Swiss Ephemeris planet id (-1 for Ketu, derived from Rahu + 180)


# Traditional Sri Lankan Kendara abbreviations:
# ර (Ravi), ච or ස (Chandra/Sandu -> ච is universal in Sri Lankan Kendara charts, or සඳු),
# කු (Kuja), බු (Budha), ගු (Guru), ශු (Shukra), ශ (Shani), රා (Rahu), කේ (Ketu)
PLANETS: Dict[str, PlanetInfo] = {
    "sun": {"key": "sun", "en": "Sun", "si": "රවි", "si_abbr": "ර", "swe_id": 0},
    "moon": {"key": "moon", "en": "Moon", "si": "සඳු", "si_abbr": "ච", "swe_id": 1},
    "mars": {"key": "mars", "en": "Mars", "si": "කුජ", "si_abbr": "කු", "swe_id": 4},
    "mercury": {"key": "mercury", "en": "Mercury", "si": "බුධ", "si_abbr": "බු", "swe_id": 2},
    "jupiter": {"key": "jupiter", "en": "Jupiter", "si": "ගුරු", "si_abbr": "ගු", "swe_id": 5},
    "venus": {"key": "venus", "en": "Venus", "si": "ශුක්‍ර", "si_abbr": "ශු", "swe_id": 3},
    "saturn": {"key": "saturn", "en": "Saturn", "si": "ශනි", "si_abbr": "ශ", "swe_id": 6},
    "rahu": {"key": "rahu", "en": "Rahu", "si": "රාහු", "si_abbr": "රා", "swe_id": 11},  # SE_TRUE_NODE = 11 (or 10 Mean)
    "ketu": {"key": "ketu", "en": "Ketu", "si": "කේතු", "si_abbr": "කේ", "swe_id": -1},
}

PLANET_ORDER: List[str] = [
    "sun",
    "moon",
    "mars",
    "mercury",
    "jupiter",
    "venus",
    "saturn",
    "rahu",
    "ketu",
]


class NakshatraInfo(TypedDict):
    id: int  # 1..27
    en: str
    si: str
    lord: str  # Vimshottari Dasha lord key


# 27 Nakshatras in exact Sri Lankan Sinhala spelling
NAKSHATRAS: List[NakshatraInfo] = [
    {"id": 1, "en": "Ashwini", "si": "අස්විද", "lord": "ketu"},
    {"id": 2, "en": "Bharani", "si": "බෙරණ", "lord": "venus"},
    {"id": 3, "en": "Krittika", "si": "කැති", "lord": "sun"},
    {"id": 4, "en": "Rohini", "si": "රෙහෙණ", "lord": "moon"},
    {"id": 5, "en": "Mrigashira", "si": "මුවසිරස", "lord": "mars"},
    {"id": 6, "en": "Ardra", "si": "අද", "lord": "rahu"},
    {"id": 7, "en": "Punarvasu", "si": "පුනාවස", "lord": "jupiter"},
    {"id": 8, "en": "Pushya", "si": "පුෂ", "lord": "saturn"},
    {"id": 9, "en": "Ashlesha", "si": "අස්ලිස", "lord": "mercury"},
    {"id": 10, "en": "Magha", "si": "මා", "lord": "ketu"},
    {"id": 11, "en": "Purva Phalguni", "si": "පුවපල්", "lord": "venus"},
    {"id": 12, "en": "Uttara Phalguni", "si": "උත්‍රපල්", "lord": "sun"},
    {"id": 13, "en": "Hasta", "si": "හත", "lord": "moon"},
    {"id": 14, "en": "Chitra", "si": "සිත", "lord": "mars"},
    {"id": 15, "en": "Swati", "si": "සා", "lord": "rahu"},
    {"id": 16, "en": "Vishakha", "si": "විසා", "lord": "jupiter"},
    {"id": 17, "en": "Anuradha", "si": "අනුර", "lord": "saturn"},
    {"id": 18, "en": "Jyeshtha", "si": "දෙට", "lord": "mercury"},
    {"id": 19, "en": "Mula", "si": "මුල", "lord": "ketu"},
    {"id": 20, "en": "Purva Ashadha", "si": "පුවසල", "lord": "venus"},
    {"id": 21, "en": "Uttara Ashadha", "si": "උත්‍රසල", "lord": "sun"},
    {"id": 22, "en": "Shravana", "si": "සුවණ", "lord": "moon"},
    {"id": 23, "en": "Dhanishta", "si": "දෙනට", "lord": "mars"},
    {"id": 24, "en": "Shatabhisha", "si": "සියාවස", "lord": "rahu"},
    {"id": 25, "en": "Purva Bhadrapada", "si": "පුවපුටුප", "lord": "jupiter"},
    {"id": 26, "en": "Uttara Bhadrapada", "si": "උත්‍රපුටුප", "lord": "saturn"},
    {"id": 27, "en": "Revati", "si": "රේවතී", "lord": "mercury"},
]

# Planetary dignity (Uchcha = Exalted, Neecha = Debilitated, Swakshetra = Own sign)
PLANET_DIGNITY = {
    "sun": {"own": [5], "exalted": 1, "debilitated": 7},
    "moon": {"own": [4], "exalted": 2, "debilitated": 8},
    "mars": {"own": [1, 8], "exalted": 10, "debilitated": 4},
    "mercury": {"own": [3, 6], "exalted": 6, "debilitated": 12},
    "jupiter": {"own": [9, 12], "exalted": 4, "debilitated": 10},
    "venus": {"own": [2, 7], "exalted": 12, "debilitated": 6},
    "saturn": {"own": [10, 11], "exalted": 7, "debilitated": 1},
    "rahu": {"own": [11], "exalted": 2, "debilitated": 8},
    "ketu": {"own": [8], "exalted": 8, "debilitated": 2},
}

DIGNITY_SINHALA = {
    "exalted": "උච්ච",
    "own": "ස්වක්ෂේත්‍ර",
    "debilitated": "නීච",
    "neutral": "සම",
}
