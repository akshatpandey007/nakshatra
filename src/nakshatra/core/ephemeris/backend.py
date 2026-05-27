from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class EphemerisBackend(Protocol):
    """Protocol for astronomical ephemeris backends.

    Concrete implementation: SwissEphemerisBackend.
    Mock implementation: tests/conftest.py::MockEphemerisBackend.

    All longitude/latitude values are in tropical degrees (0–360).
    Callers are responsible for subtracting ayanamsa to get sidereal positions.
    """

    def set_ephemeris_path(self, path: str) -> None:
        """Point the backend at the directory containing .se1 ephemeris files."""
        ...

    def julian_day(
        self, year: int, month: int, day: int, hour_decimal: float
    ) -> float:
        """Convert a UTC calendar date to Julian Day (UT)."""
        ...

    def planet_position(
        self, planet_se_id: int, jd_ut: float, flags: int
    ) -> tuple[float, float, float]:
        """Return (tropical_longitude, latitude, speed_deg_per_day) for a planet.

        planet_se_id: Swiss Ephemeris planet constant (e.g. SE_SUN=0, SE_TRUE_NODE=11).
        flags: bitfield combining SEFLG_SWIEPH | SEFLG_SPEED etc.
        """
        ...

    def houses(
        self, jd_ut: float, lat: float, lon: float, hsys: bytes
    ) -> tuple[list[float], list[float]]:
        """Return (cusps, ascmc) for the given location.

        cusps: list[13] where cusps[1]–cusps[12] are the 12 house cusp longitudes.
        ascmc: list[10] where ascmc[0] is the tropical Ascendant longitude.
        """
        ...

    def ayanamsa_value(self, jd_ut: float, sid_mode: int) -> float:
        """Return the ayanamsa correction in degrees for the given Julian Day.

        Internally calls swe.set_sid_mode(sid_mode) then swe.get_ayanamsa_ut(jd_ut).
        sid_mode corresponds to SE_SIDM_* constants (e.g. SE_SIDM_LAHIRI=1).
        """
        ...
