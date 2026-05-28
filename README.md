# Nakshatra — Vedic Astrology Engine

A Parashari Jyotish computation engine with an interactive CLI. Built on Swiss Ephemeris for JHora-accurate planetary positions.

---

## Features

| Feature | Details |
|---|---|
| **Birth Chart (D1)** | All 9 planets + Lagna, degrees, nakshatra, pada, dignity, Chara Karaka |
| **16 Divisional Charts** | D1 through D60 (Navamsa, Dasamsa, Shashtiamsa, etc.) |
| **Vimshottari Dasha** | Full 120-year timeline, Antar + Pratyantar, date lookup |
| **Graha Drishti** | Parashari aspect matrix — all planets × all planets |
| **Sade Sati & Dhaiya** | Historical + future periods, active status |
| **Graha Maitri** | Natural, Tatkalika, and Panchadha (compound) friendship |
| **Ashtakavarga** | Bhinnashtakavarga (per planet) + Sarvashtakavarga |
| **Yoga Analysis** | 49 classical yogas — Pancha Mahapurusha, Raj, Dhana, Chandra, and more — with cancellation and strength |
| **Transits** | Current sky vs natal, any date, Ashtakavarga bindus, aspects to natal planets |
| **Transit Timeline** | Slow planet sign ingresses over any date range, correlated with running dasha |
| **Dasha × Transit** | Transits during a specific Maha/Antar dasha — key observations, double transit detection |

---

## Accuracy

All planetary longitudes are within **1 arcminute (0.0167°)** of Jagannath Hora (JHora) output.

- Tropical positions from Swiss Ephemeris (`pyswisseph`)
- Ayanamsa subtracted manually — never `SEFLG_SIDEREAL`
- Supports Lahiri, Raman, KP, and Yukteshwar ayanamsas
- True Node or Mean Node for Rahu/Ketu

---

## Installation

**Requirements:** Python 3.11+, [uv](https://github.com/astral-sh/uv)

```bash
git clone https://github.com/YOUR_USERNAME/nakshatra.git
cd nakshatra
uv sync
```

Optional — download Swiss Ephemeris data files for extended date range into `ephe/`:
```
https://www.astro.com/swisseph/ephe/
```
Without them, the built-in Moshier fallback is used (accurate for 1800–2400 CE).

---

## Usage

```bash
uv run python cli/app.py
```

You will be prompted for birth details (date, time, timezone, coordinates, ayanamsa). Everything is computed once at startup; the interactive menu lets you explore all features.

```
MAIN MENU
  1. Birth Chart (D1 — full detail)
  2. Divisional Charts
  3. Vimshottari Dasha
  4. Graha Drishti (Planetary Aspects)
  5. Sade Sati & Dhaiya
  6. Graha Maitri (Planetary Friendship)
  7. Ashtakavarga
  8. Yoga Analysis
  9. Transits & Transit Timeline
```

---

## Project Structure

```
src/nakshatra/
├── core/               # Swiss Ephemeris wrapper, models, varga algorithms
│   ├── enums/          # Planet, Sign, Nakshatra, Ayanamsa, VargaType
│   ├── models/         # BirthData, PlanetPosition, Horoscope (Pydantic v2)
│   ├── ephemeris/      # SwissEphemerisBackend
│   ├── charts/         # 4 varga algorithms, registry for all 16 charts
│   └── calculator.py   # HoroscopeCalculator (public facade)
│
└── analysis/
    ├── dasha/          # Vimshottari calculator + timeline models
    ├── drishti/        # Graha Drishti aspect calculator
    ├── karaka/         # Chara Karaka (Jaimini 7-planet scheme)
    ├── sadesati/       # Sade Sati & Dhaiya period scanner
    ├── maitri/         # Natural + Tatkalika + Panchadha friendship
    ├── ashtakavarga/   # Bhinnashtakavarga + Sarvashtakavarga
    ├── yoga/           # Data-driven yoga engine (yogas.json, 49 yogas)
    └── transits/       # Transit calculator + slow planet timeline scanner

cli/                    # Interactive CLI + display helpers
data/yogas.json         # 49 yoga definitions with conditions, cancellation, strength
```

---

## Yoga Engine

Yogas are defined in `data/yogas.json` — a data-driven rule engine with composable conditions:

```json
{
  "id": "ruchaka",
  "name": "Ruchaka Yoga",
  "category": "pancha_mahapurusha",
  "conditions": {
    "all": [
      { "type": "planet_in_house_type", "planet": "MARS", "house_type": "kendra" },
      { "type": "planet_dignity",       "planet": "MARS", "values": ["exalted", "own"] }
    ]
  },
  "cancellation": [...],
  "strength": { "very_strong": [...], "strong": [...], "weak": [...] }
}
```

Covered categories: Pancha Mahapurusha, Raj, Dhana, Chandra, Surya, Special, Nabhasa, Arishta.

---

## Roadmap

- [ ] Upa Graha (Gulika, Mandi)
- [ ] Planetary War (Graha Yuddha)
- [ ] Badhaka planets
- [ ] Argala & Virodhargala
- [ ] Shadbala & Bhava Bala
- [ ] AI-based predictions (Parashari + Jaimini)
- [ ] REST API + web interface

---

## Dependencies

```toml
pyswisseph >= 2.10.3
pydantic   >= 2.0
```

---

## License

MIT
