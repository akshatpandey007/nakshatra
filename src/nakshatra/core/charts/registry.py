from __future__ import annotations

from ..enums.varga import VargaType
from .varga_rule import AlgorithmType, VargaRule

# ---------------------------------------------------------------------------
# base_sign_offsets notation
# ---------------------------------------------------------------------------
# Each tuple has 12 values, one per natal sign (index 0=Aries … 11=Pisces).
# For UNIFORM algorithm: result_sign = (base[rasi] + part_index * step) % 12
#
# Odd Jyotish signs = even Python indices (Aries=0, Gemini=2, Leo=4 …)
# Even Jyotish signs = odd Python indices (Taurus=1, Cancer=3, Virgo=5 …)
# ---------------------------------------------------------------------------

# Sequentially ordered (base[i] = i): used by D3, D4, D12, D60
_SEQUENTIAL: tuple[int, ...] = tuple(range(12))

# D7: odd signs start from themselves; even signs start from the 7th sign (sign+6)
_D7_BASES: tuple[int, ...] = tuple(
    i if i % 2 == 0 else (i + 6) % 12 for i in range(12)
)

# D9 (Navamsa): fire→Aries(0), earth→Capricorn(9), air→Libra(6), water→Cancer(3)
_D9_BASES: tuple[int, ...] = (0, 9, 6, 3, 0, 9, 6, 3, 0, 9, 6, 3)

# D10: odd signs from themselves; even signs from 9th sign (sign+8)
_D10_BASES: tuple[int, ...] = tuple(
    i if i % 2 == 0 else (i + 8) % 12 for i in range(12)
)

# D16/D45: movable(quality=0)→Aries(0), fixed(quality=1)→Leo(4), dual(quality=2)→Sagittarius(8)
_QUALITY_0_4_8: tuple[int, ...] = (0, 4, 8, 0, 4, 8, 0, 4, 8, 0, 4, 8)

# D20: movable→Aries(0), fixed→Sagittarius(8), dual→Leo(4)
_D20_BASES: tuple[int, ...] = (0, 8, 4, 0, 8, 4, 0, 8, 4, 0, 8, 4)

# D24: odd signs start from Leo(4); even signs start from Cancer(3)
_D24_BASES: tuple[int, ...] = (4, 3, 4, 3, 4, 3, 4, 3, 4, 3, 4, 3)

# D27: fire/air (odd Jyotish = even idx) → Aries(0); earth/water (even Jyotish = odd idx) → Cancer(3)
_D27_BASES: tuple[int, ...] = (0, 3, 0, 3, 0, 3, 0, 3, 0, 3, 0, 3)

# D40: odd signs → Aries(0); even signs → Libra(6)
_D40_BASES: tuple[int, ...] = (0, 6, 0, 6, 0, 6, 0, 6, 0, 6, 0, 6)

# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

_REGISTRY: dict[VargaType, VargaRule] = {
    VargaType.D1: VargaRule(
        varga_type=VargaType.D1,
        algorithm_type=AlgorithmType.IDENTITY,
        divisions=1,
    ),
    VargaType.D2: VargaRule(
        varga_type=VargaType.D2,
        algorithm_type=AlgorithmType.HORA,
        divisions=2,
    ),
    VargaType.D3: VargaRule(
        varga_type=VargaType.D3,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=3,
        step=4,                     # Drekkana: triplicities (step=4 = every 4 signs)
        base_sign_offsets=_SEQUENTIAL,
    ),
    VargaType.D4: VargaRule(
        varga_type=VargaType.D4,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=4,
        step=3,                     # Chaturthamsa: same-quality signs (step=3)
        base_sign_offsets=_SEQUENTIAL,
    ),
    VargaType.D7: VargaRule(
        varga_type=VargaType.D7,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=7,
        step=1,
        base_sign_offsets=_D7_BASES,
    ),
    VargaType.D9: VargaRule(
        varga_type=VargaType.D9,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=9,
        step=1,
        base_sign_offsets=_D9_BASES,
    ),
    VargaType.D10: VargaRule(
        varga_type=VargaType.D10,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=10,
        step=1,
        base_sign_offsets=_D10_BASES,
    ),
    VargaType.D12: VargaRule(
        varga_type=VargaType.D12,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=12,
        step=1,
        base_sign_offsets=_SEQUENTIAL,
    ),
    VargaType.D16: VargaRule(
        varga_type=VargaType.D16,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=16,
        step=1,
        base_sign_offsets=_QUALITY_0_4_8,
    ),
    VargaType.D20: VargaRule(
        varga_type=VargaType.D20,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=20,
        step=1,
        base_sign_offsets=_D20_BASES,
    ),
    VargaType.D24: VargaRule(
        varga_type=VargaType.D24,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=24,
        step=1,
        base_sign_offsets=_D24_BASES,
    ),
    VargaType.D27: VargaRule(
        varga_type=VargaType.D27,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=27,
        step=1,
        base_sign_offsets=_D27_BASES,
    ),
    VargaType.D30: VargaRule(
        varga_type=VargaType.D30,
        algorithm_type=AlgorithmType.TRIMSHAMSA,
        divisions=30,
    ),
    VargaType.D40: VargaRule(
        varga_type=VargaType.D40,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=40,
        step=1,
        base_sign_offsets=_D40_BASES,
    ),
    VargaType.D45: VargaRule(
        varga_type=VargaType.D45,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=45,
        step=1,
        base_sign_offsets=_QUALITY_0_4_8,  # same quality-based rule as D16
    ),
    VargaType.D60: VargaRule(
        varga_type=VargaType.D60,
        algorithm_type=AlgorithmType.UNIFORM,
        divisions=60,
        step=1,
        base_sign_offsets=_SEQUENTIAL,
    ),
}


class VargaRegistry:
    @staticmethod
    def get(varga_type: VargaType) -> VargaRule:
        rule = _REGISTRY.get(varga_type)
        if rule is None:
            raise KeyError(f"No VargaRule registered for {varga_type!r}")
        return rule

    @staticmethod
    def all() -> dict[VargaType, VargaRule]:
        return dict(_REGISTRY)
