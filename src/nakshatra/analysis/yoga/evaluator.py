"""Condition evaluator for the yoga engine."""
from __future__ import annotations

from nakshatra.core.enums.planet import Planet

from .constants import (
    SIGN_LORDS, EXALTATION, DEBILITATION, OWN_SIGNS,
    NATURAL_BENEFICS, NATURAL_MALEFICS, NATURAL_FRIENDS, NATURAL_ENEMIES,
    HOUSE_TYPES, SIGN_TYPES, SEVEN_GRAHAS,
)
from .context import ChartContext

# Map JSON planet name strings to Planet enum
_PLANET_MAP: dict[str, Planet] = {
    "SUN": Planet.SUN, "MOON": Planet.MOON, "MARS": Planet.MARS,
    "MERCURY": Planet.MERCURY, "JUPITER": Planet.JUPITER,
    "VENUS": Planet.VENUS, "SATURN": Planet.SATURN,
    "RAHU": Planet.RAHU, "KETU": Planet.KETU,
}


def _resolve_planet(name: str, ctx: ChartContext) -> Planet | None:
    """Resolve a planet name string or 'lord_of_N' reference."""
    if name in _PLANET_MAP:
        return _PLANET_MAP[name]
    if name.startswith("lord_of_"):
        try:
            h = int(name.split("_")[-1])
            return ctx.house_lord(h)
        except (ValueError, IndexError):
            return None
    return None


