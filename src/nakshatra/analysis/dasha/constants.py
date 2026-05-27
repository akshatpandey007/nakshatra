from __future__ import annotations

from nakshatra.core.enums.planet import Planet

# Fixed dasha sequence (Vimshottari)
DASHA_ORDER: tuple[Planet, ...] = (
    Planet.KETU,
    Planet.VENUS,
    Planet.SUN,
    Planet.MOON,
    Planet.MARS,
    Planet.RAHU,
    Planet.JUPITER,
    Planet.SATURN,
    Planet.MERCURY,
)

# Duration of each Maha Dasha in years (total = 120)
DASHA_YEARS: dict[Planet, int] = {
    Planet.KETU:    7,
    Planet.VENUS:   20,
    Planet.SUN:     6,
    Planet.MOON:    10,
    Planet.MARS:    7,
    Planet.RAHU:    18,
    Planet.JUPITER: 16,
    Planet.SATURN:  19,
    Planet.MERCURY: 17,
}

# Nakshatra lord for each nakshatra index 0–26 (same repeating sequence as DASHA_ORDER)
NAKSHATRA_LORDS: tuple[Planet, ...] = (
    Planet.KETU,    # 0  Ashwini
    Planet.VENUS,   # 1  Bharani
    Planet.SUN,     # 2  Krittika
    Planet.MOON,    # 3  Rohini
    Planet.MARS,    # 4  Mrigashira
    Planet.RAHU,    # 5  Ardra
    Planet.JUPITER, # 6  Punarvasu
    Planet.SATURN,  # 7  Pushya
    Planet.MERCURY, # 8  Ashlesha
    Planet.KETU,    # 9  Magha
    Planet.VENUS,   # 10 Purva Phalguni
    Planet.SUN,     # 11 Uttara Phalguni
    Planet.MOON,    # 12 Hasta
    Planet.MARS,    # 13 Chitra
    Planet.RAHU,    # 14 Swati
    Planet.JUPITER, # 15 Vishakha
    Planet.SATURN,  # 16 Anuradha
    Planet.MERCURY, # 17 Jyeshtha
    Planet.KETU,    # 18 Mula
    Planet.VENUS,   # 19 Purva Ashadha
    Planet.SUN,     # 20 Uttara Ashadha
    Planet.MOON,    # 21 Shravana
    Planet.MARS,    # 22 Dhanistha
    Planet.RAHU,    # 23 Shatabhisha
    Planet.JUPITER, # 24 Purva Bhadrapada
    Planet.SATURN,  # 25 Uttara Bhadrapada
    Planet.MERCURY, # 26 Revati
)

# JHora uses a tropical year of 365.25 days for dasha duration arithmetic
YEAR_DAYS: float = 365.25

# Span of one nakshatra in degrees
NAKSHATRA_SPAN: float = 360.0 / 27
