"""Lookup tables for the yoga engine."""
from __future__ import annotations

from nakshatra.core.enums.planet import Planet

# Sign → ruling planet (0=Aries … 11=Pisces)
SIGN_LORDS: list[Planet] = [
    Planet.MARS,    Planet.VENUS,   Planet.MERCURY, Planet.MOON,
    Planet.SUN,     Planet.MERCURY, Planet.VENUS,   Planet.MARS,
    Planet.JUPITER, Planet.SATURN,  Planet.SATURN,  Planet.JUPITER,
]

# planet → exaltation sign index
EXALTATION: dict[Planet, int] = {
    Planet.SUN:     0,   # Aries
    Planet.MOON:    1,   # Taurus
    Planet.MARS:    9,   # Capricorn
    Planet.MERCURY: 5,   # Virgo
    Planet.JUPITER: 3,   # Cancer
    Planet.VENUS:   11,  # Pisces
    Planet.SATURN:  6,   # Libra
}

# planet → debilitation sign index (opposite of exaltation)
DEBILITATION: dict[Planet, int] = {p: (s + 6) % 12 for p, s in EXALTATION.items()}

# planet → own sign indices
OWN_SIGNS: dict[Planet, frozenset[int]] = {
    Planet.SUN:     frozenset({4}),
    Planet.MOON:    frozenset({3}),
    Planet.MARS:    frozenset({0, 7}),
    Planet.MERCURY: frozenset({2, 5}),
    Planet.JUPITER: frozenset({8, 11}),
    Planet.VENUS:   frozenset({1, 6}),
    Planet.SATURN:  frozenset({9, 10}),
}

# planet → moolatrikona sign index
MOOLATRIKONA: dict[Planet, int] = {
    Planet.SUN:     4,   # Leo
    Planet.MOON:    1,   # Taurus
    Planet.MARS:    0,   # Aries
    Planet.MERCURY: 5,   # Virgo
    Planet.JUPITER: 8,   # Sagittarius
    Planet.VENUS:   6,   # Libra
    Planet.SATURN:  10,  # Aquarius
}

# Natural benefics and malefics
NATURAL_BENEFICS: frozenset[Planet] = frozenset({
    Planet.JUPITER, Planet.VENUS, Planet.MERCURY, Planet.MOON,
})
NATURAL_MALEFICS: frozenset[Planet] = frozenset({
    Planet.SUN, Planet.MARS, Planet.SATURN, Planet.RAHU, Planet.KETU,
})

# Natural friendship (for friendly/enemy dignity)
# Imported lazily to avoid circular; duplicated here for independence
NATURAL_FRIENDS: dict[Planet, frozenset[Planet]] = {
    Planet.SUN:     frozenset({Planet.MOON, Planet.MARS, Planet.JUPITER}),
    Planet.MOON:    frozenset({Planet.SUN, Planet.MERCURY}),
    Planet.MARS:    frozenset({Planet.SUN, Planet.MOON, Planet.JUPITER}),
    Planet.MERCURY: frozenset({Planet.SUN, Planet.VENUS}),
    Planet.JUPITER: frozenset({Planet.SUN, Planet.MOON, Planet.MARS}),
    Planet.VENUS:   frozenset({Planet.MERCURY, Planet.SATURN}),
    Planet.SATURN:  frozenset({Planet.MERCURY, Planet.VENUS}),
}
NATURAL_ENEMIES: dict[Planet, frozenset[Planet]] = {
    Planet.SUN:     frozenset({Planet.VENUS, Planet.SATURN}),
    Planet.MOON:    frozenset(),
    Planet.MARS:    frozenset({Planet.MERCURY}),
    Planet.MERCURY: frozenset({Planet.MOON}),
    Planet.JUPITER: frozenset({Planet.MERCURY, Planet.VENUS}),
    Planet.VENUS:   frozenset({Planet.SUN, Planet.MOON}),
    Planet.SATURN:  frozenset({Planet.SUN, Planet.MOON, Planet.MARS}),
}

# Parashari aspect houses (1-based, from planet's own sign)
ASPECT_HOUSES: dict[Planet, frozenset[int]] = {
    Planet.SUN:     frozenset({7}),
    Planet.MOON:    frozenset({7}),
    Planet.MARS:    frozenset({4, 7, 8}),
    Planet.MERCURY: frozenset({7}),
    Planet.JUPITER: frozenset({5, 7, 9}),
    Planet.VENUS:   frozenset({7}),
    Planet.SATURN:  frozenset({3, 7, 10}),
    Planet.RAHU:    frozenset({5, 7, 9}),
    Planet.KETU:    frozenset({5, 7, 9}),
}

# Combust orbs in degrees
COMBUST_ORBS: dict[Planet, float] = {
    Planet.MOON:    12.0,
    Planet.MARS:    17.0,
    Planet.MERCURY: 14.0,
    Planet.JUPITER: 11.0,
    Planet.VENUS:   10.0,
    Planet.SATURN:  15.0,
}

# House type membership
KENDRA_HOUSES:   frozenset[int] = frozenset({1, 4, 7, 10})
TRIKONA_HOUSES:  frozenset[int] = frozenset({1, 5, 9})
DUSTHANA_HOUSES: frozenset[int] = frozenset({6, 8, 12})
UPACHAYA_HOUSES: frozenset[int] = frozenset({3, 6, 10, 11})
MARAKA_HOUSES:   frozenset[int] = frozenset({2, 7})

HOUSE_TYPES: dict[str, frozenset[int]] = {
    "kendra":   KENDRA_HOUSES,
    "trikona":  TRIKONA_HOUSES,
    "dusthana": DUSTHANA_HOUSES,
    "upachaya": UPACHAYA_HOUSES,
    "maraka":   MARAKA_HOUSES,
}

# Movable / fixed / dual sign indices
MOVABLE_SIGNS: frozenset[int] = frozenset({0, 3, 6, 9})   # Ar Ca Li Cp
FIXED_SIGNS:   frozenset[int] = frozenset({1, 4, 7, 10})  # Ta Le Sc Aq
DUAL_SIGNS:    frozenset[int] = frozenset({2, 5, 8, 11})   # Ge Vi Sg Pi

SIGN_TYPES: dict[str, frozenset[int]] = {
    "movable": MOVABLE_SIGNS,
    "fixed":   FIXED_SIGNS,
    "dual":    DUAL_SIGNS,
}

# SE id → Planet (for existing dignity helpers)
SE_ID_TO_PLANET: dict[int, Planet] = {
    0: Planet.SUN, 1: Planet.MOON, 4: Planet.MARS,
    2: Planet.MERCURY, 5: Planet.JUPITER, 3: Planet.VENUS, 6: Planet.SATURN,
}
PLANET_TO_SE_ID: dict[Planet, int] = {v: k for k, v in SE_ID_TO_PLANET.items()}

SEVEN_GRAHAS: list[Planet] = [
    Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
    Planet.JUPITER, Planet.VENUS, Planet.SATURN,
]
