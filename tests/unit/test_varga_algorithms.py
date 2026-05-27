"""Unit tests for divisional chart algorithms — pure math, no ephemeris needed."""
from __future__ import annotations

import pytest

from nakshatra.core.charts.algorithms.hora import HoraAlgorithm
from nakshatra.core.charts.algorithms.identity import IdentityAlgorithm
from nakshatra.core.charts.algorithms.trimshamsa import TrimshamsaAlgorithm
from nakshatra.core.charts.algorithms.uniform import UniformSequentialAlgorithm
from nakshatra.core.charts.registry import VargaRegistry
from nakshatra.core.enums.sign import Sign
from nakshatra.core.enums.varga import VargaType

_identity = IdentityAlgorithm()
_uniform = UniformSequentialAlgorithm()
_hora = HoraAlgorithm()
_trimshamsa = TrimshamsaAlgorithm()


# ---------------------------------------------------------------------------
# Identity (D1)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("longitude,expected", [
    (0.0, Sign.ARIES),
    (15.0, Sign.ARIES),
    (29.99, Sign.ARIES),
    (30.0, Sign.TAURUS),
    (90.0, Sign.CANCER),
    (180.0, Sign.LIBRA),
    (270.0, Sign.CAPRICORN),
    (359.99, Sign.PISCES),
])
def test_identity(longitude: float, expected: Sign) -> None:
    rule = VargaRegistry.get(VargaType.D1)
    assert _identity.compute(longitude, rule) == expected


# ---------------------------------------------------------------------------
# Hora (D2)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("longitude,expected", [
    # Aries (odd sign, index 0): 0–15° → Leo, 15–30° → Cancer
    (0.0, Sign.LEO),
    (7.5, Sign.LEO),
    (14.99, Sign.LEO),
    (15.0, Sign.CANCER),
    (22.5, Sign.CANCER),
    (29.99, Sign.CANCER),
    # Taurus (even sign, index 1): 0–15° → Cancer, 15–30° → Leo
    (30.0, Sign.CANCER),
    (44.99, Sign.CANCER),
    (45.0, Sign.LEO),
    (59.99, Sign.LEO),
    # Sagittarius (odd sign, index 8): same as Aries pattern
    (240.0, Sign.LEO),
    (255.0, Sign.CANCER),
])
def test_hora(longitude: float, expected: Sign) -> None:
    rule = VargaRegistry.get(VargaType.D2)
    assert _hora.compute(longitude, rule) == expected


# ---------------------------------------------------------------------------
# Uniform — D3 (Drekkana, step=4)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("longitude,expected", [
    # Aries (base=0, step=4, 3 parts of 10°)
    (0.0, Sign.ARIES),           # part 0: (0+0*4)%12=0
    (5.0, Sign.ARIES),
    (9.99, Sign.ARIES),
    (10.0, Sign.LEO),            # part 1: (0+1*4)%12=4
    (15.0, Sign.LEO),
    (19.99, Sign.LEO),
    (20.0, Sign.SAGITTARIUS),    # part 2: (0+2*4)%12=8
    (25.0, Sign.SAGITTARIUS),
    (29.99, Sign.SAGITTARIUS),
    # Taurus (base=1, step=4)
    (30.0, Sign.TAURUS),         # (1+0*4)%12=1
    (40.0, Sign.VIRGO),          # (1+1*4)%12=5
    (50.0, Sign.CAPRICORN),      # (1+2*4)%12=9
])
def test_uniform_d3(longitude: float, expected: Sign) -> None:
    rule = VargaRegistry.get(VargaType.D3)
    assert _uniform.compute(longitude, rule) == expected


# ---------------------------------------------------------------------------
# Uniform — D9 (Navamsa, most important)
# ---------------------------------------------------------------------------

_D9_SPAN = 30.0 / 9  # ~3.3333°


