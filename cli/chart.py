#!/usr/bin/env python3
"""
Nakshatra chart CLI — print a full Vedic horoscope from the command line.

Usage:
    uv run python cli/chart.py --date 1999-08-13 --time 06:39 --tz "Asia/Kolkata" --lat 26.2167 --lon 81.2333

    uv run python cli/chart.py -d 1999-08-13 -t 06:39 -z "America/New_York" --lat 40.71 --lon -74.00

    # Use UTC directly (skip --tz):
    uv run python cli/chart.py -d 1999-08-13 -t 01:09 --utc --lat 26.2167 --lon 81.2333

    # Choose ayanamsa:
    uv run python cli/chart.py -d 1999-08-13 -t 06:39 -z "Asia/Kolkata" --lat 26.2167 --lon 81.2333 --ayanamsa KP
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from nakshatra.core import (
    Ayanamsa,
    BirthData,
    HoroscopeCalculator,
    Planet,
    VargaType,
)
from nakshatra.core.enums.dignity import Dignity, get_dignity

# Traditional Navgraha order, Lagna last
_PLANET_ORDER = [
    Planet.SUN,
    Planet.MOON,
    Planet.MARS,
    Planet.MERCURY,
    Planet.JUPITER,
    Planet.VENUS,
    Planet.SATURN,
    Planet.RAHU,
    Planet.KETU,
]

_PLANET_LABELS = {
    Planet.SUN:       "Sun",
    Planet.MOON:      "Moon",
    Planet.MARS:      "Mars",
    Planet.MERCURY:   "Mercury",
    Planet.JUPITER:   "Jupiter",
    Planet.VENUS:     "Venus",
    Planet.SATURN:    "Saturn",
    Planet.RAHU:      "Rahu",
    Planet.KETU:      "Ketu",
    Planet.ASCENDANT: "Lagna",
}

# se_id values matching Planet enum
_DIGNITY_SE_IDS = {
    Planet.SUN: 0, Planet.MOON: 1, Planet.MARS: 4,
    Planet.MERCURY: 2, Planet.JUPITER: 5, Planet.VENUS: 3, Planet.SATURN: 6,
}

_AYANAMSA_MAP = {
    "LAHIRI":     Ayanamsa.LAHIRI,
    "RAMAN":      Ayanamsa.RAMAN,
    "KP":         Ayanamsa.KRISHNAMURTI,
    "YUKTESHWAR": Ayanamsa.YUKTESHWAR,
}

_SEP  = "─" * 80
_SEP2 = "─" * 78


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Print a complete Vedic horoscope from birth data.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("-d", "--date", required=True, metavar="YYYY-MM-DD")
    p.add_argument("-t", "--time", required=True, metavar="HH:MM[:SS]",
                   help="Local birth time (or UTC if --utc)")
    p.add_argument("-z", "--tz", metavar="TIMEZONE",
                   help='IANA timezone string, e.g. "Asia/Kolkata"')
    p.add_argument("--utc", action="store_true",
                   help="Treat --time as UTC directly")
    p.add_argument("--lat", required=True, type=float, metavar="DEGREES",
                   help="Latitude (N positive, S negative)")
    p.add_argument("--lon", required=True, type=float, metavar="DEGREES",
                   help="Longitude (E positive, W negative)")
    p.add_argument("--ayanamsa", default="LAHIRI",
                   choices=list(_AYANAMSA_MAP.keys()))
    p.add_argument("--mean-node", action="store_true",
                   help="Use Mean Node for Rahu/Ketu (Parashara's Light default). "
                        "Default is True Node (JHora default).")
    p.add_argument("--ephe", metavar="PATH",
                   help="Path to Swiss Ephemeris .se1 files")
    return p.parse_args()


def _to_utc(args: argparse.Namespace) -> datetime:
    fmt = "%Y-%m-%d %H:%M:%S" if args.time.count(":") == 2 else "%Y-%m-%d %H:%M"
    naive = datetime.strptime(f"{args.date} {args.time}", fmt)

    if args.utc:
        return naive.replace(tzinfo=timezone.utc)
    if not args.tz:
        print("ERROR: provide --tz TIMEZONE or use --utc", file=sys.stderr)
        sys.exit(1)
    try:
        tz = ZoneInfo(args.tz)
    except ZoneInfoNotFoundError:
        print(f"ERROR: unknown timezone '{args.tz}'", file=sys.stderr)
        sys.exit(1)
    return naive.replace(tzinfo=tz).astimezone(timezone.utc)


def _dms_full(degrees: float) -> str:
    """Absolute longitude → Deg°Min'Sec\" (e.g. 116°01'19\")"""
    d = int(degrees)
    m = int((degrees - d) * 60)
    s = ((degrees - d) * 60 - m) * 60
    return f"{d:3d}°{m:02d}'{s:04.1f}\""


