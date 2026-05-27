from __future__ import annotations

from ..varga_rule import VargaRule

# Unequal segments per Parashari tradition (same used by JHora default).
# Each tuple: (upper_boundary_exclusive, result_sign_index)
_ODD_SEGMENTS: tuple[tuple[float, int], ...] = (
    (5.0, 0),    # 0–5°   → Aries
    (10.0, 10),  # 5–10°  → Aquarius
    (18.0, 8),   # 10–18° → Sagittarius
    (25.0, 2),   # 18–25° → Gemini
    (30.0, 6),   # 25–30° → Libra
)

_EVEN_SEGMENTS: tuple[tuple[float, int], ...] = (
    (5.0, 1),    # 0–5°   → Taurus
    (12.0, 5),   # 5–12°  → Virgo
    (20.0, 11),  # 12–20° → Pisces
    (25.0, 9),   # 20–25° → Capricorn
    (30.0, 7),   # 25–30° → Scorpio
)


class TrimshamsaAlgorithm:
    """D30 (Trimshamsa) — unequal segments for odd and even signs."""

    def compute(self, longitude: float, rule: VargaRule) -> int:
        rasi_index = int(longitude / 30) % 12
        degrees_in_sign = longitude % 30.0
        segments = _ODD_SEGMENTS if rasi_index % 2 == 0 else _EVEN_SEGMENTS
        for upper_boundary, result_sign in segments:
            if degrees_in_sign < upper_boundary:
                return result_sign
        return segments[-1][1]  # fallback for exactly 30.0° (clamped by caller)
