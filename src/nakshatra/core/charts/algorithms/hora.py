from __future__ import annotations

from ..varga_rule import VargaRule

_LEO: int = 4     # Sun hora
_CANCER: int = 3  # Moon hora


class HoraAlgorithm:
    """D2 (Hora) — Sun hora (Leo) or Moon hora (Cancer).

    Rule (Parashara):
      - Odd signs (Aries=0, Gemini=2, Leo=4 …): 1st half → Leo, 2nd half → Cancer
      - Even signs (Taurus=1, Cancer=3, Virgo=5 …): 1st half → Cancer, 2nd half → Leo
    """

    def compute(self, longitude: float, rule: VargaRule) -> int:
        rasi_index = int(longitude / 30) % 12
        degrees_in_sign = longitude % 30.0
        is_odd_sign = rasi_index % 2 == 0  # even index = odd Jyotish sign
        first_half = degrees_in_sign < 15.0
        if is_odd_sign:
            return _LEO if first_half else _CANCER
        else:
            return _CANCER if first_half else _LEO
