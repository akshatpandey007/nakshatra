"""Chara Karaka calculator (Jaimini system, 7-planet scheme)."""
from __future__ import annotations

from enum import Enum

from nakshatra.core.enums.planet import Planet
from nakshatra.core.models.planet_position import PlanetPosition

# 7 planets used for Chara Karaka (Rahu/Ketu and Lagna excluded)
_KARAKA_PLANETS = [
    Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
    Planet.JUPITER, Planet.VENUS, Planet.SATURN,
]


class CharaKaraka(str, Enum):
    ATMAKARAKA      = "Atmakaraka"    # Soul — highest degree
    AMATYAKARAKA    = "Amatyakaraka"  # Career/Minister
    BHRATRIKARAKA   = "Bhratrikaraka" # Siblings
    MATRIKARAKA     = "Matrikaraka"   # Mother
    PUTRAKARAKA     = "Putrakaraka"   # Children
    GNATIKARAKA     = "Gnatikaraka"   # Relatives
    DARAKARAKA      = "Darakaraka"    # Spouse — lowest degree


_KARAKA_SEQUENCE = [
    CharaKaraka.ATMAKARAKA,
    CharaKaraka.AMATYAKARAKA,
    CharaKaraka.BHRATRIKARAKA,
    CharaKaraka.MATRIKARAKA,
    CharaKaraka.PUTRAKARAKA,
    CharaKaraka.GNATIKARAKA,
    CharaKaraka.DARAKARAKA,
]


def calculate_chara_karakas(
    positions: dict[Planet, PlanetPosition],
) -> dict[Planet, CharaKaraka]:
    """Assign Chara Karakas to the 7 planets by degree within sign.

    The planet with the highest degree in its sign is the Atmakaraka;
    the lowest is the Darakaraka. Ties broken by planet order in
    _KARAKA_PLANETS (arbitrary but deterministic).
    """
    ranked = sorted(
        [p for p in _KARAKA_PLANETS if p in positions],
        key=lambda p: positions[p].longitude % 30.0,
        reverse=True,
    )
    return {planet: _KARAKA_SEQUENCE[i] for i, planet in enumerate(ranked)}
