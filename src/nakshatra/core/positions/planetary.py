from __future__ import annotations

from ..ayanamsa.provider import AyanamsaProvider
from ..enums.planet import Planet
from ..ephemeris.backend import EphemerisBackend
from ..models.planet_position import PlanetPosition

# Swiss Ephemeris flags — hardcoded to avoid importing swisseph in this module
_SEFLG_SWIEPH: int = 2    # use Swiss Ephemeris data files
_SEFLG_SPEED: int = 256   # compute speed (for retrograde detection)
_TROPICAL_FLAGS: int = _SEFLG_SWIEPH | _SEFLG_SPEED  # = 258

# Planets that map directly to a Swiss Ephemeris SE_* integer ID.
# KETU and ASCENDANT are derived, not fetched from SE.
_SE_PLANET_IDS_BASE: dict[Planet, int] = {
    Planet.SUN: 0,       # SE_SUN
    Planet.MOON: 1,      # SE_MOON
    Planet.MERCURY: 2,   # SE_MERCURY
    Planet.VENUS: 3,     # SE_VENUS
    Planet.MARS: 4,      # SE_MARS
    Planet.JUPITER: 5,   # SE_JUPITER
    Planet.SATURN: 6,    # SE_SATURN
}
_SE_TRUE_NODE: int  = 11  # SE_TRUE_NODE  (JHora default)
_SE_MEAN_NODE: int  = 10  # SE_MEAN_NODE  (Parashara's Light default)


class PlanetaryPositionCalculator:
    def __init__(
        self,
        backend: EphemerisBackend,
        ayanamsa_provider: AyanamsaProvider,
        use_mean_node: bool = False,
    ) -> None:
        self._backend = backend
        self._ayanamsa = ayanamsa_provider
        self._rahu_se_id = _SE_MEAN_NODE if use_mean_node else _SE_TRUE_NODE

    def calculate(self, jd_ut: float) -> dict[Planet, PlanetPosition]:
        """Return sidereal positions for all 9 grahas (Sun–Saturn + Rahu/Ketu)."""
        ayanamsa = self._ayanamsa.correction(self._backend, jd_ut)
        positions: dict[Planet, PlanetPosition] = {}

        se_ids = {**_SE_PLANET_IDS_BASE, Planet.RAHU: self._rahu_se_id}
        for planet, se_id in se_ids.items():
            trop_lon, lat, speed = self._backend.planet_position(
                se_id, jd_ut, _TROPICAL_FLAGS
            )
            sid_lon = (trop_lon - ayanamsa) % 360.0
            positions[planet] = PlanetPosition(
                planet=planet,
                longitude=sid_lon,
                latitude=lat,
                speed=speed,
            )

        # Ketu is always exactly opposite Rahu
        rahu = positions[Planet.RAHU]
        positions[Planet.KETU] = PlanetPosition(
            planet=Planet.KETU,
            longitude=(rahu.longitude + 180.0) % 360.0,
            latitude=-rahu.latitude,
            speed=rahu.speed,
        )

        return positions
