"""
Authentic Sri Lankan 20 Porondam (Visi Porondam) Lookup Tables.
All 27 Nakshatras (1-indexed: 1=Ashwini .. 27=Revati) and 12 Rashis (1=Mesha .. 12=Meena).
"""

from typing import Dict, List, Set, Tuple

# 1. Gana (දේව / මනුෂ්‍ය / රාක්ෂ) — 1..27
GANA_MAP: Dict[int, str] = {
    1: "deva", 5: "deva", 7: "deva", 8: "deva", 13: "deva", 15: "deva", 17: "deva", 22: "deva", 27: "deva",
    2: "manushya", 4: "manushya", 6: "manushya", 11: "manushya", 12: "manushya", 20: "manushya", 21: "manushya", 25: "manushya", 26: "manushya",
    3: "rakshasa", 9: "rakshasa", 10: "rakshasa", 14: "rakshasa", 16: "rakshasa", 18: "rakshasa", 19: "rakshasa", 23: "rakshasa", 24: "rakshasa",
}
GANA_SI = {"deva": "දේව ගණ", "manushya": "මනුෂ්‍ය ගණ", "rakshasa": "රාක්ෂ ගණ"}

# 2. Yoni (Animal & Gender) — 1..27
YONI_MAP: Dict[int, Tuple[str, str, str]] = {
    1: ("horse", "අශ්ව", "M"),
    2: ("elephant", "ඇත්", "M"),
    3: ("sheep", "එළු", "F"),
    4: ("serpent", "සර්ප", "M"),
    5: ("serpent", "සර්ප", "F"),
    6: ("dog", "සුනඛ", "F"),
    7: ("cat", "බළල්", "F"),
    8: ("sheep", "එළු", "M"),
    9: ("cat", "බළල්", "M"),
    10: ("rat", "මූසික", "M"),
    11: ("rat", "මූසික", "F"),
    12: ("cow", "ගව", "M"),
    13: ("buffalo", "මී ගව", "F"),
    14: ("tiger", "ව්‍යාඝ්‍ර", "F"),
    15: ("buffalo", "මී ගව", "M"),
    16: ("tiger", "ව්‍යාඝ්‍ර", "M"),
    17: ("deer", "මුව", "F"),
    18: ("deer", "මුව", "M"),
    19: ("dog", "සුනඛ", "M"),
    20: ("monkey", "වඳුරු", "M"),
    21: ("mongoose", "මුගටි", "M"),
    22: ("monkey", "වඳුරු", "F"),
    23: ("lion", "සිංහ", "F"),
    24: ("horse", "අශ්ව", "F"),
    25: ("lion", "සිංහ", "M"),
    26: ("cow", "ගව", "F"),
    27: ("elephant", "ඇත්", "F"),
}

YONI_ENEMIES: Set[Tuple[str, str]] = {
    ("cow", "tiger"), ("tiger", "cow"),
    ("elephant", "lion"), ("lion", "elephant"),
    ("horse", "buffalo"), ("buffalo", "horse"),
    ("dog", "deer"), ("deer", "dog"),
    ("rat", "cat"), ("cat", "rat"),
    ("monkey", "sheep"), ("sheep", "monkey"),
    ("serpent", "mongoose"), ("mongoose", "serpent"),
}

# 3. Rajju (5 body-part groups) — 1..27
# Ascending: Pada(1), Kati(2), Nabhi(3), Kantha(4), Shira(5)
RAJJU_MAP: Dict[int, str] = {
    1: "pada", 9: "pada", 10: "pada", 18: "pada", 19: "pada", 27: "pada",
    2: "kati", 8: "kati", 11: "kati", 17: "kati", 20: "kati", 26: "kati",
    3: "nabhi", 7: "nabhi", 12: "nabhi", 16: "nabhi", 21: "nabhi", 25: "nabhi",
    4: "kantha", 6: "kantha", 13: "kantha", 15: "kantha", 22: "kantha", 24: "kantha",
    5: "shira", 14: "shira", 23: "shira",
}
RAJJU_SI = {
    "pada": "පාද රජ්ජු",
    "kati": "කටි රජ්ජු",
    "nabhi": "නාභි රජ්ජු",
    "kantha": "කණ්ඨ රජ්ජු",
    "shira": "ශිර රජ්ජු",
}

# 4. Vedha Pairs (1-indexed Nakshatra pairs that mutually obstruct)
VEDHA_PAIRS: Set[Tuple[int, int]] = {
    (1, 18), (18, 1),
    (2, 17), (17, 2),
    (3, 16), (16, 3),
    (4, 15), (15, 4),
    (6, 22), (22, 6),
    (7, 21), (21, 7),
    (8, 20), (20, 8),
    (9, 19), (19, 9),
    (10, 27), (27, 10),
    (11, 26), (26, 11),
    (12, 25), (25, 12),
    (13, 24), (24, 13),
    (5, 14), (14, 5),
    (5, 23), (23, 5),
    (14, 23), (23, 14),
}

# 5. Vruksha (Kiri = milky/auspicious tree vs Hara = non-milky tree)
KIRI_VRUKSHA_NAKS: Set[int] = {1, 3, 4, 5, 7, 8, 11, 12, 13, 16, 17, 20, 21, 22, 25, 26, 27}

