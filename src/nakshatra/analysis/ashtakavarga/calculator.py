"""Ashtakavarga calculator."""
from __future__ import annotations

from dataclasses import dataclass

from nakshatra.core.enums.planet import Planet
from nakshatra.core.models.planet_position import PlanetPosition

from .constants import BENEFIC_HOUSES, SEVEN_GRAHAS


def _sign(lon: float) -> int:
    return int(lon / 30) % 12


def _house(from_sign: int, to_sign: int) -> int:
    """Whole-sign house of to_sign counted from from_sign (1–12)."""
    return (to_sign - from_sign) % 12 + 1


@dataclass(frozen=True)
class AshtakavargaResult:
    """
    bhinna[planet] = tuple of 12 ints — bindus for signs 0 (Aries) … 11 (Pisces).
    sarva          = tuple of 12 ints — sum across all 7 planets per sign.
    planet_sign    = which sign (0–11) each planet occupies (for display).
    lagna_sign     = Lagna sign index.
    """
    bhinna: dict[Planet, tuple[int, ...]]
    sarva: tuple[int, ...]
    planet_sign: dict[Planet, int]
    lagna_sign: int

    def bindus_for(self, planet: Planet) -> tuple[int, ...]:
        return self.bhinna[planet]

    def bindus_in_own_sign(self, planet: Planet) -> int:
        sign = self.planet_sign.get(planet)
        if sign is None:
            return 0
        return self.bhinna[planet][sign]


def calculate_ashtakavarga(
    positions: dict[Planet, PlanetPosition],
    lagna_longitude: float,
) -> AshtakavargaResult:
    """Compute Bhinnashtakavarga for all 7 planets and Sarvashtakavarga."""
    lagna_sign = _sign(lagna_longitude)

    # Sign index for each contributor
    contributor_signs: dict[Planet | None, int] = {None: lagna_sign}
    for p in SEVEN_GRAHAS:
        pos = positions.get(p)
        if pos is not None:
            contributor_signs[p] = _sign(pos.longitude)

    bhinna: dict[Planet, tuple[int, ...]] = {}

    for planet in SEVEN_GRAHAS:
        bindus = [0] * 12
        table = BENEFIC_HOUSES[planet]

        for contributor, contrib_sign in contributor_signs.items():
            benefic_houses = table.get(contributor, frozenset())
            for sign_idx in range(12):
                h = _house(contrib_sign, sign_idx)
                if h in benefic_houses:
                    bindus[sign_idx] += 1

        bhinna[planet] = tuple(bindus)

    sarva = tuple(sum(bhinna[p][s] for p in SEVEN_GRAHAS) for s in range(12))

    planet_sign = {
        p: _sign(positions[p].longitude)
        for p in SEVEN_GRAHAS
        if p in positions
    }

    return AshtakavargaResult(
        bhinna=bhinna,
        sarva=sarva,
        planet_sign=planet_sign,
        lagna_sign=lagna_sign,
    )
