"""Shared fixtures and mock backend for offline unit tests.

MockEphemerisBackend returns deterministic tropical positions so all unit tests
run without Swiss Ephemeris .se1 data files installed.
"""
from __future__ import annotations

from datetime import datetime, timezone

import pytest

from nakshatra.core.enums.ayanamsa import Ayanamsa
from nakshatra.core.models.birth_data import BirthData

# Approximate Lahiri ayanamsa at J2000.0 — used in mock to produce predictable sidereal values
MOCK_AYANAMSA: float = 23.856


class MockEphemerisBackend:
    """Deterministic, offline stand-in for SwissEphemerisBackend."""

    # Tropical positions: {se_planet_id: (longitude, latitude, speed)}
    _POSITIONS: dict[int, tuple[float, float, float]] = {
        0:  (120.0, 0.0,  1.0),    # SUN:  120° tropical → 96.144° sidereal (Cancer)
        1:  (45.0,  0.0, 13.2),    # MOON:  45° tropical → 21.144° sidereal (Aries)
        2:  (135.0, 0.5,  1.5),    # MERCURY: 135° (Leo sidereal)
        3:  (100.0, 1.0,  1.2),    # VENUS: 100° tropical → 76.144° sidereal (Gemini)
        4:  (200.0, 0.0,  0.5),    # MARS: 200° → 176.144° sidereal (Virgo)
        5:  (300.0, 0.5,  0.1),    # JUPITER: 300° → 276.144° sidereal (Capricorn)
        6:  (250.0, 1.0,  0.1),    # SATURN: 250° → 226.144° sidereal (Scorpio)
        11: (60.0,  0.0, -0.05),   # RAHU (TRUE_NODE): 60° → 36.144° sidereal (Taurus)
    }

    # Tropical Ascendant returned by houses()
    _TROPICAL_ASC: float = 54.0  # → 30.144° sidereal = early Taurus

    def set_ephemeris_path(self, path: str) -> None:
        pass

    def julian_day(self, year: int, month: int, day: int, hour_decimal: float) -> float:
        return 2451545.0  # J2000.0

    def planet_position(
        self, planet_se_id: int, jd_ut: float, flags: int
    ) -> tuple[float, float, float]:
        return self._POSITIONS.get(planet_se_id, (0.0, 0.0, 0.0))

    def houses(
        self, jd_ut: float, lat: float, lon: float, hsys: bytes
    ) -> tuple[list[float], list[float]]:
        cusps = [0.0] + [i * 30.0 for i in range(12)]
        ascmc = [self._TROPICAL_ASC] + [0.0] * 9
        return cusps, ascmc

    def ayanamsa_value(self, jd_ut: float, sid_mode: int) -> float:
        return MOCK_AYANAMSA


@pytest.fixture
def mock_backend() -> MockEphemerisBackend:
    return MockEphemerisBackend()


@pytest.fixture
def sample_birth_data() -> BirthData:
    return BirthData(
        datetime_utc=datetime(2000, 1, 1, 12, 0, 0, tzinfo=timezone.utc),
        latitude=28.6139,   # New Delhi
        longitude=77.2090,
        ayanamsa=Ayanamsa.LAHIRI,
    )
