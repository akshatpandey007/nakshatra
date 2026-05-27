"""Unit tests for the varga registry — completeness and structural invariants."""
from __future__ import annotations

import pytest

from nakshatra.core.charts.registry import VargaRegistry
from nakshatra.core.charts.varga_rule import AlgorithmType
from nakshatra.core.enums.varga import VargaType


def test_all_vargas_registered() -> None:
    for varga_type in VargaType:
        rule = VargaRegistry.get(varga_type)
        assert rule is not None, f"{varga_type} not registered"
        assert rule.varga_type == varga_type


def test_uniform_rules_have_12_offsets() -> None:
    for varga_type in VargaType:
        rule = VargaRegistry.get(varga_type)
        if rule.algorithm_type == AlgorithmType.UNIFORM:
            assert len(rule.base_sign_offsets) == 12, (
                f"{varga_type}: base_sign_offsets has {len(rule.base_sign_offsets)} elements, expected 12"
            )
            for offset in rule.base_sign_offsets:
                assert 0 <= offset <= 11, f"{varga_type}: offset {offset} out of range"


def test_uniform_rules_have_correct_divisions() -> None:
    for varga_type in VargaType:
        rule = VargaRegistry.get(varga_type)
        if rule.algorithm_type == AlgorithmType.UNIFORM:
            assert rule.divisions == int(varga_type), (
                f"{varga_type}: divisions={rule.divisions}, expected {int(varga_type)}"
            )


def test_d9_bases() -> None:
    rule = VargaRegistry.get(VargaType.D9)
    # Fire signs (0,4,8) start from Aries (0)
    assert rule.base_sign_offsets[0] == 0   # Aries → Aries
    assert rule.base_sign_offsets[4] == 0   # Leo → Aries
    assert rule.base_sign_offsets[8] == 0   # Sagittarius → Aries
    # Earth signs (1,5,9) start from Capricorn (9)
    assert rule.base_sign_offsets[1] == 9   # Taurus → Capricorn
    assert rule.base_sign_offsets[5] == 9   # Virgo → Capricorn
    assert rule.base_sign_offsets[9] == 9   # Capricorn → Capricorn
    # Air signs (2,6,10) start from Libra (6)
    assert rule.base_sign_offsets[2] == 6   # Gemini → Libra
    assert rule.base_sign_offsets[6] == 6   # Libra → Libra
    assert rule.base_sign_offsets[10] == 6  # Aquarius → Libra
    # Water signs (3,7,11) start from Cancer (3)
    assert rule.base_sign_offsets[3] == 3   # Cancer → Cancer
    assert rule.base_sign_offsets[7] == 3   # Scorpio → Cancer
    assert rule.base_sign_offsets[11] == 3  # Pisces → Cancer


def test_d3_step_is_4() -> None:
    rule = VargaRegistry.get(VargaType.D3)
    assert rule.step == 4  # triplicities: Aries→Aries, Leo, Sagittarius


def test_d4_step_is_3() -> None:
    rule = VargaRegistry.get(VargaType.D4)
    assert rule.step == 3  # same-quality signs: Aries→Aries, Cancer, Libra, Capricorn


def test_unknown_varga_raises() -> None:
    # Invalid VargaType values raise ValueError from the enum before reaching registry
    with pytest.raises((KeyError, ValueError)):
        VargaRegistry.get(VargaType(999))  # type: ignore[call-arg]