@pytest.mark.parametrize("longitude,expected", [
    # Aries (base=0, Aries starts from Aries): midpoints of each of 9 parts
    (_D9_SPAN * 0.5,  Sign.ARIES),
    (_D9_SPAN * 1.5,  Sign.TAURUS),
    (_D9_SPAN * 2.5,  Sign.GEMINI),
    (_D9_SPAN * 3.5,  Sign.CANCER),
    (_D9_SPAN * 4.5,  Sign.LEO),
    (_D9_SPAN * 5.5,  Sign.VIRGO),
    (_D9_SPAN * 6.5,  Sign.LIBRA),
    (_D9_SPAN * 7.5,  Sign.SCORPIO),
    (_D9_SPAN * 8.5,  Sign.SAGITTARIUS),
    # Taurus (base=9, Capricorn): 9 parts starting from Capricorn
    (30.0 + _D9_SPAN * 0.5, Sign.CAPRICORN),
    (30.0 + _D9_SPAN * 1.5, Sign.AQUARIUS),
    (30.0 + _D9_SPAN * 2.5, Sign.PISCES),
    (30.0 + _D9_SPAN * 3.5, Sign.ARIES),
    # Cancer (base=3, Cancer): starts from Cancer
    (90.0 + _D9_SPAN * 0.5, Sign.CANCER),
    (90.0 + _D9_SPAN * 1.5, Sign.LEO),
])
def test_uniform_d9(longitude: float, expected: Sign) -> None:
    rule = VargaRegistry.get(VargaType.D9)
    assert _uniform.compute(longitude, rule) == expected


# ---------------------------------------------------------------------------
# Uniform — D4 (Chaturthamsa, step=3: same-quality signs)
# ---------------------------------------------------------------------------

_D4_SPAN = 30.0 / 4  # 7.5°


@pytest.mark.parametrize("longitude,expected", [
    # Aries (base=0): Aries, Cancer, Libra, Capricorn
    (_D4_SPAN * 0.5, Sign.ARIES),
    (_D4_SPAN * 1.5, Sign.CANCER),
    (_D4_SPAN * 2.5, Sign.LIBRA),
    (_D4_SPAN * 3.5, Sign.CAPRICORN),
    # Taurus (base=1): Taurus, Leo, Scorpio, Aquarius
    (30.0 + _D4_SPAN * 0.5, Sign.TAURUS),
    (30.0 + _D4_SPAN * 1.5, Sign.LEO),
    (30.0 + _D4_SPAN * 2.5, Sign.SCORPIO),
    (30.0 + _D4_SPAN * 3.5, Sign.AQUARIUS),
])
def test_uniform_d4(longitude: float, expected: Sign) -> None:
    rule = VargaRegistry.get(VargaType.D4)
    assert _uniform.compute(longitude, rule) == expected


# ---------------------------------------------------------------------------
# Trimshamsa (D30)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("longitude,expected", [
    # Aries (odd sign, index 0): ODD_SEGMENTS
    (1.0, Sign.ARIES),           # < 5°
    (7.0, Sign.AQUARIUS),        # 5–10°
    (14.0, Sign.SAGITTARIUS),    # 10–18°
    (22.0, Sign.GEMINI),         # 18–25°
    (28.0, Sign.LIBRA),          # 25–30°
    # Taurus (even sign, index 1): EVEN_SEGMENTS
    (30.0 + 2.0, Sign.TAURUS),   # < 5°
    (30.0 + 8.0, Sign.VIRGO),    # 5–12°
    (30.0 + 16.0, Sign.PISCES),  # 12–20°
    (30.0 + 22.0, Sign.CAPRICORN),# 20–25°
    (30.0 + 27.0, Sign.SCORPIO), # 25–30°
    # Gemini (odd, index 2): same odd pattern
    (60.0 + 1.0, Sign.ARIES),
    (60.0 + 15.0, Sign.SAGITTARIUS),
])
def test_trimshamsa(longitude: float, expected: Sign) -> None:
    rule = VargaRegistry.get(VargaType.D30)
    assert _trimshamsa.compute(longitude, rule) == expected


# ---------------------------------------------------------------------------
# Boundary — clamping at exactly 30° within sign
# ---------------------------------------------------------------------------

def test_uniform_clamp_at_boundary() -> None:
    """A longitude of exactly N*30 should land in part 0 of the NEXT sign."""
    rule = VargaRegistry.get(VargaType.D9)
    # 30.0 = start of Taurus, degrees_in_sign = 0.0 → part 0 of Taurus
    assert _uniform.compute(30.0, rule) == Sign.CAPRICORN
    # 60.0 = start of Gemini
    assert _uniform.compute(60.0, rule) == Sign.LIBRA
