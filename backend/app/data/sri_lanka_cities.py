"""
Comprehensive Sri Lankan Cities & Towns Database.
Covers all 25 administrative districts and major towns with exact WGS84 coordinates.
"""

from typing import List, Optional, TypedDict


class SriLankaCity(TypedDict):
    id: str
    name_en: str
    name_si: str
    district_en: str
    district_si: str
    province_en: str
    latitude: float
    longitude: float
    elevation_m: int


SRI_LANKA_CITIES: List[SriLankaCity] = [
    # Western Province
    {"id": "colombo", "name_en": "Colombo", "name_si": "කොළඹ", "district_en": "Colombo", "district_si": "කොළඹ", "province_en": "Western", "latitude": 6.9271, "longitude": 79.8612, "elevation_m": 7},
    {"id": "sri-jayawardenepura-kotte", "name_en": "Sri Jayawardenepura Kotte", "name_si": "ශ්‍රී ජයවර්ධනපුර කෝට්ටේ", "district_en": "Colombo", "district_si": "කොළඹ", "province_en": "Western", "latitude": 6.8941, "longitude": 79.9025, "elevation_m": 15},
    {"id": "dehiwala", "name_en": "Dehiwala-Mount Lavinia", "name_si": "දෙහිවල - ගල්කිස්ස", "district_en": "Colombo", "district_si": "කොළඹ", "province_en": "Western", "latitude": 6.8511, "longitude": 79.8659, "elevation_m": 12},
    {"id": "moratuwa", "name_en": "Moratuwa", "name_si": "මොරටුව", "district_en": "Colombo", "district_si": "කොළඹ", "province_en": "Western", "latitude": 6.7730, "longitude": 79.8816, "elevation_m": 10},
    {"id": "maharagama", "name_en": "Maharagama", "name_si": "මහරගම", "district_en": "Colombo", "district_si": "කොළඹ", "province_en": "Western", "latitude": 6.8480, "longitude": 79.9265, "elevation_m": 24},
    {"id": "nugegoda", "name_en": "Nugegoda", "name_si": "නුගේගොඩ", "district_en": "Colombo", "district_si": "කොළඹ", "province_en": "Western", "latitude": 6.8649, "longitude": 79.8997, "elevation_m": 15},
    {"id": "homagama", "name_en": "Homagama", "name_si": "හෝමාගම", "district_en": "Colombo", "district_si": "කොළඹ", "province_en": "Western", "latitude": 6.8440, "longitude": 80.0024, "elevation_m": 32},
    {"id": "avissawella", "name_en": "Avissawella", "name_si": "අවිස්සාවේල්ල", "district_en": "Colombo", "district_si": "කොළඹ", "province_en": "Western", "latitude": 6.9522, "longitude": 80.2126, "elevation_m": 54},
    {"id": "kaduwela", "name_en": "Kaduwela", "name_si": "කඩුවෙල", "district_en": "Colombo", "district_si": "කොළඹ", "province_en": "Western", "latitude": 6.9357, "longitude": 79.9843, "elevation_m": 18},
    {"id": "gampaha", "name_en": "Gampaha", "name_si": "ගම්පහ", "district_en": "Gampaha", "district_si": "ගම්පහ", "province_en": "Western", "latitude": 7.0917, "longitude": 79.9999, "elevation_m": 17},
    {"id": "negombo", "name_en": "Negombo", "name_si": "මීගමුව", "district_en": "Gampaha", "district_si": "ගම්පහ", "province_en": "Western", "latitude": 7.2008, "longitude": 79.8737, "elevation_m": 4},
    {"id": "kelaniya", "name_en": "Kelaniya", "name_si": "කැලණිය", "district_en": "Gampaha", "district_si": "ගම්පහ", "province_en": "Western", "latitude": 6.9553, "longitude": 79.9220, "elevation_m": 11},
    {"id": "wattala", "name_en": "Wattala", "name_si": "වත්තල", "district_en": "Gampaha", "district_si": "ගම්පහ", "province_en": "Western", "latitude": 6.9892, "longitude": 79.8917, "elevation_m": 6},
    {"id": "ja-ela", "name_en": "Ja-Ela", "name_si": "ජා-ඇල", "district_en": "Gampaha", "district_si": "ගම්පහ", "province_en": "Western", "latitude": 7.0744, "longitude": 79.8919, "elevation_m": 8},
    {"id": "minuwangoda", "name_en": "Minuwangoda", "name_si": "මිනුවන්ගොඩ", "district_en": "Gampaha", "district_si": "ගම්පහ", "province_en": "Western", "latitude": 7.1663, "longitude": 79.9533, "elevation_m": 19},
    {"id": "nittambuwa", "name_en": "Nittambuwa", "name_si": "නිට්ටඹුව", "district_en": "Gampaha", "district_si": "ගම්පහ", "province_en": "Western", "latitude": 7.1436, "longitude": 80.0956, "elevation_m": 37},
    {"id": "kalutara", "name_en": "Kalutara", "name_si": "කළුතර", "district_en": "Kalutara", "district_si": "කළුතර", "province_en": "Western", "latitude": 6.5854, "longitude": 79.9607, "elevation_m": 10},
    {"id": "panadura", "name_en": "Panadura", "name_si": "පානදුර", "district_en": "Kalutara", "district_si": "කළුතර", "province_en": "Western", "latitude": 6.7132, "longitude": 79.9026, "elevation_m": 10},
    {"id": "horana", "name_en": "Horana", "name_si": "හොරණ", "district_en": "Kalutara", "district_si": "කළුතර", "province_en": "Western", "latitude": 6.7159, "longitude": 80.0626, "elevation_m": 32},
    {"id": "beruwala", "name_en": "Beruwala", "name_si": "බේරුවල", "district_en": "Kalutara", "district_si": "කළුතර", "province_en": "Western", "latitude": 6.4788, "longitude": 79.9828, "elevation_m": 8},
    {"id": "matugama", "name_en": "Matugama", "name_si": "මතුගම", "district_en": "Kalutara", "district_si": "කළුතර", "province_en": "Western", "latitude": 6.5218, "longitude": 80.1140, "elevation_m": 30},

    # Central Province
    {"id": "kandy", "name_en": "Kandy", "name_si": "මහනුවර", "district_en": "Kandy", "district_si": "මහනුවර", "province_en": "Central", "latitude": 7.2906, "longitude": 80.6337, "elevation_m": 500},
    {"id": "peradeniya", "name_en": "Peradeniya", "name_si": "පේරාදෙණිය", "district_en": "Kandy", "district_si": "මහනුවර", "province_en": "Central", "latitude": 7.2708, "longitude": 80.5938, "elevation_m": 496},
    {"id": "gampola", "name_en": "Gampola", "name_si": "ගම්පොළ", "district_en": "Kandy", "district_si": "මහනුවර", "province_en": "Central", "latitude": 7.1643, "longitude": 80.5696, "elevation_m": 480},
    {"id": "nawalapitiya", "name_en": "Nawalapitiya", "name_si": "නාවලපිටිය", "district_en": "Kandy", "district_si": "මහනුවර", "province_en": "Central", "latitude": 7.0537, "longitude": 80.5335, "elevation_m": 584},
    {"id": "matale", "name_en": "Matale", "name_si": "මාතලේ", "district_en": "Matale", "district_si": "මාතලේ", "province_en": "Central", "latitude": 7.4675, "longitude": 80.6234, "elevation_m": 364},
    {"id": "dambulla", "name_en": "Dambulla", "name_si": "දඹුල්ල", "district_en": "Matale", "district_si": "මාතලේ", "province_en": "Central", "latitude": 7.8731, "longitude": 80.6517, "elevation_m": 168},
    {"id": "nuwara-eliya", "name_en": "Nuwara Eliya", "name_si": "නුවරඑළිය", "district_en": "Nuwara Eliya", "district_si": "නුවරඑළිය", "province_en": "Central", "latitude": 6.9497, "longitude": 80.7891, "elevation_m": 1868},
    {"id": "hatton", "name_en": "Hatton", "name_si": "හැටන්", "district_en": "Nuwara Eliya", "district_si": "නුවරඑළිය", "province_en": "Central", "latitude": 6.8916, "longitude": 80.5955, "elevation_m": 1271},

    # Southern Province
    {"id": "galle", "name_en": "Galle", "name_si": "ගාල්ල", "district_en": "Galle", "district_si": "ගාල්ල", "province_en": "Southern", "latitude": 6.0535, "longitude": 80.2210, "elevation_m": 12},
    {"id": "ambalangoda", "name_en": "Ambalangoda", "name_si": "අම්බලන්ගොඩ", "district_en": "Galle", "district_si": "ගාල්ල", "province_en": "Southern", "latitude": 6.2355, "longitude": 80.0538, "elevation_m": 13},
    {"id": "elpitiya", "name_en": "Elpitiya", "name_si": "ඇල්පිටිය", "district_en": "Galle", "district_si": "ගාල්ල", "province_en": "Southern", "latitude": 6.2917, "longitude": 80.1614, "elevation_m": 45},
    {"id": "matara", "name_en": "Matara", "name_si": "මාතර", "district_en": "Matara", "district_si": "මාතර", "province_en": "Southern", "latitude": 5.9549, "longitude": 80.5550, "elevation_m": 9},
    {"id": "weligama", "name_en": "Weligama", "name_si": "වැලිගම", "district_en": "Matara", "district_si": "මාතර", "province_en": "Southern", "latitude": 5.9739, "longitude": 80.4297, "elevation_m": 10},
    {"id": "akuressa", "name_en": "Akuressa", "name_si": "අකුරැස්ස", "district_en": "Matara", "district_si": "මාතර", "province_en": "Southern", "latitude": 6.0982, "longitude": 80.4782, "elevation_m": 25},
    {"id": "hambantota", "name_en": "Hambantota", "name_si": "හම්බන්තොට", "district_en": "Hambantota", "district_si": "හම්බන්තොට", "province_en": "Southern", "latitude": 6.1429, "longitude": 81.1212, "elevation_m": 16},
    {"id": "tangalle", "name_en": "Tangalle", "name_si": "තංගල්ල", "district_en": "Hambantota", "district_si": "හම්බන්තොට", "province_en": "Southern", "latitude": 6.0243, "longitude": 80.7941, "elevation_m": 18},
    {"id": "tissamaharama", "name_en": "Tissamaharama", "name_si": "තිස්සමහාරාමය", "district_en": "Hambantota", "district_si": "හම්බන්තොට", "province_en": "Southern", "latitude": 6.2792, "longitude": 81.2877, "elevation_m": 25},

    # Northern Province
    {"id": "jaffna", "name_en": "Jaffna", "name_si": "යාපනය", "district_en": "Jaffna", "district_si": "යාපනය", "province_en": "Northern", "latitude": 9.6615, "longitude": 80.0255, "elevation_m": 5},
    {"id": "chavakachcheri", "name_en": "Chavakachcheri", "name_si": "චාවකච්චේරි", "district_en": "Jaffna", "district_si": "යාපනය", "province_en": "Northern", "latitude": 9.6619, "longitude": 80.1654, "elevation_m": 6},
    {"id": "point-pedro", "name_en": "Point Pedro", "name_si": "පේදුරුතුඩුව", "district_en": "Jaffna", "district_si": "යාපනය", "province_en": "Northern", "latitude": 9.8167, "longitude": 80.2333, "elevation_m": 4},
    {"id": "kilinochchi", "name_en": "Kilinochchi", "name_si": "කිලිනොච්චිය", "district_en": "Kilinochchi", "district_si": "කිලිනොච්චිය", "province_en": "Northern", "latitude": 9.3803, "longitude": 80.3770, "elevation_m": 15},
    {"id": "mannar", "name_en": "Mannar", "name_si": "මන්නාරම", "district_en": "Mannar", "district_si": "මන්නාරම", "province_en": "Northern", "latitude": 8.9810, "longitude": 79.9044, "elevation_m": 6},
    {"id": "vavuniya", "name_en": "Vavuniya", "name_si": "වවුනියාව", "district_en": "Vavuniya", "district_si": "වවුනියාව", "province_en": "Northern", "latitude": 8.7542, "longitude": 80.4982, "elevation_m": 104},
    {"id": "mullaitivu", "name_en": "Mullaitivu", "name_si": "මුලතිව්", "district_en": "Mullaitivu", "district_si": "මුලතිව්", "province_en": "Northern", "latitude": 9.2671, "longitude": 80.8142, "elevation_m": 8},

    # Eastern Province
    {"id": "trincomalee", "name_en": "Trincomalee", "name_si": "ත්‍රිකුණාමලය", "district_en": "Trincomalee", "district_si": "ත්‍රිකුණාමලය", "province_en": "Eastern", "latitude": 8.5874, "longitude": 81.2152, "elevation_m": 8},
    {"id": "batticaloa", "name_en": "Batticaloa", "name_si": "මඩකලපුව", "district_en": "Batticaloa", "district_si": "මඩකලපුව", "province_en": "Eastern", "latitude": 7.7310, "longitude": 81.6747, "elevation_m": 5},
    {"id": "ampara", "name_en": "Ampara", "name_si": "අම්පාර", "district_en": "Ampara", "district_si": "අම්පාර", "province_en": "Eastern", "latitude": 7.2975, "longitude": 81.6820, "elevation_m": 28},
    {"id": "kalmunai", "name_en": "Kalmunai", "name_si": "කල්මුණේ", "district_en": "Ampara", "district_si": "අම්පාර", "province_en": "Eastern", "latitude": 7.4090, "longitude": 81.8347, "elevation_m": 6},
    {"id": "akkaraipattu", "name_en": "Akkaraipattu", "name_si": "අක්කරපත්තුව", "district_en": "Ampara", "district_si": "අම්පාර", "province_en": "Eastern", "latitude": 7.2167, "longitude": 81.8500, "elevation_m": 8},

    # North Western Province
    {"id": "kurunegala", "name_en": "Kurunegala", "name_si": "කුරුණෑගල", "district_en": "Kurunegala", "district_si": "කුරුණෑගල", "province_en": "North Western", "latitude": 7.4863, "longitude": 80.3647, "elevation_m": 116},
    {"id": "kuliyapitiya", "name_en": "Kuliyapitiya", "name_si": "කුලියාපිටිය", "district_en": "Kurunegala", "district_si": "කුරුණෑගල", "province_en": "North Western", "latitude": 7.4688, "longitude": 80.0401, "elevation_m": 52},
    {"id": "narammala", "name_en": "Narammala", "name_si": "නාරම්මල", "district_en": "Kurunegala", "district_si": "කුරුණෑගල", "province_en": "North Western", "latitude": 7.4326, "longitude": 80.2144, "elevation_m": 78},
    {"id": "puttalam", "name_en": "Puttalam", "name_si": "පුත්තලම", "district_en": "Puttalam", "district_si": "පුත්තලම", "province_en": "North Western", "latitude": 8.0408, "longitude": 79.8394, "elevation_m": 4},
    {"id": "chilaw", "name_en": "Chilaw", "name_si": "හලාවත", "district_en": "Puttalam", "district_si": "පුත්තලම", "province_en": "North Western", "latitude": 7.5758, "longitude": 79.7953, "elevation_m": 5},
    {"id": "wennappuwa", "name_en": "Wennappuwa", "name_si": "වෙන්නප්පුව", "district_en": "Puttalam", "district_si": "පුත්තලම", "province_en": "North Western", "latitude": 7.3414, "longitude": 79.8407, "elevation_m": 9},

    # North Central Province
    {"id": "anuradhapura", "name_en": "Anuradhapura", "name_si": "අනුරාධපුරය", "district_en": "Anuradhapura", "district_si": "අනුරාධපුරය", "province_en": "North Central", "latitude": 8.3114, "longitude": 80.4037, "elevation_m": 81},
    {"id": "kekirawa", "name_en": "Kekirawa", "name_si": "කැකිරාව", "district_en": "Anuradhapura", "district_si": "අනුරාධපුරය", "province_en": "North Central", "latitude": 8.0398, "longitude": 80.5973, "elevation_m": 152},
    {"id": "polonnaruwa", "name_en": "Polonnaruwa", "name_si": "පොළොන්නරුව", "district_en": "Polonnaruwa", "district_si": "පොළොන්නරුව", "province_en": "North Central", "latitude": 7.9403, "longitude": 81.0188, "elevation_m": 58},
    {"id": "hingurakgoda", "name_en": "Hingurakgoda", "name_si": "හිඟුරක්ගොඩ", "district_en": "Polonnaruwa", "district_si": "පොළොන්නරුව", "province_en": "North Central", "latitude": 8.0396, "longitude": 80.9554, "elevation_m": 67},

    # Uva Province
    {"id": "badulla", "name_en": "Badulla", "name_si": "බදුල්ල", "district_en": "Badulla", "district_si": "බදුල්ල", "province_en": "Uva", "latitude": 6.9934, "longitude": 81.0550, "elevation_m": 680},
    {"id": "bandarawela", "name_en": "Bandarawela", "name_si": "බණ්ඩාරවෙල", "district_en": "Badulla", "district_si": "බදුල්ල", "province_en": "Uva", "latitude": 6.8329, "longitude": 80.9852, "elevation_m": 1225},
    {"id": "welimada", "name_en": "Welimada", "name_si": "වැලිමඩ", "district_en": "Badulla", "district_si": "බදුල්ල", "province_en": "Uva", "latitude": 6.9006, "longitude": 80.9167, "elevation_m": 1050},
    {"id": "mahiyanganaya", "name_en": "Mahiyanganaya", "name_si": "මහියංගණය", "district_en": "Badulla", "district_si": "බදුල්ල", "province_en": "Uva", "latitude": 7.3333, "longitude": 80.9833, "elevation_m": 92},
    {"id": "moneragala", "name_en": "Moneragala", "name_si": "මොනරාගල", "district_en": "Moneragala", "district_si": "මොනරාගල", "province_en": "Uva", "latitude": 6.8728, "longitude": 81.3507, "elevation_m": 152},
    {"id": "wellawaya", "name_en": "Wellawaya", "name_si": "වැල්ලවාය", "district_en": "Moneragala", "district_si": "මොනරාගල", "province_en": "Uva", "latitude": 6.7369, "longitude": 81.1028, "elevation_m": 195},
    {"id": "kataragama", "name_en": "Kataragama", "name_si": "කතරගම", "district_en": "Moneragala", "district_si": "මොනරාගල", "province_en": "Uva", "latitude": 6.4136, "longitude": 81.3324, "elevation_m": 42},

    # Sabaragamuwa Province
    {"id": "ratnapura", "name_en": "Ratnapura", "name_si": "රත්නපුරය", "district_en": "Ratnapura", "district_si": "රත්නපුරය", "province_en": "Sabaragamuwa", "latitude": 6.6828, "longitude": 80.3992, "elevation_m": 34},
    {"id": "embilipitiya", "name_en": "Embilipitiya", "name_si": "ඇඹිලිපිටිය", "district_en": "Ratnapura", "district_si": "රත්නපුරය", "province_en": "Sabaragamuwa", "latitude": 6.3372, "longitude": 80.8492, "elevation_m": 67},
    {"id": "balangoda", "name_en": "Balangoda", "name_si": "බළන්ගොඩ", "district_en": "Ratnapura", "district_si": "රත්නපුරය", "province_en": "Sabaragamuwa", "latitude": 6.6500, "longitude": 80.7000, "elevation_m": 530},
    {"id": "kegalle", "name_en": "Kegalle", "name_si": "කෑගල්ල", "district_en": "Kegalle", "district_si": "කෑගල්ල", "province_en": "Sabaragamuwa", "latitude": 7.2513, "longitude": 80.3464, "elevation_m": 165},
    {"id": "mawanella", "name_en": "Mawanella", "name_si": "මාවනැල්ල", "district_en": "Kegalle", "district_si": "කෑගල්ල", "province_en": "Sabaragamuwa", "latitude": 7.2528, "longitude": 80.4455, "elevation_m": 225},
    {"id": "warakapola", "name_en": "Warakapola", "name_si": "වරකාපොළ", "district_en": "Kegalle", "district_si": "කෑගල්ල", "province_en": "Sabaragamuwa", "latitude": 7.2269, "longitude": 80.1972, "elevation_m": 75},
]


def get_city_by_id(city_id: str) -> Optional[SriLankaCity]:
    for city in SRI_LANKA_CITIES:
        if city["id"] == city_id:
            return city
    return None


def search_cities(query: str) -> List[SriLankaCity]:
    q = query.strip().lower()
    if not q:
        return SRI_LANKA_CITIES
    return [
        city
        for city in SRI_LANKA_CITIES
        if q in city["name_en"].lower()
        or q in city["name_si"]
        or q in city["district_en"].lower()
        or q in city["district_si"]
    ]
