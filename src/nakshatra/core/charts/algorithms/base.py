from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from ..varga_rule import VargaRule


class VargaAlgorithm(Protocol):
    """Protocol for divisional chart placement algorithms.

    All algorithms receive the full sidereal longitude (0–360°) and the
    VargaRule for the chart being computed. They return a sign index 0–11.
    """

    def compute(self, longitude: float, rule: VargaRule) -> int:
        """Return sign index (0=Aries … 11=Pisces) for this longitude in the varga."""
        ...
