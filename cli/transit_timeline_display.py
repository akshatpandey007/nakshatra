"""Display helpers for transit timeline (Option C) and dasha-transit analysis (Option B)."""
from __future__ import annotations

from calendar import month_abbr
from typing import TYPE_CHECKING

from nakshatra.core.enums.planet import Planet
from nakshatra.analysis.transits.scanner import ScanResult, MonthlySnapshot

if TYPE_CHECKING:
    from nakshatra.analysis.dasha.models import DashaPeriod

_SEP  = "─" * 80
_SEP2 = "─" * 78

_PLANET_LABEL = {
    Planet.SUN: "Sun", Planet.MOON: "Moon", Planet.MARS: "Mars",
    Planet.MERCURY: "Mercury", Planet.JUPITER: "Jupiter", Planet.VENUS: "Venus",
    Planet.SATURN: "Saturn", Planet.RAHU: "Rahu", Planet.KETU: "Ketu",
}

_SLOW = [Planet.SATURN, Planet.JUPITER, Planet.RAHU, Planet.KETU]

_SIGN_NAMES = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]


def _sign_abbr(sign_name: str) -> str:
    return sign_name[:3]


def _dasha_tag(maha: Planet | None, antar: Planet | None) -> str:
    if maha is None:
        return "—"
    m = _PLANET_LABEL[maha]
    a = _PLANET_LABEL[antar] if antar else "?"
    return f"{m}/{a}"


def _print_ingress_table(result: ScanResult, title: str = "SIGN INGRESSES") -> None:
    print()
    print(f"  {title}")
    print("  " + "─" * 78)
    print(f"  {'~Date':<13} {'Planet':<10} {'Sign':<13} {'H':>2}  {'R'}  Maha / Antar")
    print("  " + "─" * 78)

    if not result.ingresses:
        print("  (no sign changes in this period)")
        return

    for ev in result.ingresses:
        date_str = ev.approx_date.strftime("%b %Y")
        retro    = "R" if ev.is_retrograde else " "
        dasha    = _dasha_tag(ev.maha_lord, ev.antar_lord)
        sign_str = ev.sign.name.title()
        print(
            f"  {date_str:<13} {_PLANET_LABEL[ev.planet]:<10} {sign_str:<13}"
            f" {ev.natal_house:>2}  {retro}  {dasha}"
        )


def _print_monthly_grid(result: ScanResult) -> None:
    print()
    print("  MONTHLY POSITIONS")
    print("  " + "─" * 78)
    # Header
    print(f"  {'Month':<9}", end="")
    for p in _SLOW:
        label = _PLANET_LABEL[p]
        print(f"  {label:<14}", end="")
    print("  Maha/Antar")
    print("  " + "─" * 78)

    prev_dasha = None
    for snap in result.monthly:
        dasha = _dasha_tag(snap.maha_lord, snap.antar_lord)
        # Mark dasha change
        dasha_marker = " ◀" if dasha != prev_dasha and prev_dasha is not None else "  "
        prev_dasha = dasha

        month_str = f"{month_abbr[snap.month]} {snap.year}"
        print(f"  {month_str:<9}", end="")
        for p in _SLOW:
            sign  = snap.signs.get(p)
            house = snap.houses.get(p, 0)
            r     = snap.retro.get(p, False)
            if sign:
                cell = f"{_sign_abbr(sign.name.title())}(H{house}){'R' if r else ' '}"
            else:
                cell = "—"
            print(f"  {cell:<14}", end="")
        print(f"  {dasha}{dasha_marker}")


def print_transit_timeline(result: ScanResult) -> None:
    """Option C — full slow planet transit timeline over a date range."""
    print()
    print(_SEP)
    title = (f"SLOW PLANET TRANSIT TIMELINE  "
             f"{result.start_date.strftime('%d %b %Y')} → "
             f"{result.end_date.strftime('%d %b %Y')}")
    print(f"  {title:^76}")
    print(_SEP)

    natal_moon  = _SIGN_NAMES[result.natal_moon_sign]
    natal_lagna = _SIGN_NAMES[result.natal_lagna_sign]
    print(f"  Natal Moon: {natal_moon}  |  Natal Lagna: {natal_lagna}")
    print(f"  H column = natal house from Lagna  |  ~ dates are month-resolution")

    _print_ingress_table(result, "SIGN INGRESSES (slow planets)")
    _print_monthly_grid(result)


