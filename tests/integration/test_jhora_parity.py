"""JHora parity tests — require Swiss Ephemeris .se1 files on disk.

To run:
    pytest tests/integration/ -v -m accuracy --se-path /path/to/ephe

Reference chart: Jawaharlal Nehru
  Born: Nov 14 1889, 23:36 local time, Allahabad (25.45°N, 81.84°E)
  LMT offset: +05:27:22  →  UTC: 1889-11-14 18:08:38 UTC
  Ayanamsa: Lahiri ≈ 22.38°

Expected positions (from JHora — verify before running):
  Lagna (ASC): Virgo
  Sun:     Libra   (~208.3° sidereal)
  Moon:    Capricorn (~290.x° sidereal)
  Mercury: Scorpio
  Venus:   Scorpio
  Mars:    Scorpio
  Jupiter: Sagittarius
  Saturn:  Libra
  Rahu:    Taurus
  Ketu:    Scorpio
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from nakshatra.core import BirthData, HoroscopeCalculator, Planet, VargaType
from nakshatra.core.enums.ayanamsa import Ayanamsa
from nakshatra.core.enums.sign import Sign

_FIXTURES = Path(__file__).parent / "fixtures"
_TOLERANCE_DEG = 0.0167  # 1 arcminute


def _nehru_birth() -> BirthData:
    return BirthData(
        datetime_utc=datetime(1889, 11, 14, 18, 8, 38, tzinfo=timezone.utc),
        latitude=25.45,
        longitude=81.84,
        ayanamsa=Ayanamsa.LAHIRI,
    )


@pytest.mark.slow
@pytest.mark.accuracy
def test_nehru_lagna() -> None:
    calc = HoroscopeCalculator()
    h = calc.calculate(_nehru_birth())
    assert h.houses.asc_sign == Sign.VIRGO, (
        f"Expected Virgo lagna, got {h.houses.asc_sign.name}"
    )


@pytest.mark.slow
@pytest.mark.accuracy
def test_nehru_sun_sign() -> None:
    calc = HoroscopeCalculator()
    h = calc.calculate(_nehru_birth())
    assert h.planet(Planet.SUN) is not None
    assert h.planet(Planet.SUN).sign == Sign.LIBRA  # type: ignore[union-attr]


@pytest.mark.slow
@pytest.mark.accuracy
def test_nehru_moon_sign() -> None:
    calc = HoroscopeCalculator()
    h = calc.calculate(_nehru_birth())
    assert h.planet(Planet.MOON) is not None
    assert h.planet(Planet.MOON).sign == Sign.CAPRICORN  # type: ignore[union-attr]


@pytest.mark.slow
@pytest.mark.accuracy
def test_nehru_positions_within_one_arcminute() -> None:
    """All planetary longitudes must be within 1 arcminute of JHora reference values."""
    fixture_path = _FIXTURES / "nehru_jhora.json"
    if not fixture_path.exists():
        pytest.skip("JHora fixture not yet populated — run JHora and save output to fixtures/nehru_jhora.json")

    with open(fixture_path) as f:
        reference = json.load(f)

    calc = HoroscopeCalculator()
    h = calc.calculate(_nehru_birth())

    planet_map = {
        "SUN": Planet.SUN, "MOON": Planet.MOON, "MERCURY": Planet.MERCURY,
        "VENUS": Planet.VENUS, "MARS": Planet.MARS, "JUPITER": Planet.JUPITER,
        "SATURN": Planet.SATURN, "RAHU": Planet.RAHU, "KETU": Planet.KETU,
    }

    for planet_name, ref_lon in reference["positions"].items():
        planet = planet_map[planet_name]
        computed = h.planet(planet)
        assert computed is not None
        diff = abs(computed.longitude - ref_lon)
        if diff > 180:
            diff = 360 - diff
        assert diff < _TOLERANCE_DEG, (
            f"{planet_name}: computed {computed.longitude:.4f}°, "
            f"JHora {ref_lon:.4f}°, diff {diff:.4f}° > {_TOLERANCE_DEG}°"
        )


@pytest.mark.slow
@pytest.mark.accuracy
def test_nehru_d9_moon() -> None:
    """D9 Moon sign for Nehru should be Cancer per published references."""
    calc = HoroscopeCalculator()
    h = calc.calculate(_nehru_birth())
    d9 = h.varga(VargaType.D9)
    assert d9 is not None
    assert d9.sign_of(Planet.MOON) == Sign.CANCER
