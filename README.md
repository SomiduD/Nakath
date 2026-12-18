# ලංකා නැකැත් සහ කේන්දර (Lanka Nakath & Kendara)

100% Accurate Sri Lankan Sinhala Vedic Astrology, Nakath (Auspicious Times), and Horoscope (Kendara) web application built with **Next.js (TypeScript)**, **Tailwind CSS**, and a **Python FastAPI + Swiss Ephemeris (`pyswisseph`)** backend.

## 5-Phase Implementation Roadmap

- **Phase 1 (Complete):** Project architecture, `pyswisseph` Sidereal Engine (`SE_SIDM_LAHIRI`), Historical Sri Lankan Timezone Engine (1940–2006+: `UTC+5:30`, `UTC+6:00`, `UTC+6:30`), 70+ Sri Lankan cities across all 25 districts, Lagna (D1) & Navamsa (D9) calculations, Nakshatra & Pada, and Responsive Traditional Sri Lankan 12-House SVG Chart (`කොටු 12 කේන්දර සටහන`) with `Noto Sans Sinhala`.
- **Phase 2 (Complete):** Daily Panchanga (`පංචාංගය`: Tithi, Vara, Nakshatra, Yoga, Karana with exact end times), Swiss Ephemeris Sunrise/Sunset, Rahu Kalaya (`රාහු කාලය` day & night), Maru Sitina Dishawa (`මරු සිටින දිශාව` with 8-direction Sinhala compass), Subha Hora (`සුභ හෝරා` 24-hour planetary hours), and Personalized Nakath (`පුද්ගලික සුභ නැකැත්` via Tarabala & Chandrabala).
- **Phase 3 (Complete):** Vimshottari Dasha Engine (`විංශෝත්තරී මහා දශා, අතුරු දශා, විදශා`) with exact birth balance (`ගර්භ ශේෂය`), current active period detection, and interactive 120-year Sinhala timeline.
- **Phase 4 (Complete):** Sri Lankan 20 Porondam (`විසි පොරොන්දම්`) compatibility matching & Kuja / Shani Mangala Dosha checks with mutual cancellations.
- **Phase 5 (Complete):** Downloadable A4 Sinhala PDF Horoscope Reports (`කේන්දර වාර්තාව` at `/report`, plus PDF export on `/porondam`) with crisp HarfBuzz `Noto Sans Sinhala` shaping and vector SVG charts.

## Running Locally

### 1. Backend (FastAPI + Swiss Ephemeris)
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
API Docs: `http://127.0.0.1:8000/docs`

### 2. Frontend (Next.js + Tailwind CSS)
```powershell
cd frontend
npm run dev
```
App URL: `http://localhost:3000`
