from __future__ import annotations

from nakshatra.core.enums.planet import Planet
from nakshatra.core.models.planet_position import PlanetPosition

from .constants import HOUSE_ASPECT_QUARTERS, SPECIAL_FULL_HOUSES, VIRUPAS
from .models import AspectMatrix, AspectRelation

_NAVGRAHA = [
    Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
    Planet.JUPITER, Planet.VENUS, Planet.SATURN, Planet.RAHU, Planet.KETU,
]


def _house(src_lon: float, tgt_lon: float) -> int:
    """Whole-sign house the target occupies from the source (1–12)."""
    src_sign = int(src_lon / 30) % 12
    tgt_sign = int(tgt_lon / 30) % 12
    return (tgt_sign - src_sign) % 12 + 1


def _strength(src_lon: float, tgt_lon: float, house: int, base_virupas: int) -> int:
    """Degree-based aspect strength 0–base_virupas.

    Peaks when the target is at the ideal aspect degree (center of the
    aspect sign), decays linearly to 0 at the sign boundary (±15°).
    """
    ideal = (src_lon + (house - 1) * 30 + 15.0) % 360.0
    diff = abs((tgt_lon - ideal + 180.0) % 360.0 - 180.0)
    return max(0, round(base_virupas * (15.0 - min(diff, 15.0)) / 15.0))


class DrishtiCalculator:
    """Compute Graha Drishti (planetary aspects) for a set of positions."""

    def calculate(
        self, positions: dict[Planet, PlanetPosition]
    ) -> AspectMatrix:
        aspects: dict[tuple[Planet, Planet], AspectRelation] = {}

        for src in _NAVGRAHA:
            src_pos = positions.get(src)
            if src_pos is None:
                continue

            for tgt in _NAVGRAHA:
                if src == tgt:
                    continue
                tgt_pos = positions.get(tgt)
                if tgt_pos is None:
                    continue

                house = _house(src_pos.longitude, tgt_pos.longitude)
                base_q = HOUSE_ASPECT_QUARTERS.get(house)
                if base_q is None:
                    continue  # no aspect for this house

                # Special planets upgrade certain houses to full (4/4)
                quarters = (
                    4
                    if house in SPECIAL_FULL_HOUSES.get(src, frozenset())
                    else base_q
                )
                base_v = VIRUPAS[quarters]
                strength = _strength(src_pos.longitude, tgt_pos.longitude, house, base_v)

                aspects[(src, tgt)] = AspectRelation(
                    aspecting=src,
                    aspected=tgt,
                    house=house,
                    quarters=quarters,
                    strength=strength,
                )

        return AspectMatrix(aspects=aspects)
