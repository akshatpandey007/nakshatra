from __future__ import annotations

from ..ayanamsa.provider import AyanamsaProvider
from ..ephemeris.backend import EphemerisBackend
from ..models.house_system import HouseSystem

# 'W' = whole-sign house system in Swiss Ephemeris.
# JHora uses whole-sign as the primary Vedic house system.
_WHOLE_SIGN: bytes = b"W"


class HouseCalculator:
    def __init__(
        self,
        backend: EphemerisBackend,
        ayanamsa_provider: AyanamsaProvider,
    ) -> None:
        self._backend = backend
        self._ayanamsa = ayanamsa_provider

    def calculate(
        self, jd_ut: float, latitude: float, longitude: float
    ) -> HouseSystem:
        """Return the sidereal Ascendant (and whole-sign house signs) for a location."""
        ayanamsa = self._ayanamsa.correction(self._backend, jd_ut)
        _cusps, ascmc = self._backend.houses(jd_ut, latitude, longitude, _WHOLE_SIGN)
        # ascmc[0] = tropical Ascendant longitude
        trop_asc = ascmc[0]
        sid_asc = (trop_asc - ayanamsa) % 360.0
        return HouseSystem(asc_longitude=sid_asc)
