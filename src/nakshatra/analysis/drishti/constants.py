from __future__ import annotations

from nakshatra.core.enums.planet import Planet

# BPHS Parashari aspect fractions by house number (1–12).
# 0 = no aspect. Numerator out of 4 (so 1=1/4, 2=1/2, 3=3/4, 4=4/4).
# Verified against Parashara's Light: 4th/9th = 3/4, 5th/8th = 1/2.
HOUSE_ASPECT_QUARTERS: dict[int, int] = {
    3:  1,   # 1/4
    4:  3,   # 3/4
    5:  2,   # 1/2
    7:  4,   # 4/4  (full — all planets)
    8:  2,   # 1/2
    9:  3,   # 3/4
    10: 1,   # 1/4
}

# Houses where each planet has a SPECIAL full (4/4) aspect
# (overrides the standard fraction above)
SPECIAL_FULL_HOUSES: dict[Planet, frozenset[int]] = {
    Planet.MARS:    frozenset({4, 8}),
    Planet.JUPITER: frozenset({5, 9}),
    Planet.SATURN:  frozenset({3, 10}),
    Planet.RAHU:    frozenset({5, 9}),
    Planet.KETU:    frozenset({5, 9}),
}

# Base virupas (strength units) per fraction quarter
# 4/4 = 60, 3/4 = 45, 1/2 = 30, 1/4 = 15
VIRUPAS: dict[int, int] = {1: 15, 2: 30, 3: 45, 4: 60}
