"""Display helper for Ashtakavarga."""
from __future__ import annotations

from nakshatra.core.enums.planet import Planet
from nakshatra.analysis.ashtakavarga.calculator import AshtakavargaResult
from nakshatra.analysis.ashtakavarga.constants import SEVEN_GRAHAS

_SEP  = "─" * 80
_SEP2 = "─" * 78

_SIGN_SHORT = ["Ar", "Ta", "Ge", "Ca", "Le", "Vi",
               "Li", "Sc", "Sg", "Cp", "Aq", "Pi"]

_SIGN_FULL = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

_PLANET_LABEL = {
    Planet.SUN:     "Sun",
    Planet.MOON:    "Moon",
    Planet.MARS:    "Mars",
    Planet.MERCURY: "Mercury",
    Planet.JUPITER: "Jupiter",
    Planet.VENUS:   "Venus",
    Planet.SATURN:  "Saturn",
}

_COL_W = 4  # width per sign column


def _sign_header() -> str:
    row = f"  {'':10}"
    for s in _SIGN_SHORT:
        row += f"{s:^{_COL_W}}"
    row += f"  {'Own':>4}  {'Avg':>5}"
    return row


def _bindu_row(label: str, bindus: tuple[int, ...], own_sign: int | None = None) -> str:
    row = f"  {label:<10}"
    for i, b in enumerate(bindus):
        marker = f"[{b}]" if i == own_sign else f" {b} "
        row += f"{marker:^{_COL_W}}"
    own_val = bindus[own_sign] if own_sign is not None else "—"
    avg = round(sum(bindus) / 12, 1)
    row += f"  {own_val:>4}  {avg:>5}"
    return row


def print_ashtakavarga(result: AshtakavargaResult) -> None:
    # ── Bhinnashtakavarga ─────────────────────────────────────────────────────
    print()
    print(_SEP)
    print(f"  {'ASHTAKAVARGA':^76}")
    print(_SEP)
    print()
    print("  BHINNASHTAKAVARGA  (bindus per sign per planet, max 8)")
    print("  [N] = planet's own sign   Own = bindus there   Avg = mean across 12 signs")
    print()
    print(_sign_header())
    print("  " + "─" * (10 + _COL_W * 12 + 14))

    for planet in SEVEN_GRAHAS:
        bindus   = result.bhinna[planet]
        own_sign = result.planet_sign.get(planet)
        print(_bindu_row(_PLANET_LABEL[planet], bindus, own_sign))

    # ── Sarvashtakavarga ──────────────────────────────────────────────────────
    print()
    print("  " + "─" * (10 + _COL_W * 12 + 14))
    sarva_avg = round(sum(result.sarva) / 12, 1)
    sarva_row = f"  {'SARVA':<10}"
    for b in result.sarva:
        sarva_row += f"{b:^{_COL_W}}"
    sarva_row += f"  {'—':>4}  {sarva_avg:>5}"
    print(sarva_row)
    print(f"  (max 56 per sign;  total = {sum(result.sarva)})")

    # ── Sign-wise summary ─────────────────────────────────────────────────────
    print()
    print("  " + "─" * 78)
    print("  SARVA BINDUS BY SIGN  (≥30 = strong, ≤25 = weak)")
    print("  " + "─" * 78)
    sorted_signs = sorted(range(12), key=lambda i: result.sarva[i], reverse=True)
    for i in sorted_signs:
        bar_len = result.sarva[i] // 2
        bar = "█" * bar_len
        strength = "strong" if result.sarva[i] >= 30 else ("weak" if result.sarva[i] <= 25 else "")
        print(f"  {_SIGN_FULL[i]:<13} {result.sarva[i]:>3}  {bar:<28}  {strength}")

    # ── Planet bindu summary ──────────────────────────────────────────────────
    print()
    print("  " + "─" * 78)
    print("  PLANET IN OWN SIGN BINDUS  (≥4 = adequate, <4 = weak placement)")
    print("  " + "─" * 78)
    for planet in SEVEN_GRAHAS:
        sign = result.planet_sign.get(planet)
        if sign is None:
            continue
        b = result.bhinna[planet][sign]
        strength = "adequate" if b >= 4 else "weak"
        print(
            f"  {_PLANET_LABEL[planet]:<10}  in {_SIGN_FULL[sign]:<13}"
            f"  {b} bindus  ({strength})"
        )
