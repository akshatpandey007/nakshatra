"""Display helpers for Graha Drishti (planetary aspects)."""
from __future__ import annotations

from nakshatra.core.enums.planet import Planet
from nakshatra.analysis.drishti.models import AspectMatrix

_SEP  = "─" * 80
_SEP2 = "─" * 78

_NAVGRAHA = [
    Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
    Planet.JUPITER, Planet.VENUS, Planet.SATURN, Planet.RAHU, Planet.KETU,
]

_SHORT = {
    Planet.SUN: "Su", Planet.MOON: "Mo", Planet.MARS: "Ma",
    Planet.MERCURY: "Me", Planet.JUPITER: "Ju", Planet.VENUS: "Ve",
    Planet.SATURN: "Sa", Planet.RAHU: "Ra", Planet.KETU: "Ke",
}

_LONG = {
    Planet.SUN: "Sun", Planet.MOON: "Moon", Planet.MARS: "Mars",
    Planet.MERCURY: "Mercury", Planet.JUPITER: "Jupiter", Planet.VENUS: "Venus",
    Planet.SATURN: "Saturn", Planet.RAHU: "Rahu", Planet.KETU: "Ketu",
}

_COL_W = 8   # width of each cell in the matrix


def print_aspect_matrix(matrix: AspectMatrix) -> None:
    """Print a 9×9 Graha Drishti matrix.

    Rows = aspecting planet, columns = aspected planet.
    Cell format: X/4(NN) where NN is degree-based strength (0–60).
    Empty cell = no aspect.
    """
    print()
    print(_SEP)
    print(f"  {'GRAHA DRISHTI — PLANETARY ASPECTS':^76}")
    print(_SEP)
    print("  Rows = aspecting planet  |  Cols = aspected planet")
    print("  Cell: fraction/quarters (strength 0–60 virupas)")
    print()

    # Header row
    header = f"  {'Aspecting ↓':>11} "
    for tgt in _NAVGRAHA:
        header += f"{_SHORT[tgt]:^{_COL_W}}"
    print(header)
    print("  " + _SEP2)

    for src in _NAVGRAHA:
        row = f"  {_LONG[src]:<11} "
        for tgt in _NAVGRAHA:
            if src == tgt:
                cell = "—"
            else:
                rel = matrix.aspects.get((src, tgt))
                if rel is None:
                    cell = "·"
                else:
                    cell = f"{rel.fraction_str}({rel.strength})"
            row += f"{cell:^{_COL_W}}"
        print(row)

    print()
    print("  " + "─" * 78)
    print("  ASPECT DETAIL (aspects with strength > 0)")
    print("  " + "─" * 78)

    found_any = False
    for src in _NAVGRAHA:
        aspects = matrix.from_planet(src)
        aspects_with_strength = [a for a in aspects if a.strength > 0]
        if not aspects_with_strength:
            continue
        found_any = True
        for a in aspects_with_strength:
            tgt_name = _LONG[a.aspected]
            print(
                f"  {_LONG[src]:<10}  →  {tgt_name:<10}"
                f"  house {a.house:>2}  {a.fraction_str}"
                f"  strength {a.strength:>2}/60"
            )
    if not found_any:
        print("  No aspects with non-zero strength.")
