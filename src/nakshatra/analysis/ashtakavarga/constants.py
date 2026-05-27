"""BPHS Ashtakavarga contribution tables.

For each planet P, BENEFIC_HOUSES[P][contributor] is the frozenset of
house numbers (1–12, relative to contributor's sign) that receive a bindu
when computing P's Bhinnashtakavarga.

Contributors: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Lagna (ASC).
Source: Brihat Parashara Hora Shastra, Ashtakavarga adhyaya.
"""
from __future__ import annotations

from nakshatra.core.enums.planet import Planet

_S = frozenset  # shorthand

BENEFIC_HOUSES: dict[Planet, dict[Planet | None, frozenset[int]]] = {
    # None key = Lagna (Ascendant) contributor
    Planet.SUN: {
        Planet.SUN:     _S({1, 2, 4, 7, 8, 9, 10, 11}),
        Planet.MOON:    _S({3, 6, 10, 11}),
        Planet.MARS:    _S({1, 2, 4, 7, 8, 9, 10, 11}),
        Planet.MERCURY: _S({3, 5, 6, 9, 10, 11, 12}),
        Planet.JUPITER: _S({5, 6, 9, 11}),
        Planet.VENUS:   _S({6, 7, 12}),
        Planet.SATURN:  _S({1, 2, 4, 7, 8, 9, 10, 11}),
        None:           _S({3, 4, 6, 10, 11, 12}),   # Lagna
    },
    Planet.MOON: {
        Planet.SUN:     _S({3, 6, 7, 8, 10, 11}),
        Planet.MOON:    _S({1, 3, 6, 7, 10, 11}),
        Planet.MARS:    _S({2, 3, 5, 6, 9, 10, 11}),
        Planet.MERCURY: _S({1, 3, 4, 5, 7, 8, 10, 11}),
        Planet.JUPITER: _S({1, 4, 7, 8, 10, 11}),
        Planet.VENUS:   _S({3, 4, 5, 7, 9, 10, 11}),
        Planet.SATURN:  _S({3, 5, 6, 11}),
        None:           _S({3, 6, 10, 11}),
    },
    Planet.MARS: {
        Planet.SUN:     _S({3, 5, 6, 10, 11}),
        Planet.MOON:    _S({3, 6, 11}),
        Planet.MARS:    _S({1, 2, 4, 7, 8, 10, 11}),
        Planet.MERCURY: _S({3, 5, 6, 11}),
        Planet.JUPITER: _S({6, 10, 11, 12}),
        Planet.VENUS:   _S({6, 8, 11, 12}),
        Planet.SATURN:  _S({1, 4, 7, 8, 9, 10, 11}),
        None:           _S({1, 2, 4, 7, 8, 9, 10, 11}),
    },
    Planet.MERCURY: {
        Planet.SUN:     _S({5, 6, 9, 11, 12}),
        Planet.MOON:    _S({2, 4, 6, 8, 10, 11}),
        Planet.MARS:    _S({1, 2, 4, 7, 8, 9, 10, 11}),
        Planet.MERCURY: _S({1, 3, 5, 6, 9, 10, 11, 12}),
        Planet.JUPITER: _S({6, 8, 11, 12}),
        Planet.VENUS:   _S({1, 2, 3, 4, 5, 8, 9, 11}),
        Planet.SATURN:  _S({1, 2, 4, 7, 8, 9, 10, 11}),
        None:           _S({1, 2, 4, 6, 8, 10, 11}),
    },
    Planet.JUPITER: {
        Planet.SUN:     _S({1, 2, 3, 4, 7, 8, 9, 10, 11}),
        Planet.MOON:    _S({2, 5, 7, 9, 11}),
        Planet.MARS:    _S({1, 2, 4, 7, 8, 10, 11}),
        Planet.MERCURY: _S({1, 2, 4, 5, 6, 9, 10, 11}),
        Planet.JUPITER: _S({1, 2, 3, 4, 7, 8, 10, 11}),
        Planet.VENUS:   _S({2, 5, 6, 9, 10, 11}),
        Planet.SATURN:  _S({3, 5, 6, 12}),
        None:           _S({1, 2, 4, 5, 6, 7, 9, 10, 11}),
    },
    Planet.VENUS: {
        Planet.SUN:     _S({8, 11, 12}),
        Planet.MOON:    _S({1, 2, 3, 4, 5, 8, 9, 11, 12}),
        Planet.MARS:    _S({3, 4, 6, 9, 11, 12}),
        Planet.MERCURY: _S({3, 5, 6, 9, 11}),
        Planet.JUPITER: _S({5, 8, 9, 10, 11}),
        Planet.VENUS:   _S({1, 2, 3, 4, 5, 8, 9, 10, 11, 12}),
        Planet.SATURN:  _S({3, 4, 5, 8, 9, 10, 11}),
        None:           _S({1, 2, 3, 4, 5, 8, 9, 11}),
    },
    Planet.SATURN: {
        Planet.SUN:     _S({1, 2, 4, 7, 8, 10, 11}),
        Planet.MOON:    _S({3, 6, 11}),
        Planet.MARS:    _S({3, 5, 6, 10, 11, 12}),
        Planet.MERCURY: _S({6, 8, 9, 10, 11, 12}),
        Planet.JUPITER: _S({5, 6, 9, 11}),
        Planet.VENUS:   _S({6, 11, 12}),
        Planet.SATURN:  _S({3, 5, 6, 11}),
        None:           _S({1, 2, 4, 7, 8, 10, 11}),
    },
}

# The 7 planets whose Bhinnashtakavarga we compute
SEVEN_GRAHAS = [
    Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
    Planet.JUPITER, Planet.VENUS, Planet.SATURN,
]
