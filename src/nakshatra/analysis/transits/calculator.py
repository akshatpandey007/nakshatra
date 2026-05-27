"""Transit calculator — current sky vs natal chart."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from nakshatra.core.enums.planet import Planet
from nakshatra.core.enums.sign import Sign
from nakshatra.core.models.birth_data import BirthData
from nakshatra.core.models.planet_position import PlanetPosition
from nakshatra.core.models.horoscope import Horoscope
from nakshatra.core.calculator import HoroscopeCalculator

_NAVGRAHA = [
    Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
    Planet.JUPITER, Planet.VENUS, Planet.SATURN, Planet.RAHU, Planet.KETU,
]

# Parashari aspect houses per planet
_ASPECT_HOUSES: dict[Planet, frozenset[int]] = {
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


def _house(lagna_sign: int, planet_sign: int) -> int:
    return (planet_sign - lagna_sign) % 12 + 1


def _sign_of(pos: PlanetPosition) -> int:
    return int(pos.longitude / 30) % 12


@dataclass(frozen=True)
class TransitAspect:
    transit_planet: Planet
    natal_planet:   Planet
    house_from_transit: int   # house natal planet is in from transit planet's sign


@dataclass(frozen=True)
class TransitPlanetInfo:
    planet:        Planet
    sign:          Sign
    longitude:     float
    is_retrograde: bool
    natal_house:   int          # which natal house it's transiting
    transit_aspects: tuple[TransitAspect, ...]  # natal planets this transit planet aspects


@dataclass(frozen=True)
class TransitResult:
    as_of:          datetime
    natal_lagna_sign: int
    planets:        tuple[TransitPlanetInfo, ...]

    def get(self, planet: Planet) -> TransitPlanetInfo | None:
        return next((p for p in self.planets if p.planet == planet), None)


def calculate_transits(
    natal: Horoscope,
    ephemeris_path: str | None = None,
    as_of: datetime | None = None,
) -> TransitResult:
    """Compute current transit positions and compare against the natal chart."""
    now = as_of or datetime.now(timezone.utc)

    # Build a transit BirthData using the natal chart's location + ayanamsa
    natal_birth = natal.birth_data
    transit_birth = BirthData(
        datetime_utc=now,
        latitude=natal_birth.latitude,
        longitude=natal_birth.longitude,
        ayanamsa=natal_birth.ayanamsa,
        use_mean_node=natal_birth.use_mean_node,
        ephemeris_path=ephemeris_path or natal_birth.ephemeris_path,
    )

    transit_horoscope = HoroscopeCalculator().calculate(transit_birth)
    natal_lagna_sign  = natal.houses.asc_sign.value

    # Natal planet signs (for aspect targets)
    natal_signs: dict[Planet, int] = {}
    for p in _NAVGRAHA:
        pos = natal.planet(p)
        if pos:
            natal_signs[p] = _sign_of(pos)

    planet_infos: list[TransitPlanetInfo] = []

    for planet in _NAVGRAHA:
        tpos = transit_horoscope.planet(planet)
        if tpos is None:
            continue

        transit_sign = _sign_of(tpos)
        natal_house  = _house(natal_lagna_sign, transit_sign)

        # Which natal planets does this transit planet aspect?
        aspects: list[TransitAspect] = []
        aspect_hs = _ASPECT_HOUSES.get(planet, frozenset())
        for natal_planet, n_sign in natal_signs.items():
            h_from_transit = (n_sign - transit_sign) % 12 + 1
            if h_from_transit in aspect_hs:
                aspects.append(TransitAspect(
                    transit_planet=planet,
                    natal_planet=natal_planet,
                    house_from_transit=h_from_transit,
                ))

        planet_infos.append(TransitPlanetInfo(
            planet=planet,
            sign=tpos.sign,
            longitude=tpos.longitude,
            is_retrograde=tpos.is_retrograde,
            natal_house=natal_house,
            transit_aspects=tuple(aspects),
        ))

    return TransitResult(
        as_of=now,
        natal_lagna_sign=natal_lagna_sign,
        planets=tuple(planet_infos),
    )