def print_dasha_transit_analysis(
    result: ScanResult,
    natal_positions: dict,        # dict[Planet, PlanetPosition] from horoscope
    maha: "DashaPeriod",
    antar: "DashaPeriod | None" = None,
) -> None:
    """Option B — transits during a specific Maha or Antar dasha."""
    period = antar if antar else maha
    period_label = _PLANET_LABEL[period.lord]
    maha_label   = _PLANET_LABEL[maha.lord]

    print()
    print(_SEP)
    if antar:
        title = f"TRANSITS DURING  {maha_label} MD / {period_label} AD"
    else:
        title = f"TRANSITS DURING  {maha_label} Maha Dasha"
    print(f"  {title:^76}")
    print(_SEP)

    # Period span
    print(f"  Period : {period.start.strftime('%d %b %Y')} → {period.end.strftime('%d %b %Y')}")

    # Dasha lord natal position
    _print_dasha_lord_info(maha.lord, natal_positions, "Maha lord")
    if antar:
        _print_dasha_lord_info(antar.lord, natal_positions, "Antar lord")

    natal_moon  = _SIGN_NAMES[result.natal_moon_sign]
    natal_lagna = _SIGN_NAMES[result.natal_lagna_sign]
    print(f"  Natal Moon: {natal_moon}  |  Natal Lagna: {natal_lagna}")

    _print_ingress_table(result, "SIGN INGRESSES IN THIS PERIOD")

    # Key observations
    _print_key_observations(result, maha.lord, antar.lord if antar else None, natal_positions)

    _print_monthly_grid(result)


def _print_dasha_lord_info(
    planet: Planet,
    natal_positions: dict,
    role: str,
) -> None:
    pos = natal_positions.get(planet)
    if pos is None:
        return
    sign_idx  = int(pos.longitude / 30) % 12
    sign_name = _SIGN_NAMES[sign_idx]
    print(f"  {role:<12}: {_PLANET_LABEL[planet]:<10}  natal {sign_name}")


def _print_key_observations(
    result: ScanResult,
    maha_lord: Planet,
    antar_lord: Planet | None,
    natal_positions: dict,
) -> None:
    obs: list[str] = []

    # 1. When does a transiting slow planet enter the dasha lord's natal sign?
    for lord in filter(None, [maha_lord, antar_lord]):
        pos = natal_positions.get(lord)
        if pos is None:
            continue
        natal_sign_idx  = int(pos.longitude / 30) % 12
        natal_sign_name = _SIGN_NAMES[natal_sign_idx]
        for ev in result.ingresses:
            if ev.sign.value == natal_sign_idx:
                role = "Maha" if lord == maha_lord else "Antar"
                obs.append(
                    f"  ~{ev.approx_date.strftime('%b %Y')}  {_PLANET_LABEL[ev.planet]} "
                    f"enters {natal_sign_name} — {role} lord's natal sign"
                )

    # 2. Double transit: Jupiter + Saturn both in the same natal house
    house_by_month: dict[tuple[int, int], dict[Planet, int]] = {}
    for snap in result.monthly:
        key = (snap.year, snap.month)
        house_by_month[key] = snap.houses

    for (y, m), houses in house_by_month.items():
        jup_h = houses.get(Planet.JUPITER)
        sat_h = houses.get(Planet.SATURN)
        if jup_h and sat_h and jup_h == sat_h:
            obs.append(
                f"  {month_abbr[m]} {y}  Jupiter + Saturn both in H{jup_h} "
                f"— double transit (watch for major event)"
            )
            break  # report first occurrence only to avoid noise

    # 3. Slow planet over natal Moon house
    moon_h = (result.natal_moon_sign - result.natal_lagna_sign) % 12 + 1
    for ev in result.ingresses:
        if ev.natal_house == moon_h:
            obs.append(
                f"  ~{ev.approx_date.strftime('%b %Y')}  {_PLANET_LABEL[ev.planet]} "
                f"enters H{moon_h} — transiting natal Moon's house"
            )

    if obs:
        print()
        print("  KEY OBSERVATIONS")
        print("  " + "─" * 78)
        for line in obs:
            print(line)
