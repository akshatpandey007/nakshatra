"""Yoga calculator — loads yogas.json and evaluates against a Horoscope."""
from __future__ import annotations

import json
import os

from nakshatra.core.models.horoscope import Horoscope

from .context import ChartContext
from .evaluator import evaluate
from .models import YogaMatch, YogaStrength

_YOGAS_PATH = os.path.join(
    os.path.dirname(__file__),
    "..", "..", "..", "..", "data", "yogas.json"
)


def _score_strength(strength_def: dict, ctx: ChartContext) -> YogaStrength:
    """Compute yoga strength from the strength definition block."""
    score = 0
    for cond in strength_def.get("very_strong", []):
        if "note" in cond and len(cond) == 1:
            continue
        if evaluate(cond, ctx):
            score += 2
    for cond in strength_def.get("strong", []):
        if "note" in cond and len(cond) == 1:
            continue
        if evaluate(cond, ctx):
            score += 1
    for cond in strength_def.get("weak", []):
        if "note" in cond and len(cond) == 1:
            continue
        if evaluate(cond, ctx):
            score -= 1

    if score >= 2:
        return YogaStrength.VERY_STRONG
    if score == 1:
        return YogaStrength.STRONG
    if score == 0:
        return YogaStrength.MODERATE
    return YogaStrength.WEAK


def _check_cancellation(cancel_list: list, ctx: ChartContext) -> tuple[bool, str | None]:
    """Return (is_cancelled, reason_string)."""
    for cond in cancel_list:
        if "note" in cond and len(cond) == 1:
            continue
        if evaluate(cond, ctx):
            reason = cond.get("note") or _describe_cancellation(cond)
            return True, reason
    return False, None


def _describe_cancellation(cond: dict) -> str:
    t = cond.get("type", "")
    p = cond.get("planet", cond.get("lord_of", ""))
    if t == "planet_dignity":
        return f"{p} is {'/'.join(cond.get('values', []))}"
    if t == "lord_dignity":
        return f"Lord of house {p} is {'/'.join(cond.get('values', []))}"
    if t == "lord_in_house_type":
        return f"Lord of house {p} is in {cond.get('house_type','')} house"
    if t == "planet_combust":
        return f"{p} is combust"
    if t == "planets_conjunct":
        return f"{' + '.join(cond.get('planets', []))} conjunct"
    if t == "planet_aspects_planet":
        return f"{cond.get('aspecting')} aspects {cond.get('aspected')}"
    if t == "planet_in_house_type":
        return f"{p} is in {cond.get('house_type','')} house"
    return t.replace("_", " ")


class YogaCalculator:
    def __init__(self, yogas_path: str | None = None) -> None:
        path = yogas_path or os.path.normpath(_YOGAS_PATH)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self._yogas: list[dict] = data["yogas"]

    def calculate(self, horoscope: Horoscope) -> list[YogaMatch]:
        ctx = ChartContext(horoscope)
        results: list[YogaMatch] = []

        for yoga in self._yogas:
            # Evaluate main conditions
            try:
                present = evaluate(yoga["conditions"], ctx)
            except Exception:
                continue
            if not present:
                continue

            # Check cancellation
            try:
                cancelled, reason = _check_cancellation(yoga.get("cancellation", []), ctx)
            except Exception:
                cancelled, reason = False, None

            # Compute strength
            try:
                strength = _score_strength(yoga.get("strength", {}), ctx)
            except Exception:
                strength = YogaStrength.MODERATE

            results.append(YogaMatch(
                yoga_id=yoga["id"],
                name=yoga["name"],
                category=yoga["category"],
                source=yoga.get("source", ""),
                description=yoga.get("description", ""),
                effects=yoga.get("effects", ""),
                is_cancelled=cancelled,
                cancellation_reason=reason,
                strength=strength,
                strength_notes=(),
                is_auspicious=yoga.get("auspicious", True),
            ))

        return results
