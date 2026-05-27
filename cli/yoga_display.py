"""Display helper for Yoga detection results."""
from __future__ import annotations

from nakshatra.analysis.yoga.models import YogaMatch, YogaStrength

_SEP  = "─" * 80
_SEP2 = "─" * 78

_CATEGORY_LABELS = {
    "pancha_mahapurusha": "Pancha Mahapurusha Yogas",
    "raj":                "Raj Yogas",
    "dhana":              "Dhana Yogas",
    "chandra":            "Chandra Yogas",
    "surya":              "Surya Yogas",
    "special":            "Special Yogas",
    "nabhasa":            "Nabhasa Yogas",
    "arishta":            "Arishta Yogas / Doshas",
}

_STRENGTH_MARKER = {
    YogaStrength.VERY_STRONG: "★★★",
    YogaStrength.STRONG:      "★★ ",
    YogaStrength.MODERATE:    "★  ",
    YogaStrength.WEAK:        "·  ",
}


def print_yogas(matches: list[YogaMatch]) -> None:
    active   = [m for m in matches if not m.is_cancelled]
    cancelled = [m for m in matches if m.is_cancelled]
    arishta  = [m for m in active if not m.is_auspicious]
    auspicious = [m for m in active if m.is_auspicious]

    print()
    print(_SEP)
    print(f"  {'YOGA ANALYSIS':^76}")
    print(_SEP)
    print(f"  Found {len(active)} active yogas  "
          f"({len(cancelled)} cancelled / {len(arishta)} arishta)")
    print()

    # ── Active yogas by category ──────────────────────────────────────────────
    by_cat: dict[str, list[YogaMatch]] = {}
    for m in auspicious:
        by_cat.setdefault(m.category, []).append(m)

    for cat in _CATEGORY_LABELS:
        group = by_cat.get(cat, [])
        if not group:
            continue
        print(f"  {_CATEGORY_LABELS[cat].upper()}")
        print("  " + "─" * 78)
        for m in group:
            marker = _STRENGTH_MARKER.get(m.strength, "   ")
            print(f"  {marker}  {m.name:<36}  {m.strength.value:<12}  {m.source}")
            print(f"        {m.description}")
            print(f"        → {m.effects}")
            print()

    # ── Arishta yogas ─────────────────────────────────────────────────────────
    if arishta:
        print(f"  {'ARISHTA YOGAS / DOSHAS'.upper()}")
        print("  " + "─" * 78)
        for m in arishta:
            marker = _STRENGTH_MARKER.get(m.strength, "   ")
            print(f"  {marker}  {m.name:<36}  {m.strength.value:<12}  {m.source}")
            print(f"        {m.description}")
            print(f"        → {m.effects}")
            print()

    # ── Cancelled yogas (summary) ─────────────────────────────────────────────
    if cancelled:
        print("  " + "─" * 78)
        print(f"  CANCELLED YOGAS  ({len(cancelled)} present but neutralised)")
        print("  " + "─" * 78)
        for m in cancelled:
            reason = m.cancellation_reason or "cancellation condition met"
            print(f"  ✗  {m.name:<40}  Reason: {reason}")
        print()