def _deg_in_sign(degrees: float) -> str:
    """Degrees within the sign → D°MM'SS\" (e.g. 26°01'19\")"""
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


def _print_d1(h: object) -> None:
    from nakshatra.core import Horoscope
    assert isinstance(h, Horoscope)

    print(_SEP)
    print(f"  {'D1 — RASI CHART':^76}")
    print(_SEP)
    print(f"  {'Planet':<10} {'Sign':<14} {'Deg in Sign':>12}  {'Absolute':>12}  {'Nakshatra':<22} {'Pada'}  Status")
    print("  " + _SEP2)

    # Planets in traditional order first, then Lagna at the end
    display_order = _PLANET_ORDER + [Planet.ASCENDANT]

    for planet in display_order:
        pos = h.planet(planet)
        if pos is None:
            continue
        label  = _PLANET_LABELS[planet]
        status = _status(planet, pos.longitude, pos.is_retrograde)
        nak    = pos.nakshatra.name.replace("_", " ").title()
        print(
            f"  {label:<10} {pos.sign.name.title():<14}"
            f" {_deg_in_sign(pos.longitude):>12}"
            f"  {_dms_full(pos.longitude):>12}"
            f"  {nak:<22} {pos.nakshatra_pada}     {status}"
        )


def _print_vargas(h: object) -> None:
    from nakshatra.core import Horoscope
    assert isinstance(h, Horoscope)

    print()
    print(_SEP)
    print(f"  {'DIVISIONAL CHARTS — Lagna · Sun · Moon · Mars · Jupiter':^76}")
    print(_SEP)
    print(f"  {'Varga':<8} {'Lagna':<14} {'Sun':<14} {'Moon':<14} {'Mars':<14} {'Jupiter':<14}")
    print("  " + _SEP2)

    for vt in VargaType:
        chart = h.varga(vt)
        def s(p: Planet) -> str:
            sign = chart.sign_of(p)
            return sign.name.title() if sign is not None else "-"
        print(
            f"  D{int(vt):<6} {s(Planet.ASCENDANT):<14} {s(Planet.SUN):<14}"
            f" {s(Planet.MOON):<14} {s(Planet.MARS):<14} {s(Planet.JUPITER):<14}"
        )


def _print_all_vargas(h: object) -> None:
    from nakshatra.core import Horoscope
    assert isinstance(h, Horoscope)

    print()
    print(_SEP)
    print(f"  {'ALL PLANETS IN ALL VARGAS':^76}")
    print(_SEP)

    col_planets = [
        Planet.ASCENDANT, Planet.SUN, Planet.MOON, Planet.MARS,
        Planet.MERCURY, Planet.JUPITER, Planet.VENUS,
        Planet.SATURN, Planet.RAHU, Planet.KETU,
    ]
    col_names = ["Lag", "Sun", "Mon", "Mar", "Mer", "Jup", "Ven", "Sat", "Rah", "Ket"]

    print("  " + f"{'D':<5}" + "".join(f"{n:<8}" for n in col_names))
    print("  " + "─" * 85)

    for vt in VargaType:
        chart = h.varga(vt)
        row = f"  D{int(vt):<4}"
        for planet in col_planets:
            sign = chart.sign_of(planet)
            abbr = sign.name[:3].title() if sign is not None else "---"
            row += f"{abbr:<8}"
        print(row)


def main() -> None:
    args = _parse_args()
    utc_dt = _to_utc(args)

    print()
    print(_SEP)
    print(f"  {'NAKSHATRA — VEDIC HOROSCOPE':^76}")
    print(_SEP)
    print(f"  Date/Time (local) : {args.date} {args.time}  {args.tz or 'UTC'}")
    print(f"  Date/Time (UTC)   : {utc_dt.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"  Location          : {args.lat}°N  {args.lon}°E")
    print(f"  Ayanamsa          : {args.ayanamsa}")
    print(f"  Rahu/Ketu node    : {'Mean Node (PL default)' if args.mean_node else 'True Node (JHora default)'}")

    birth = BirthData(
        datetime_utc=utc_dt,
        latitude=args.lat,
        longitude=args.lon,
        ayanamsa=_AYANAMSA_MAP[args.ayanamsa],
        use_mean_node=args.mean_node,
        ephemeris_path=args.ephe,
    )

    h = HoroscopeCalculator().calculate(birth)

    _print_d1(h)
    _print_vargas(h)
    _print_all_vargas(h)

    print()
    print(_SEP)


if __name__ == "__main__":
    main()
