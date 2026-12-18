"""
Authentic Sri Lankan Sinhala Panchanga & Nakath constants:
- 7 Varas (Weekdays) with Lords & Maru Sitina Dishawa
- 30 Tithis (15 Shukla / Pura + 15 Krishna / Ava)
- 27 Nitya Yogas
- 11 Karanas (7 Movable + 4 Fixed)
- 9 Tarabala (Nakshatra compatibility for daily Nakath)
- Hora sequence (Chaldean / Vedic planetary hours)
"""

from typing import Dict, List, TypedDict


class VaraInfo(TypedDict):
    weekday_sun0: int  # 0=Sunday, 1=Monday, ..., 6=Saturday
    en: str
    si: str
    lord_key: str
    lord_si: str
    rahu_segment: int  # 1..8 segment of daytime/nighttime
    maru_direction_en: str
    maru_direction_si: str
    safe_direction_si: str


VARAS: List[VaraInfo] = [
    {
        "weekday_sun0": 0,
        "en": "Sunday",
        "si": "ඉරිදා",
        "lord_key": "sun",
        "lord_si": "රවි",
        "rahu_segment": 8,
        "maru_direction_en": "North",
        "maru_direction_si": "උතුර",
        "safe_direction_si": "දකුණ / නැගෙනහිර",
    },
    {
        "weekday_sun0": 1,
        "en": "Monday",
        "si": "සඳුදා",
        "lord_key": "moon",
        "lord_si": "සඳු",
        "rahu_segment": 2,
        "maru_direction_en": "North-West",
        "maru_direction_si": "වයඹ",
        "safe_direction_si": "ගිනිකොණ / උතුර",
    },
    {
        "weekday_sun0": 2,
        "en": "Tuesday",
        "si": "අඟහරුවාදා",
        "lord_key": "mars",
        "lord_si": "කුජ",
        "rahu_segment": 7,
        "maru_direction_en": "West",
        "maru_direction_si": "බස්නාහිර",
        "safe_direction_si": "නැගෙනහිර / උතුර",
    },
    {
        "weekday_sun0": 3,
        "en": "Wednesday",
        "si": "බදාදා",
        "lord_key": "mercury",
        "lord_si": "බුධ",
        "rahu_segment": 5,
        "maru_direction_en": "South-West",
        "maru_direction_si": "නිරිත",
        "safe_direction_si": "ඊසාන / නැගෙනහිර",
    },
    {
        "weekday_sun0": 4,
        "en": "Thursday",
        "si": "බ්‍රහස්පතින්දා",
        "lord_key": "jupiter",
        "lord_si": "ගුරු",
        "rahu_segment": 6,
        "maru_direction_en": "South",
        "maru_direction_si": "දකුණ",
        "safe_direction_si": "උතුර / නැගෙනහිර",
    },
    {
        "weekday_sun0": 5,
        "en": "Friday",
        "si": "සිකුරාදා",
        "lord_key": "venus",
        "lord_si": "ශුක්‍ර",
        "rahu_segment": 4,
        "maru_direction_en": "South-East",
        "maru_direction_si": "ගිනිකොණ",
        "safe_direction_si": "වයඹ / උතුර",
    },
    {
        "weekday_sun0": 6,
        "en": "Saturday",
        "si": "සෙනසුරාදා",
        "lord_key": "saturn",
        "lord_si": "ශනි",
        "rahu_segment": 3,
        "maru_direction_en": "East",
        "maru_direction_si": "නැගෙනහිර",
        "safe_direction_si": "බස්නාහිර / උතුර",
    },
]


# 15 Tithi base names in authentic Sri Lankan Sinhala Litha terminology
TITHI_BASE_SI: List[str] = [
    "පෑළවිය",
    "දියවක",
    "තියවක",
    "ජලවක",
    "විසේනිය",
    "සැටවක",
    "සතවක",
    "අටවක",
    "නවවක",
    "දසවක",
    "එකොළොස්වක",
    "දොළොස්වක",
    "තෙළෙස්වක",
    "තුදුස්වක",
    "පසළොස්වක",  # 15th in Shukla (Pura Pasaloswaka); 30th is Amavaka (අමාවක)
]

