from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from ..enums.varga import VargaType


class AlgorithmType(Enum):
    IDENTITY = "identity"       # D1: sign is derived directly from longitude
    UNIFORM = "uniform"         # 13 charts: (base_sign_offsets[rasi] + part_idx * step) % 12
    HORA = "hora"               # D2: Leo/Cancer based on odd/even sign + first/second half
    TRIMSHAMSA = "trimshamsa"   # D30: unequal segments per Parashari tradition


@dataclass(frozen=True)
class VargaRule:
    """All data needed to compute one divisional chart.

    For UNIFORM algorithm:
      sign_in_varga = (base_sign_offsets[rasi_index] + part_index * step) % 12
      where part_index = min(int(degrees_in_sign / (30 / divisions)), divisions - 1)

    For IDENTITY, HORA, TRIMSHAMSA: base_sign_offsets is unused; the algorithm
    handles the logic internally.
    """

    varga_type: VargaType
    algorithm_type: AlgorithmType
    divisions: int
    step: int = field(default=1)
    base_sign_offsets: tuple[int, ...] = field(default_factory=tuple)
