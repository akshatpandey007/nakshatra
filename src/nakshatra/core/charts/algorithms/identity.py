from __future__ import annotations

from ..varga_rule import VargaRule


class IdentityAlgorithm:
    """D1 (Rasi) — the sidereal sign is the natal sign. No transformation."""

    def compute(self, longitude: float, rule: VargaRule) -> int:
        return int(longitude / 30) % 12
