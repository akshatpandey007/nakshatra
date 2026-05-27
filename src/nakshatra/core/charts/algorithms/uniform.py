from __future__ import annotations

from ..varga_rule import VargaRule


class UniformSequentialAlgorithm:
    """Powers 13 of 16 divisional charts.

    Formula:
        part_span   = 30.0 / rule.divisions
        part_index  = min(int(degrees_in_sign / part_span), rule.divisions - 1)
        result_sign = (rule.base_sign_offsets[rasi_index] + part_index * rule.step) % 12

    The min() clamp handles the rare float edge case where degrees_in_sign rounds
    to exactly 30.0, which would otherwise produce part_index == divisions.
    """

    def compute(self, longitude: float, rule: VargaRule) -> int:
        degrees_in_sign = longitude % 30.0
        part_span = 30.0 / rule.divisions
        part_index = min(int(degrees_in_sign / part_span), rule.divisions - 1)
        rasi_index = int(longitude / 30) % 12
        base = rule.base_sign_offsets[rasi_index]
        return (base + part_index * rule.step) % 12
