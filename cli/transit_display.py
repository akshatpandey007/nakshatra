"""Display helper for transit analysis."""
from __future__ import annotations

from nakshatra.core.enums.planet import Planet
from nakshatra.analysis.transits.calculator import TransitResult
from nakshatra.analysis.ashtakavarga.calculator import AshtakavargaResult

_SEP  = "─" * 80
_SEP2 = "─" * 78

_PLANET_LABEL = {
    Planet.SUN:     "Sun",     Planet.MOON:    "Moon",
    Planet.MARS:    "Mars",    Planet.MERCURY: "Mercury",
    Planet.JUPITER: "Jupiter", Planet.VENUS:   "Venus",
    Planet.SATURN:  "Saturn",  Planet.RAHU:    "Rahu",
    Planet.KETU:    "Ketu",
}

_SIGN_NAMES = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

_NAVGRAHA = [
    Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
    Planet.JUPITER, Planet.VENUS, Planet.SATURN, Planet.RAHU, Planet.KETU,
]


def _deg_in_sign(lon: float) -> str:
    d = int(lon % 30)
    m = int(((lon % 30) - d) * 60)
    return f"{d:2d}°{m:02d}'"


def print_transits(result: TransitResult, avarga: AshtakavargaResult | None = None) -> None:
    print()
    print(_SEP)
    print(f"  {'TRANSITS — ' + result.as_of.strftime('%d %b %Y  %H:%M UTC'):^76}")
    print(_SEP)
    print()

    # ── Main transit table ────────────────────────────────────────────────────
    print(f"  {'Planet':<10} {'Sign':<13} {'Deg':>7}  {'H':>2}  {'R'}  "
          f"{'Bindus':>6}  Aspects natal planets")
    print("  " + _SEP2)

    for planet in _NAVGRAHA:
        info = result.get(planet)
        if info is None:
            continue

        label    = _PLANET_LABEL[planet]
        sign_name = info.sign.name.title()
        deg_str  = _deg_in_sign(info.longitude)
        retro    = "R" if info.is_retrograde and planet not in (Planet.RAHU, Planet.KETU) else " "

        # Ashtakavarga bindus for the sign this planet is transiting
        bindus_str = ""
        if avarga:
            sign_idx = int(info.longitude / 30) % 12
            p_bindus = avarga.bhinna.get(planet)
            if p_bindus:
                b = p_bindus[sign_idx]
                bindus_str = f"{b}/8"

        # Aspect targets
        aspect_labels = [
            f"{_PLANET_LABEL[a.natal_planet]}(H{a.house_from_transit})"
            for a in info.transit_aspects
        ]
        aspects_str = "  ".join(aspect_labels) if aspect_labels else "—"

        print(
            f"  {label:<10} {sign_name:<13} {deg_str:>7}  {info.natal_house:>2}  {retro}"
            f"  {bindus_str:>6}  {aspects_str}"
        )

    # ── Significant transits (slow planets over natal planets) ────────────────
    slow = [Planet.JUPITER, Planet.SATURN, Planet.RAHU, Planet.KETU]
    significant: list[str] = []

    for planet in slow:
        info = result.get(planet)
        if info is None:
            continue
        for asp in info.transit_aspects:
            significant.append(
                f"  {_PLANET_LABEL[planet]:<10} aspects natal "
                f"{_PLANET_LABEL[asp.natal_planet]:<10}"
                f" (house {asp.house_from_transit} from transit {_PLANET_LABEL[planet]})"
            )

    if significant:
        print()
        print("  " + "─" * 78)
        print("  KEY TRANSITS  (slow planets aspecting natal positions)")
        print("  " + "─" * 78)
        for line in significant:
            print(line)

    # ── Saturn & Jupiter house transit ────────────────────────────────────────
    print()
    print("  " + "─" * 78)
    print("  SLOW PLANET HOUSE POSITIONS (natal house from Lagna)")
    print("  " + "─" * 78)
    for planet in [Planet.SATURN, Planet.JUPITER, Planet.RAHU, Planet.KETU]:
        info = result.get(planet)
        if info is None:
            continue
        sign_name = info.sign.name.title()
        retro = " (R)" if info.is_retrograde else ""
        bindus_str = ""
        if avarga:
            sign_idx = int(info.longitude / 30) % 12
            sarva_b  = avarga.sarva[sign_idx]
            p_bindus = avarga.bhinna.get(planet)
            planet_b = p_bindus[sign_idx] if p_bindus else "—"
            bindus_str = f"  planet bindus {planet_b}/8 · sarva {sarva_b}/56"
        print(
            f"  {_PLANET_LABEL[planet]:<10}  House {info.natal_house:>2}  "
            f"({sign_name}){retro}{bindus_str}"
        )
