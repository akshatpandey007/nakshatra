"""Display helper for Graha Maitri (planetary friendship)."""
from __future__ import annotations

from nakshatra.core.enums.planet import Planet
from nakshatra.analysis.maitri.calculator import MaitriResult, CompoundRelation

_SEP  = "─" * 80
_SEP2 = "─" * 78

_SEVEN = [
    Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
    Planet.JUPITER, Planet.VENUS, Planet.SATURN,
]

_SHORT = {
    Planet.SUN: "Su", Planet.MOON: "Mo", Planet.MARS: "Ma",
    Planet.MERCURY: "Me", Planet.JUPITER: "Ju",
    Planet.VENUS: "Ve", Planet.SATURN: "Sa",
}

_LONG = {
    Planet.SUN: "Sun", Planet.MOON: "Moon", Planet.MARS: "Mars",
    Planet.MERCURY: "Mercury", Planet.JUPITER: "Jupiter",
    Planet.VENUS: "Venus", Planet.SATURN: "Saturn",
}

# Abbreviations for table cells
_NAT_ABBR  = {"Friend": "F", "Neutral": "N", "Enemy": "E"}
_TEMP_ABBR = {"Friend": "F", "Enemy": "E"}
_COMP_ABBR = {
    "Adhi Mitra":  "A.Mitra",
    "Mitra":       "Mitra",
    "Sama":        "Sama",
    "Shatru":      "Shatru",
    "Adhi Shatru": "A.Shatru",
}

_COL_W = 9


def _header_row() -> str:
    row = f"  {'':12}"
    for p in _SEVEN:
        row += f"{_SHORT[p]:^{_COL_W}}"
    return row


def print_maitri(result: MaitriResult) -> None:
    print()
    print(_SEP)
    print(f"  {'GRAHA MAITRI — PLANETARY FRIENDSHIP':^76}")
    print(_SEP)

    # ── Natural (Naisargika) ──────────────────────────────────────────────────
    print()
    print("  NAISARGIKA MAITRI (Natural — same for all charts)")
    print("  F = Friend   N = Neutral   E = Enemy")
    print()
    print(_header_row())
    print("  " + "─" * (12 + _COL_W * 7))
    for src in _SEVEN:
        row = f"  {_LONG[src]:<12}"
        for tgt in _SEVEN:
            if src == tgt:
                cell = "—"
            else:
                val = result.natural.get((src, tgt))
                cell = _NAT_ABBR[val.value] if val else "?"
            row += f"{cell:^{_COL_W}}"
        print(row)

    # ── Temporary (Tatkalika) ─────────────────────────────────────────────────
    print()
    print("  TATKALIKA MAITRI (Temporary — chart-specific)")
    print("  F = Friend (houses 2,3,4,10,11,12)   E = Enemy (houses 1,5,6,7,8,9)")
    print()
    print(_header_row())
    print("  " + "─" * (12 + _COL_W * 7))
    for src in _SEVEN:
        row = f"  {_LONG[src]:<12}"
        for tgt in _SEVEN:
            if src == tgt:
                cell = "—"
            else:
                val = result.temporal.get((src, tgt))
                cell = _TEMP_ABBR[val.value] if val else "?"
            row += f"{cell:^{_COL_W}}"
        print(row)

    # ── Compound (Panchadha) ──────────────────────────────────────────────────
    print()
    print("  PANCHADHA MAITRI (Compound = Natural + Temporary)")
    print("  Adhi Mitra (F+F) > Mitra (N+F) > Sama (F+E or E+F) > Shatru (N+E) > Adhi Shatru (E+E)")
    print()
    print(_header_row())
    print("  " + "─" * (12 + _COL_W * 7))
    for src in _SEVEN:
        row = f"  {_LONG[src]:<12}"
        for tgt in _SEVEN:
            if src == tgt:
                cell = "—"
            else:
                val = result.compound.get((src, tgt))
                cell = _COMP_ABBR[val.value] if val else "?"
            row += f"{cell:^{_COL_W}}"
        print(row)

    # ── Detail list ───────────────────────────────────────────────────────────
    print()
    print("  " + "─" * 78)
    print("  COMPOUND FRIENDSHIP DETAIL")
    print("  " + "─" * 78)
    for src in _SEVEN:
        for tgt in _SEVEN:
            if src == tgt:
                continue
            comp = result.compound.get((src, tgt))
            nat  = result.natural.get((src, tgt))
            tmp  = result.temporal.get((src, tgt))
            if comp is None:
                continue
            print(
                f"  {_LONG[src]:<10} → {_LONG[tgt]:<10}"
                f"  Natural: {nat.value:<8}"
                f"  Temp: {tmp.value:<8}"
                f"  Compound: {comp.value}"
            )
