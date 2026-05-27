from __future__ import annotations

from dataclasses import dataclass

from nakshatra.core.enums.planet import Planet


@dataclass(frozen=True)
class AspectRelation:
    """One directional aspect from one planet to another."""
    aspecting: Planet
    aspected:  Planet
    house:     int          # house the aspected planet occupies from aspecting
    quarters:  int          # 1=1/4, 2=1/2, 3=3/4, 4=4/4
    strength:  int          # 0–60 virupas (degree-based)

    @property
    def fraction_str(self) -> str:
        return f"{self.quarters}/4"

    @property
    def is_full(self) -> bool:
        return self.quarters == 4


@dataclass(frozen=True)
class AspectMatrix:
    """All pairwise aspects for a chart.

    aspects[(A, B)] = AspectRelation where A aspects B.
    A key is present only if an aspect exists.
    """
    aspects: dict[tuple[Planet, Planet], AspectRelation]

    def from_planet(self, planet: Planet) -> list[AspectRelation]:
        """All aspects cast BY this planet."""
        return [a for (src, _), a in self.aspects.items() if src == planet]

    def on_planet(self, planet: Planet) -> list[AspectRelation]:
        """All aspects falling ON this planet."""
        return [a for (_, tgt), a in self.aspects.items() if tgt == planet]

    def between(
        self, a: Planet, b: Planet
    ) -> tuple[AspectRelation | None, AspectRelation | None]:
        """Return (A→B aspect, B→A aspect), either may be None."""
        return self.aspects.get((a, b)), self.aspects.get((b, a))
