#!/usr/bin/env python3
"""
Nakshatra — Interactive Vedic Astrology CLI

Usage:
    uv run python cli/app.py
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from nakshatra.core import (
    Ayanamsa,
    BirthData,
    HoroscopeCalculator,
    Horoscope,
    Planet,
    VargaType,
)
from nakshatra.core.enums.dignity import get_dignity, get_dignity_from_sign
from nakshatra.core.enums.sign import Sign

# ── formatting constants ──────────────────────────────────────────────────────

_SEP  = "─" * 80
_SEP2 = "─" * 78

_PLANET_ORDER = [
    Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
    Planet.JUPITER, Planet.VENUS, Planet.SATURN, Planet.RAHU, Planet.KETU,
]

_PLANET_LABELS = {
    Planet.SUN: "Sun", Planet.MOON: "Moon", Planet.MARS: "Mars",
    Planet.MERCURY: "Mercury", Planet.JUPITER: "Jupiter", Planet.VENUS: "Venus",
    Planet.SATURN: "Saturn", Planet.RAHU: "Rahu", Planet.KETU: "Ketu",
    Planet.ASCENDANT: "Lagna",
}

_DIGNITY_SE_IDS = {
    Planet.SUN: 0, Planet.MOON: 1, Planet.MARS: 4,
    Planet.MERCURY: 2, Planet.JUPITER: 5, Planet.VENUS: 3, Planet.SATURN: 6,
}

_AYANAMSA_MAP = {
    "1": ("Lahiri",     Ayanamsa.LAHIRI),
    "2": ("Raman",      Ayanamsa.RAMAN),
    "3": ("KP",         Ayanamsa.KRISHNAMURTI),
    "4": ("Yukteshwar", Ayanamsa.YUKTESHWAR),
}

_VARGA_MENU = [
    (VargaType.D1,  "D1  — Rasi (Birth Chart)"),
    (VargaType.D2,  "D2  — Hora (Wealth)"),
    (VargaType.D3,  "D3  — Drekkana (Siblings, Courage)"),
    (VargaType.D4,  "D4  — Chaturthamsa (Property, Fortune)"),
    (VargaType.D7,  "D7  — Saptamsa (Children)"),
    (VargaType.D9,  "D9  — Navamsa (Spouse, Dharma)"),
    (VargaType.D10, "D10 — Dasamsa (Career, Profession)"),
    (VargaType.D12, "D12 — Dwadasamsa (Parents)"),
    (VargaType.D16, "D16 — Shodasamsa (Vehicles, Comforts)"),
    (VargaType.D20, "D20 — Vimshamsa (Spiritual Progress)"),
    (VargaType.D24, "D24 — Chaturvimshamsa (Education)"),
    (VargaType.D27, "D27 — Saptavimshamsa (Strength, Vitality)"),
    (VargaType.D30, "D30 — Trimshamsa (Health, Afflictions)"),
    (VargaType.D40, "D40 — Khavedamsa (Maternal Legacy)"),
    (VargaType.D45, "D45 — Akshavedamsa (Paternal Legacy)"),
    (VargaType.D60, "D60 — Shashtiamsa (Past Karma)"),
]

# ── formatting helpers ────────────────────────────────────────────────────────

def _dms_full(degrees: float) -> str:
    d = int(degrees)
    m = int((degrees - d) * 60)
    s = ((degrees - d) * 60 - m) * 60
    return f"{d:3d}°{m:02d}'{s:04.1f}\""


def _deg_in_sign(degrees: float) -> str:
    deg_in = degrees % 30.0
    d = int(deg_in)
    m = int((deg_in - d) * 60)
    s = ((deg_in - d) * 60 - m) * 60
    return f"{d:2d}°{m:02d}'{s:04.1f}\""


def _status(planet: Planet, longitude: float, is_retrograde: bool) -> str:
    parts: list[str] = []
    se_id = _DIGNITY_SE_IDS.get(planet)
    if se_id is not None:
        d = get_dignity(se_id, longitude)
        if d:
            parts.append(d.value)
    if is_retrograde and planet not in (Planet.RAHU, Planet.KETU, Planet.ASCENDANT):
        parts.append("(R)")
    return " ".join(parts) if parts else ""


# ── input helpers ─────────────────────────────────────────────────────────────

def _prompt(text: str, default: str = "") -> str:
    hint = f" [{default}]" if default else ""
    value = input(f"  {text}{hint}: ").strip()
    return value if value else default


def _choose(options: list[tuple[str, str]], title: str = "") -> str:
    """Print a numbered list and return the chosen key."""
    if title:
        print(f"\n  {title}")
    for key, label in options:
        print(f"  {key}. {label}")
    while True:
        choice = input("\n  Enter number: ").strip()
        if choice in {k for k, _ in options}:
            return choice
        print("  Invalid choice, try again.")


# ── birth data input ──────────────────────────────────────────────────────────

def _collect_birth_data() -> tuple[BirthData, str, str, str]:
    """Prompt for birth data, return (BirthData, date_str, time_str, tz_str)."""
    print()
    print(_SEP)
    print(f"  {'ENTER BIRTH DETAILS':^76}")
    print(_SEP)

    date_str = _prompt("Date of birth (YYYY-MM-DD)", "1999-08-13")
    time_str = _prompt("Time of birth (HH:MM or HH:MM:SS)", "06:39")
    tz_str   = _prompt("Timezone (IANA, e.g. Asia/Kolkata)", "Asia/Kolkata")
    lat      = float(_prompt("Latitude  (N positive)", "26.2167"))
    lon      = float(_prompt("Longitude (E positive)", "81.2333"))

    print()
    ayanamsa_choice = _choose(
        [("1","Lahiri (default)"), ("2","Raman"), ("3","KP"), ("4","Yukteshwar")],
        title="Ayanamsa:",
    )
    _, ayanamsa = _AYANAMSA_MAP[ayanamsa_choice]
    ayanamsa_name = _AYANAMSA_MAP[ayanamsa_choice][0]

    node_choice = _choose(
        [("1","True Node — JHora default"), ("2","Mean Node — Parashara's Light default")],
        title="Rahu/Ketu node type:",
    )
    use_mean_node = (node_choice == "2")

    # Parse datetime
    fmt = "%Y-%m-%d %H:%M:%S" if time_str.count(":") == 2 else "%Y-%m-%d %H:%M"
    naive = datetime.strptime(f"{date_str} {time_str}", fmt)
    try:
        tz = ZoneInfo(tz_str)
    except ZoneInfoNotFoundError:
        print(f"\n  ERROR: unknown timezone '{tz_str}'", file=sys.stderr)
        sys.exit(1)
    utc_dt = naive.replace(tzinfo=tz).astimezone(timezone.utc)

    birth = BirthData(
        datetime_utc=utc_dt,
        latitude=lat,
        longitude=lon,
        ayanamsa=ayanamsa,
        use_mean_node=use_mean_node,
    )

    print()
    print(_SEP)
    print(f"  {'BIRTH DATA':^76}")
    print(_SEP)
    print(f"  Date/Time (local) : {date_str} {time_str}  {tz_str}")
    print(f"  Date/Time (UTC)   : {utc_dt.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"  Location          : {lat}°N  {lon}°E")
    print(f"  Ayanamsa          : {ayanamsa_name}")
    print(f"  Rahu/Ketu node    : {'Mean Node (PL default)' if use_mean_node else 'True Node (JHora default)'}")

    return birth, date_str, time_str, tz_str


# ── chart display ─────────────────────────────────────────────────────────────

def _house_number(planet_sign: Sign, lagna_sign: Sign) -> int:
    return (planet_sign.value - lagna_sign.value) % 12 + 1


def _print_d1_detail(h: Horoscope) -> None:
    lagna_sign = h.houses.asc_sign
    print()
    print(_SEP)
    print(f"  {'D1 — RASI CHART (Birth Chart)':^76}")
    print(_SEP)
    print(
        f"  {'Planet':<10} {'H':>2}  {'Sign':<13} {'Deg in Sign':>12}  "
        f"{'Nakshatra':<22} {'Pd'}  Status"
    )
    print("  " + _SEP2)

    for planet in _PLANET_ORDER + [Planet.ASCENDANT]:
        pos = h.planet(planet)
        if pos is None:
            continue
        label  = _PLANET_LABELS[planet]
        house  = _house_number(pos.sign, lagna_sign)
        status = _status(planet, pos.longitude, pos.is_retrograde)
        nak    = pos.nakshatra.name.replace("_", " ").title()
        print(
            f"  {label:<10} {house:>2}  {pos.sign.name.title():<13}"
            f" {_deg_in_sign(pos.longitude):>12}"
            f"  {nak:<22} {pos.nakshatra_pada}     {status}"
        )


def _print_varga_detail(h: Horoscope, vt: VargaType, title: str) -> None:
    chart = h.varga(vt)
    if chart is None:
        print(f"  Chart D{int(vt)} not available.")
        return

    # Varga lagna determines house numbers
    lagna_sign = chart.sign_of(Planet.ASCENDANT)
    if lagna_sign is None:
        print(f"  Chart D{int(vt)}: Lagna not available.")
        return

    is_d1 = vt == VargaType.D1
    if is_d1:
        print()
        print(_SEP)
        print(f"  {title:^76}")
        print(_SEP)
        print(
            f"  {'Planet':<10} {'H':>2}  {'Sign':<13} {'Deg in Sign':>12}  "
            f"{'Nakshatra':<22} {'Pd'}  Status"
        )
    else:
        print()
        print(_SEP)
        print(f"  {title:^76}")
        print(_SEP)
        print(f"  {'Planet':<10} {'H':>2}  {'Sign':<13} {'Deg in Sign':>12}  Status")
    print("  " + _SEP2)

    for planet in _PLANET_ORDER + [Planet.ASCENDANT]:
        sign = chart.sign_of(planet)
        if sign is None:
            continue
        label  = _PLANET_LABELS[planet]
        house  = _house_number(sign, lagna_sign)
        d1_pos = h.planet(planet)

        # Degree in sign: only available in D1
        deg_str = _deg_in_sign(d1_pos.longitude) if (is_d1 and d1_pos) else f"{'—':>12}"

        # Dignity: sign-based for all vargas
        dignity_str = ""
        se_id = _DIGNITY_SE_IDS.get(planet)
        if se_id is not None:
            d = get_dignity_from_sign(se_id, sign.value)
            if d:
                dignity_str = d.value

        # Retrograde: physical property — same in every varga
        retro_str = ""
        if (
            d1_pos is not None
            and d1_pos.is_retrograde
            and planet not in (Planet.RAHU, Planet.KETU, Planet.ASCENDANT)
        ):
            retro_str = "(R)"

        status = " ".join(filter(None, [dignity_str, retro_str]))

        if is_d1 and d1_pos:
            nak = d1_pos.nakshatra.name.replace("_", " ").title()
            print(
                f"  {label:<10} {house:>2}  {sign.name.title():<13} {deg_str}"
                f"  {nak:<22} {d1_pos.nakshatra_pada}     {status}"
            )
        else:
            print(f"  {label:<10} {house:>2}  {sign.name.title():<13} {deg_str}  {status}")


# ── menus ─────────────────────────────────────────────────────────────────────

def _menu_divisional_charts(h: Horoscope) -> None:
    while True:
        print()
        print(_SEP)
        print(f"  {'DIVISIONAL CHARTS':^76}")
        print(_SEP)
        for i, (_, label) in enumerate(_VARGA_MENU, 1):
            print(f"  {i:>2}. {label}")
        print(f"  {'0':>2}. Back")

        choice = input("\n  Enter number: ").strip()
        if choice == "0":
            return
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(_VARGA_MENU):
                vt, label = _VARGA_MENU[idx]
                short_title = label.strip()
                _print_varga_detail(h, vt, short_title)
            else:
                print("  Invalid choice, try again.")
        except ValueError:
            print("  Invalid choice, try again.")

        input("\n  Press Enter to continue...")


def _main_menu(h: Horoscope) -> None:
    while True:
        print()
        print(_SEP)
        print(f"  {'MAIN MENU':^76}")
        print(_SEP)
        print("   1. Birth Chart (D1 — full detail)")
        print("   2. Divisional Charts")
        print("   0. Quit")

        choice = input("\n  Enter number: ").strip()

        if choice == "0":
            print("\n  Goodbye.\n")
            sys.exit(0)
        elif choice == "1":
            _print_d1_detail(h)
            input("\n  Press Enter to continue...")
        elif choice == "2":
            _menu_divisional_charts(h)
        else:
            print("  Invalid choice, try again.")


# ── entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    print()
    print(_SEP)
    print(f"  {'NAKSHATRA — VEDIC ASTROLOGY':^76}")
    print(_SEP)

    birth, *_ = _collect_birth_data()

    print("\n  Computing chart...")
    h = HoroscopeCalculator().calculate(birth)
    print("  Done.")

    _main_menu(h)


if __name__ == "__main__":
    main()
