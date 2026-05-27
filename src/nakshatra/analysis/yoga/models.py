from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class YogaStrength(str, Enum):
    VERY_STRONG = "Very Strong"
    STRONG      = "Strong"
    MODERATE    = "Moderate"
    WEAK        = "Weak"


@dataclass(frozen=True)
class YogaMatch:
    yoga_id:    str
    name:       str
    category:   str
    source:     str
    description: str
    effects:    str
    is_cancelled: bool
    cancellation_reason: str | None
    strength:   YogaStrength
    strength_notes: tuple[str, ...]
    is_auspicious: bool = True

    @property
    def display_strength(self) -> str:
        if self.is_cancelled:
            return "Cancelled"
        return self.strength.value
