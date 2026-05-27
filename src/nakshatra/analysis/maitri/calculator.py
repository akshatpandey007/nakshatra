"""Graha Maitri (planetary friendship) calculator."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from nakshatra.core.enums.planet import Planet
from nakshatra.core.models.planet_position import PlanetPosition

from .constants import (
    NATURAL_FRIENDS, NATURAL_ENEMIES, TEMP_FRIEND_HOUSES,
)

_SEVEN_GRAHAS = [
    Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
    Planet.JUPITER, Planet.VENUS, Planet.SATURN,
]


class NaturalRelation(str, Enum):
    FRIEND  = "Friend"
    NEUTRAL = "Neutral"
    ENEMY   = "Enemy"


class TempRelation(str, Enum):
    FRIEND = "Friend"
    ENEMY  = "Enemy"


class CompoundRelation(str, Enum):
    ADHI_MITRA  = "Adhi Mitra"   # Great Friend  (F+F)
    MITRA       = "Mitra"        # Friend        (N+F)
    SAMA        = "Sama"         # Neutral        (F+E or E+F)
    SHATRU      = "Shatru"       # Enemy         (N+E)
    ADHI_SHATRU = "Adhi Shatru"  # Great Enemy   (E+E)


@dataclass(frozen=True)
class MaitriResult:
    """Full friendship analysis for one chart."""
    # [src][tgt] — src's view of tgt
    natural:  dict[tuple[Planet, Planet], NaturalRelation]
    temporal: dict[tuple[Planet, Planet], TempRelation]
    compound: dict[tuple[Planet, Planet], CompoundRelation]


def _natural(src: Planet, tgt: Planet) -> NaturalRelation:
    if tgt in NATURAL_FRIENDS.get(src, frozenset()):
        return NaturalRelation.FRIEND
    if tgt in NATURAL_ENEMIES.get(src, frozenset()):
        return NaturalRelation.ENEMY
    return NaturalRelation.NEUTRAL


def _temp(src_lon: float, tgt_lon: float) -> TempRelation:
    src_sign = int(src_lon / 30) % 12
    tgt_sign = int(tgt_lon / 30) % 12
    house = (tgt_sign - src_sign) % 12 + 1
    return TempRelation.FRIEND if house in TEMP_FRIEND_HOUSES else TempRelation.ENEMY


_COMPOUND_TABLE: dict[tuple[NaturalRelation, TempRelation], CompoundRelation] = {
    (NaturalRelation.FRIEND,  TempRelation.FRIEND): CompoundRelation.ADHI_MITRA,
    (NaturalRelation.FRIEND,  TempRelation.ENEMY):  CompoundRelation.SAMA,
    (NaturalRelation.NEUTRAL, TempRelation.FRIEND): CompoundRelation.MITRA,
    (NaturalRelation.NEUTRAL, TempRelation.ENEMY):  CompoundRelation.SHATRU,
    (NaturalRelation.ENEMY,   TempRelation.FRIEND): CompoundRelation.SAMA,
    (NaturalRelation.ENEMY,   TempRelation.ENEMY):  CompoundRelation.ADHI_SHATRU,
}


def calculate_maitri(
    positions: dict[Planet, PlanetPosition],
) -> MaitriResult:
    """Compute natural, temporary, and compound friendship for all planet pairs."""
    natural:  dict[tuple[Planet, Planet], NaturalRelation]  = {}
    temporal: dict[tuple[Planet, Planet], TempRelation]     = {}
    compound: dict[tuple[Planet, Planet], CompoundRelation] = {}

    planets = [p for p in _SEVEN_GRAHAS if p in positions]

    for src in planets:
        for tgt in planets:
            if src == tgt:
                continue
            key = (src, tgt)
            nat  = _natural(src, tgt)
            tmp  = _temp(positions[src].longitude, positions[tgt].longitude)
            comp = _COMPOUND_TABLE[(nat, tmp)]
            natural[key]  = nat
            temporal[key] = tmp
            compound[key] = comp

    return MaitriResult(natural=natural, temporal=temporal, compound=compound)