TITHI_BASE_EN: List[str] = [
    "Pratipada",
    "Dwitiya",
    "Tritiya",
    "Chaturthi",
    "Panchami",
    "Shashthi",
    "Saptami",
    "Ashtami",
    "Navami",
    "Dashami",
    "Ekadashi",
    "Dwadashi",
    "Trayodashi",
    "Chaturdashi",
    "Purnima",
]

# Rikta (empty/inauspicious for starts) Tithis: 4, 9, 14, 19, 24, 29, plus Amavasya (30)
RIKTA_TITHIS = {4, 9, 14, 19, 24, 29, 30}


# 27 Nitya Yogas (Sri Lankan Sinhala names)
YOGAS: List[Dict[str, str | int | bool]] = [
    {"id": 1, "en": "Vishkumbha", "si": "විෂ්කම්භ", "auspicious": False},
    {"id": 2, "en": "Priti", "si": "ප්‍රීති", "auspicious": True},
    {"id": 3, "en": "Ayushman", "si": "ආයුෂ්මන්", "auspicious": True},
    {"id": 4, "en": "Saubhagya", "si": "සෞභාග්‍ය", "auspicious": True},
    {"id": 5, "en": "Shobhana", "si": "ශෝභන", "auspicious": True},
    {"id": 6, "en": "Atiganda", "si": "අතිගණ්ඩ", "auspicious": False},
    {"id": 7, "en": "Sukarma", "si": "සුකර්ම", "auspicious": True},
    {"id": 8, "en": "Dhriti", "si": "ධෘති", "auspicious": True},
    {"id": 9, "en": "Shula", "si": "ශූල", "auspicious": False},
    {"id": 10, "en": "Ganda", "si": "ගණ්ඩ", "auspicious": False},
    {"id": 11, "en": "Vriddhi", "si": "වෘද්ධි", "auspicious": True},
    {"id": 12, "en": "Dhruva", "si": "ධ්‍රැව", "auspicious": True},
    {"id": 13, "en": "Vyaghata", "si": "ව්‍යාඝාත", "auspicious": False},
    {"id": 14, "en": "Harshana", "si": "හර්ෂණ", "auspicious": True},
    {"id": 15, "en": "Vajra", "si": "වජ්‍ර", "auspicious": False},
    {"id": 16, "en": "Siddhi", "si": "සිද්ධි", "auspicious": True},
    {"id": 17, "en": "Vyatipata", "si": "ව්‍යතිපාත", "auspicious": False},
    {"id": 18, "en": "Variyan", "si": "වාරියන්", "auspicious": True},
    {"id": 19, "en": "Parigha", "si": "පරිඝ", "auspicious": False},
    {"id": 20, "en": "Shiva", "si": "ශිව", "auspicious": True},
    {"id": 21, "en": "Siddha", "si": "සිද්ධ", "auspicious": True},
    {"id": 22, "en": "Sadhya", "si": "සාධ්‍ය", "auspicious": True},
    {"id": 23, "en": "Shubha", "si": "ශුභ", "auspicious": True},
    {"id": 24, "en": "Shukla", "si": "ශුක්ල", "auspicious": True},
    {"id": 25, "en": "Brahma", "si": "බ්‍රහ්ම", "auspicious": True},
    {"id": 26, "en": "Indra", "si": "ඉන්ද්‍ර", "auspicious": True},
    {"id": 27, "en": "Vaidhriti", "si": "වෛධෘති", "auspicious": False},
]


# 7 Movable Karanas (slots 1..56) and 4 Fixed Karanas (slots 0, 57, 58, 59)
MOVABLE_KARANAS = [
    {"en": "Bava", "si": "බව", "auspicious": True},
    {"en": "Balava", "si": "බාලව", "auspicious": True},
    {"en": "Kaulava", "si": "කෞලව", "auspicious": True},
    {"en": "Taitila", "si": "තෛතිල", "auspicious": True},
    {"en": "Garaja", "si": "ගරජ", "auspicious": True},
    {"en": "Vanija", "si": "වණිජ", "auspicious": True},
    {"en": "Vishti (Bhadra)", "si": "විෂ්ටි (භද්‍රා)", "auspicious": False},
]