def evaluate(condition: dict, ctx: ChartContext) -> bool:
    """Recursively evaluate a condition dict against the chart context."""
    # Skip documentation-only nodes
    if "note" in condition and len(condition) == 1:
        return True
    if "note" in condition and "type" not in condition and "all" not in condition \
            and "any" not in condition and "not" not in condition:
        return True

    # Logical operators
    if "all" in condition:
        return all(evaluate(c, ctx) for c in condition["all"])
    if "any" in condition:
        return any(evaluate(c, ctx) for c in condition["any"])
    if "not" in condition:
        return not evaluate(condition["not"], ctx)

    t = condition.get("type")
    if t is None:
        return True  # unrecognised → skip

    # ── Leaf conditions ───────────────────────────────────────────────────────

    if t == "planet_in_house":
        p = _resolve_planet(condition["planet"], ctx)
        if p is None:
            return False
        h = ctx.house_of(p)
        return h is not None and h in condition["houses"]

    if t == "planet_in_house_type":
        p = _resolve_planet(condition["planet"], ctx)
        if p is None:
            return False
        h = ctx.house_of(p)
        if h is None:
            return False
        return h in HOUSE_TYPES.get(condition["house_type"], frozenset())

    if t == "planet_dignity":
        p = _resolve_planet(condition["planet"], ctx)
        if p is None:
            return False
        d = ctx.dignity(p)
        return d in condition["values"]

    if t == "planet_navamsa_dignity":
        p = _resolve_planet(condition["planet"], ctx)
        if p is None:
            return False
        d = ctx.navamsa_dignity(p)
        return d is not None and d in condition["values"]

    if t == "planet_in_kendra_from_planet":
        p   = _resolve_planet(condition["planet"],      ctx)
        ref = _resolve_planet(condition["from_planet"], ctx)
        if p is None or ref is None:
            return False
        ps  = ctx.sign_of(p)
        rs  = ctx.sign_of(ref)
        if ps is None or rs is None:
            return False
        h = (ps - rs) % 12 + 1
        return h in {1, 4, 7, 10}

    if t == "planet_in_nth_from_planet":
        ref = _resolve_planet(condition["from_planet"], ctx)
        if ref is None:
            return False
        rs = ctx.sign_of(ref)
        if rs is None:
            return False

        # "n_values" variant: one planet, multiple house offsets
        if "n_values" in condition:
            p = _resolve_planet(condition["planet"], ctx)
            if p is None:
                return False
            ps = ctx.sign_of(p)
            if ps is None:
                return False
            h = (ps - rs) % 12 + 1
            return h in condition["n_values"]

        # "planets" variant: any of list in house n
        n = condition["n"]
        target_sign = (rs + n - 1) % 12
        planet_names = condition.get("planets", [condition.get("planet")])
        for name in planet_names:
            if name is None:
                continue
            p = _resolve_planet(name, ctx)
            if p is None:
                continue
            if ctx.sign_of(p) == target_sign:
                return True
        return False

    if t == "planets_conjunct":
        signs = []
        for name in condition["planets"]:
            p = _resolve_planet(name, ctx)
            if p is None:
                return False
            s = ctx.sign_of(p)
            if s is None:
                return False
            signs.append(s)
        return len(set(signs)) == 1

    if t == "lords_related":
        h1, h2 = condition["houses"]
        l1 = ctx.house_lord(h1)
        l2 = ctx.house_lord(h2)
        return ctx.is_related(l1, l2)

    if t == "lord_in_house":
        lord_of = condition["lord_of"]
        lord = ctx.house_lord(lord_of)
        h = ctx.house_of(lord)
        return h is not None and h in condition["houses"]

    if t == "lord_in_house_type":
        lord_of = condition["lord_of"]
        lord = ctx.house_lord(lord_of)
        h = ctx.house_of(lord)
        if h is None:
            return False
        return h in HOUSE_TYPES.get(condition["house_type"], frozenset())

    if t == "lord_dignity":
        lord_of = condition["lord_of"]
        lord = ctx.house_lord(lord_of)
        d = ctx.dignity(lord)
        return d in condition["values"]

    if t == "lord_exalted_or_own":
        lord = ctx.house_lord(condition["lord_of"])
        d = ctx.dignity(lord)
        return d in ("exalted", "own", "moolatrikona")

    if t == "house_has_planet":
        planet_type = condition.get("planet_type", "any")
        # Resolve house number (from lagna or from moon)
        if "house" in condition:
            house_num = condition["house"]
            planets = ctx.planets_in_house(house_num)
        elif "house_from_moon" in condition:
            moon_sign = ctx.sign_of(Planet.MOON)
            if moon_sign is None:
                return False
            house_n = condition["house_from_moon"]
            target_sign = (moon_sign + house_n - 1) % 12
            lagna = ctx.lagna_sign
            house_num = (target_sign - lagna) % 12 + 1
            planets = ctx.planets_in_house(house_num)
        else:
            return False

        if planet_type == "any":
            return len(planets) > 0
        if planet_type == "benefic":
            return any(p in NATURAL_BENEFICS for p in planets)
        if planet_type == "malefic":
            return any(p in NATURAL_MALEFICS for p in planets)
        # Specific planet name
        p = _resolve_planet(planet_type, ctx)
        return p in planets if p else False

    if t == "house_empty":
        # Supports reference="moon" with houses_from_ref and exclude_planets
        ref = condition.get("reference", "lagna")
        houses_from = condition.get("houses_from_ref", condition.get("houses", []))
        exclude = {_resolve_planet(n, ctx) for n in condition.get("exclude_planets", [])} - {None}

        if ref == "moon":
            moon_sign = ctx.sign_of(Planet.MOON)
            if moon_sign is None:
                return False
            for n in houses_from:
                target_sign = (moon_sign + n - 1) % 12
                for p in ctx.planets_in_sign(target_sign):
                    if p not in exclude:
                        return False
            return True
        else:
            for n in houses_from:
                if any(p not in exclude for p in ctx.planets_in_house(n)):
                    return False
            return True

    if t == "planet_combust":
        p = _resolve_planet(condition["planet"], ctx)
        return ctx.is_combust(p) if p else False

    if t == "papa_kartari":
        p = _resolve_planet(condition["planet"], ctx)
        return ctx.is_papa_kartari(p) if p else False

    if t == "shubha_kartari":
        p = _resolve_planet(condition["planet"], ctx)
        return ctx.is_shubha_kartari(p) if p else False

    if t == "mutual_aspect":
        planets = condition["planets"]
        a = _resolve_planet(planets[0], ctx)
        b = _resolve_planet(planets[1], ctx)
        if a is None or b is None:
            return False
        return ctx.mutual_aspect(a, b)

    if t == "planet_aspects_planet":
        src = _resolve_planet(condition["aspecting"], ctx)
        tgt = _resolve_planet(condition["aspected"],  ctx)
        if src is None or tgt is None:
            return False
        return ctx.aspects(src, tgt)

    if t == "planet_aspects_house":
        p = _resolve_planet(condition["planet"], ctx)
        if p is None:
            return False
        return ctx.aspects_house(p, condition["house"])

    if t == "all_planets_in_sign_type":
        target = SIGN_TYPES.get(condition["sign_type"], frozenset())
        return all(
            ctx.sign_of(p) in target
            for p in SEVEN_GRAHAS
            if ctx.sign_of(p) is not None
        )

    if t == "all_planets_in_house_type":
        target = HOUSE_TYPES.get(condition["house_type"], frozenset())
        return all(
            ctx.house_of(p) in target
            for p in SEVEN_GRAHAS
            if ctx.house_of(p) is not None
        )

    if t == "has_debilitated_planet":
        return len(ctx.debilitated_planets()) > 0

    if t == "debilitated_dispositor_in_kendra":
        for p in ctx.debilitated_planets():
            deb_sign = ctx.sign_of(p)
            if deb_sign is None:
                continue
            dispositor = SIGN_LORDS[deb_sign]
            dh = ctx.house_of(dispositor)
            if dh in {1, 4, 7, 10}:
                return True
            # Also from Moon
            moon_s = ctx.sign_of(Planet.MOON)
            if moon_s is not None:
                disp_s = ctx.sign_of(dispositor)
                if disp_s is not None:
                    h_from_moon = (disp_s - moon_s) % 12 + 1
                    if h_from_moon in {1, 4, 7, 10}:
                        return True
        return False

    if t == "debilitated_exaltation_lord_in_kendra":
        from .constants import EXALTATION
        for p in ctx.debilitated_planets():
            exalt_sign = EXALTATION.get(p)
            if exalt_sign is None:
                continue
            exalt_lord = SIGN_LORDS[exalt_sign]
            dh = ctx.house_of(exalt_lord)
            if dh in {1, 4, 7, 10}:
                return True
        return False

    if t == "debilitated_planet_aspected_by_dispositor":
        for p in ctx.debilitated_planets():
            deb_sign = ctx.sign_of(p)
            if deb_sign is None:
                continue
            dispositor = SIGN_LORDS[deb_sign]
            if ctx.aspects(dispositor, p):
                return True
        return False

    if t == "debilitated_planet_navamsa_strong":
        for p in ctx.debilitated_planets():
            nd = ctx.navamsa_dignity(p)
            if nd in ("exalted", "own", "moolatrikona"):
                return True
        return False

    if t == "kala_sarpa":
        return ctx.is_kala_sarpa()

    # Unrecognised condition type — skip (return True to not block the yoga)
    return True