# 6. Pakshi (5 Birds: 1=Bherunda, 2=Owl, 3=Crow, 4=Cock, 5=Peacock)
PAKSHI_MAP: Dict[int, str] = {
    **{n: "bherunda" for n in range(1, 6)},
    **{n: "owl" for n in range(6, 12)},
    **{n: "crow" for n in range(12, 17)},
    **{n: "cock" for n in range(17, 22)},
    **{n: "peacock" for n in range(22, 28)},
}
PAKSHI_SI = {
    "bherunda": "භේරුණ්ඩ",
    "owl": "බකමූණු",
    "crow": "කපුටු",
    "cock": "කුකුළු",
    "peacock": "මොනර",
}
PAKSHI_ENEMIES: Set[Tuple[str, str]] = {
    ("owl", "crow"), ("crow", "owl"),
    ("cock", "peacock"), ("peacock", "cock"),
    ("bherunda", "owl"), ("owl", "bherunda"),
}

# 7. Bhuta (5 Elements across 27 Nakshatras)
BHUTA_MAP: Dict[int, str] = {
    **{n: "earth" for n in range(1, 6)},
    **{n: "water" for n in range(6, 12)},
    **{n: "fire" for n in range(12, 17)},
    **{n: "air" for n in range(17, 23)},
    **{n: "ether" for n in range(23, 28)},
}
BHUTA_SI = {
    "earth": "පඨවි (පෘථිවි)",
    "water": "ආපෝ (ජල)",
    "fire": "තේජෝ (ගිනි)",
    "air": "වායෝ (වායු)",
    "ether": "ආකාශ",
}

# 8. Gotra (7 Sapta Rishi Gotras cycling across 27 Nakshatras)
GOTRA_LIST = [
    ("marichi", "මරීචි"),
    ("vashishta", "වශිෂ්ඨ"),
    ("angiras", "අංගිරස්"),
    ("atri", "අත්‍රි"),
    ("pulastya", "පුලස්ත්‍ය"),
    ("pulaha", "පුලහ"),
    ("kratu", "ක්‍රතු"),
]

# 9. Linga (Gender of Nakshatra: M / F)
MALE_NAKS: Set[int] = {1, 3, 5, 7, 8, 10, 12, 13, 15, 17, 19, 21, 22, 25}

# 10. Nadi (Adi/Vata, Madhya/Pitta, Antya/Kapha — classical 1-2-3-3-2-1 pattern)
_NADI_PATTERN = ["adi", "madhya", "antya", "antya", "madhya", "adi"]
NADI_MAP: Dict[int, str] = {n: _NADI_PATTERN[(n - 1) % 6] for n in range(1, 28)}
NADI_SI = {
    "adi": "ආදි (වාත) නාඩි",
    "madhya": "මධ්‍ය (පිත්ත) නාඩි",
    "antya": "අන්ත්‍ය (සෙම) නාඩි",
}

# 11. Vashya (Rashi attraction table — 1..12)
VASHYA_MAP: Dict[int, Set[int]] = {
    1: {5, 8},
    2: {4, 7},
    3: {6},
    4: {8, 9},
    5: {7},
    6: {3, 12},
    7: {6, 10},
    8: {4},
    9: {12},
    10: {1, 11},
    11: {1},
    12: {10},
}

# 12. Varna by Moon Rashi (4=Brahmin, 3=Kshatriya, 2=Vaishya, 1=Shudra)
RASHI_VARNA: Dict[int, Tuple[int, str]] = {
    4: (4, "බ්‍රාහ්මණ"), 8: (4, "බ්‍රාහ්මණ"), 12: (4, "බ්‍රාහ්මණ"),
    1: (3, "ක්ෂත්‍රිය"), 5: (3, "ක්ෂත්‍රිය"), 9: (3, "ක්ෂත්‍රිය"),
    2: (2, "වෛශ්‍ය"), 6: (2, "වෛශ්‍ය"), 10: (2, "වෛශ්‍ය"),
    3: (1, "ශුද්‍ර"), 7: (1, "ශුද්‍ර"), 11: (1, "ශුද්‍ර"),
}

# 13. Natural Planetary Friendship (Naisargika Maitri)
PLANET_FRIENDS: Dict[str, Set[str]] = {
    "sun": {"moon", "mars", "jupiter"},
    "moon": {"sun", "mercury"},
    "mars": {"sun", "moon", "jupiter"},
    "mercury": {"sun", "venus"},
    "jupiter": {"sun", "moon", "mars"},
    "venus": {"mercury", "saturn"},
    "saturn": {"mercury", "venus"},
}

PLANET_ENEMIES: Dict[str, Set[str]] = {
    "sun": {"venus", "saturn"},
    "moon": set(),
    "mars": {"mercury"},
    "mercury": {"moon"},
    "jupiter": {"mercury", "venus"},
    "venus": {"sun", "moon"},
    "saturn": {"sun", "moon", "mars"},
}


def planetary_relationship(p1: str, p2: str) -> str:
    """Return 'friend', 'neutral', or 'enemy' using classical Naisargika Maitri."""
    if p1 == p2:
        return "friend"
    r1 = "friend" if p2 in PLANET_FRIENDS.get(p1, set()) else ("enemy" if p2 in PLANET_ENEMIES.get(p1, set()) else "neutral")
    r2 = "friend" if p1 in PLANET_FRIENDS.get(p2, set()) else ("enemy" if p1 in PLANET_ENEMIES.get(p2, set()) else "neutral")

    if r1 == "friend" and r2 == "friend":
        return "friend"
    if (r1 == "friend" and r2 == "neutral") or (r2 == "friend" and r1 == "neutral"):
        return "friend"
    if r1 == "enemy" and r2 == "enemy":
        return "enemy"
    if (r1 == "enemy" and r2 == "neutral") or (r2 == "enemy" and r1 == "neutral"):
        return "enemy"
    return "neutral"