FIXED_KARANAS = {
    0: {"en": "Kimstughna", "si": "කිංස්තුඝ්න", "auspicious": True},
    57: {"en": "Shakuni", "si": "ශකුනි", "auspicious": False},
    58: {"en": "Chatushpada", "si": "චතුෂ්පාද", "auspicious": False},
    59: {"en": "Naga", "si": "නාග", "auspicious": False},
}


# Vedic / Chaldean Hora sequence (descending orbital period order)
HORA_SEQUENCE = ["sun", "venus", "mercury", "moon", "saturn", "jupiter", "mars"]

HORA_QUALITY = {
    "jupiter": {"quality": "auspicious", "quality_si": "අති සුභ", "purpose_si": "අධ්‍යාපන, විවාහ, ව්‍යාපාර හා සියලු සුභ කටයුතු"},
    "venus": {"quality": "auspicious", "quality_si": "සුභ", "purpose_si": "කලා, ගෘහාරම්භ, විවාහ හා මිලදී ගැනීම්"},
    "mercury": {"quality": "auspicious", "quality_si": "සුභ", "purpose_si": "වෙළෙඳාම්, ගිවිසුම්, ලේඛන හා ගමන්"},
    "moon": {"quality": "auspicious", "quality_si": "සුභ", "purpose_si": "ගොවිතැන්, ජල කටයුතු, ප්‍රියසම්භාෂණ හා ආරම්භක වැඩ"},
    "sun": {"quality": "moderate", "quality_si": "මධ්‍යම", "purpose_si": "රාජ්‍ය හා පරිපාලන කටයුතු සඳහා යෝග්‍යයි"},
    "mars": {"quality": "inauspicious", "quality_si": "අසුභ", "purpose_si": "සාමාන්‍ය සුභ කටයුතු සඳහා මඟහැරීම සුදුසුයි"},
    "saturn": {"quality": "inauspicious", "quality_si": "අසුභ", "purpose_si": "නව සුභ කටයුතු ආරම්භය සඳහා මඟහැරීම සුදුසුයි"},
}


# 9 Tarabala categories (for personalized Nakath)
TARABALA_TABLE = [
    {"id": 1, "en": "Janma", "si": "ජන්ම", "status": "moderate", "status_si": "මධ්‍යම", "desc_si": "උපන් නැකත — ශාරීරික සුවය ගැන සැලකිලිමත් වන්න"},
    {"id": 2, "en": "Sampat", "si": "සම්පත්", "status": "auspicious", "status_si": "අති සුභ", "desc_si": "ධන සම්පත් හා සාර්ථකත්වය ලැබේ"},
    {"id": 3, "en": "Vipat", "si": "විපත්", "status": "inauspicious", "status_si": "අසුභ", "desc_si": "බාධක හා අනතුරු ඇතිවිය හැක — මඟහරින්න"},
    {"id": 4, "en": "Kshema", "si": "ක්ෂේම", "status": "auspicious", "status_si": "සුභ", "desc_si": "සැනසීම, සෞභාග්‍යය හා ආරක්ෂාව ලැබේ"},
    {"id": 5, "en": "Pratyari", "si": "ප්‍රත්‍යාරි", "status": "inauspicious", "status_si": "අසුභ", "desc_si": "විරෝධතා හා ප්‍රමාදයන් ඇතිවිය හැක — මඟහරින්න"},
    {"id": 6, "en": "Sadhaka", "si": "සාධක", "status": "auspicious", "status_si": "අති සුභ", "desc_si": "අරමුණු හා බලාපොරොත්තු ඉටුවේ"},
    {"id": 7, "en": "Vadha", "si": "වධ", "status": "inauspicious", "status_si": "අසුභ", "desc_si": "හානිදායකයි — සුභ කටයුතු සඳහා අගුණයි"},
    {"id": 8, "en": "Maitri", "si": "මෛත්‍රී", "status": "auspicious", "status_si": "සුභ", "desc_si": "මිත්‍රත්වය, සහයෝගය හා යහපත් ප්‍රතිඵල"},
    {"id": 9, "en": "Parama Maitri", "si": "පරම මෛත්‍රී", "status": "auspicious", "status_si": "අති සුභ", "desc_si": "ඉතාමත් උසස් සුභ ඵල ගෙනදේ"},
]
