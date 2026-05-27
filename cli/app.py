#!/usr/bin/env python3
"""
Nakshatra — Interactive Vedic Astrology CLI

Usage:
    uv run python cli/app.py
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

# Auto-detect ephe/ folder next to the project root
_PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..")
_DEFAULT_EPHE = os.path.join(_PROJECT_ROOT, "ephe")
_EPHE_PATH: str | None = _DEFAULT_EPHE if os.path.isdir(_DEFAULT_EPHE) else None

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
from nakshatra.analysis.dasha import VimshottariCalculator, DashaTimeline
from nakshatra.analysis.dasha.models import DashaPeriod
from nakshatra.analysis.drishti import DrishtiCalculator
from nakshatra.analysis.karaka import CharaKaraka, calculate_chara_karakas
from nakshatra.analysis.sadesati import calculate_sade_sati, SadeSatiResult
from nakshatra.analysis.maitri import calculate_maitri, MaitriResult
from nakshatra.analysis.ashtakavarga import calculate_ashtakavarga, AshtakavargaResult
from nakshatra.analysis.yoga import YogaCalculator, YogaMatch
from nakshatra.analysis.transits import (
    calculate_transits, TransitResult,
    scan_transits, scan_dasha_period, ScanResult,
)
sys.path.insert(0, os.path.dirname(__file__))
from drishti_display import print_aspect_matrix
from maitri_display import print_maitri
from ashtakavarga_display import print_ashtakavarga
from yoga_display import print_yogas
from transit_display import print_transits
from transit_timeline_display import print_transit_timeline, print_dasha_transit_analysis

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
    karakas = calculate_chara_karakas(h.positions)

    print()
    print(_SEP)
    print(f"  {'D1 — RASI CHART (Birth Chart)':^76}")
    print(_SEP)
    print(
        f"  {'Planet':<10} {'H':>2}  {'Sign':<13} {'Deg in Sign':>12}  "
        f"{'Nakshatra':<22} {'Pd'}  {'Chara Karaka':<14}  Status"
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
        ck     = karakas[planet].value if planet in karakas else ""
        print(
            f"  {label:<10} {house:>2}  {pos.sign.name.title():<13}"
            f" {_deg_in_sign(pos.longitude):>12}"
            f"  {nak:<22} {pos.nakshatra_pada}     {ck:<14}  {status}"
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

_VARGA_BY_N: dict[int, tuple[VargaType, str]] = {
    int(vt): (vt, label) for vt, label in _VARGA_MENU
}


def _menu_divisional_charts(h: Horoscope) -> None:
    while True:
        print()
        print(_SEP)
        print(f"  {'DIVISIONAL CHARTS':^76}")
        print(_SEP)
        for i, (_, label) in enumerate(_VARGA_MENU, 1):
            print(f"  {i:>2}. {label}")
        print(f"\n   N. Enter chart number directly (e.g. 9, 60)")
        print(f"   0. Back")

        choice = input("\n  Enter number: ").strip().upper()
        if choice == "0":
            return

        if choice == "N":
            raw = input("  Chart number: ").strip()
            try:
                n = int(raw)
                if n in _VARGA_BY_N:
                    vt, label = _VARGA_BY_N[n]
                    _print_varga_detail(h, vt, label.strip())
                else:
                    supported = ", ".join(f"D{k}" for k in sorted(_VARGA_BY_N))
                    print(f"  D{n} is not a supported divisional chart.")
                    print(f"  Supported: {supported}")
            except ValueError:
                print("  Invalid number.")
            input("\n  Press Enter to continue...")
            continue

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(_VARGA_MENU):
                vt, label = _VARGA_MENU[idx]
                _print_varga_detail(h, vt, label.strip())
            else:
                print("  Invalid choice, try again.")
                continue
        except ValueError:
            print("  Invalid choice, try again.")
            continue

        input("\n  Press Enter to continue...")


# ── dasha display ─────────────────────────────────────────────────────────────

_PLANET_SHORT = {
    Planet.SUN: "Sun", Planet.MOON: "Moon", Planet.MARS: "Mars",
    Planet.MERCURY: "Mercury", Planet.JUPITER: "Jupiter", Planet.VENUS: "Venus",
    Planet.SATURN: "Saturn", Planet.RAHU: "Rahu", Planet.KETU: "Ketu",
}


def _fmt_date(d: object) -> str:
    from datetime import date as _date
    assert isinstance(d, _date)
    return d.strftime("%d %b %Y")


def _fmt_remaining(period: DashaPeriod, on: object) -> str:
    from datetime import date as _date
    assert isinstance(on, _date)
    y, m, d = period.duration_remaining(on)
    parts = []
    if y:
        parts.append(f"{y}y")
    if m:
        parts.append(f"{m}m")
    if d or not parts:
        parts.append(f"{d}d")
    return " ".join(parts) + " remaining"


def _print_snapshot(timeline: DashaTimeline, on: object) -> None:
    from datetime import date as _date
    assert isinstance(on, _date)

    md, ad, pd = timeline.current_snapshot(on)
    next_md = timeline.next_maha(on)
    next_ad = timeline.next_antar(on)
    next_pd = timeline.next_pratyantar(on)

    print()
    print(_SEP)
    print(f"  {'VIMSHOTTARI DASHA — ' + on.strftime('%d %b %Y'):^76}")
    print(_SEP)

    if md is None:
        print("  No dasha active on this date (outside 120-year span).")
        return

    print(f"  {'Maha Dasha':<16} {_PLANET_SHORT[md.lord]:<12}"
          f"  {_fmt_date(md.start)} → {_fmt_date(md.end)}"
          f"   ({_fmt_remaining(md, on)})")

    if ad:
        print(f"  {'Antar Dasha':<16} {_PLANET_SHORT[ad.lord]:<12}"
              f"  {_fmt_date(ad.start)} → {_fmt_date(ad.end)}"
              f"   ({_fmt_remaining(ad, on)})")

    if pd:
        print(f"  {'Pratyantar':<16} {_PLANET_SHORT[pd.lord]:<12}"
              f"  {_fmt_date(pd.start)} → {_fmt_date(pd.end)}"
              f"   ({_fmt_remaining(pd, on)})")

    print()
    print("  " + "─" * 78)
    print(f"  {'UPCOMING':}")
    print("  " + "─" * 78)

    if next_pd:
        print(f"  Next Pratyantar   {_PLANET_SHORT[next_pd.lord]:<12}"
              f"  {_fmt_date(next_pd.start)} → {_fmt_date(next_pd.end)}")
    if next_ad:
        print(f"  Next Antar Dasha  {_PLANET_SHORT[next_ad.lord]:<12}"
              f"  {_fmt_date(next_ad.start)} → {_fmt_date(next_ad.end)}")
    if next_md:
        print(f"  Next Maha Dasha   {_PLANET_SHORT[next_md.lord]:<12}"
              f"  {_fmt_date(next_md.start)} → {_fmt_date(next_md.end)}")


def _print_maha_timeline(timeline: DashaTimeline) -> None:
    from datetime import date as _date
    today = _date.today()
    print()
    print(_SEP)
    print(f"  {'MAHA DASHA TIMELINE':^76}")
    print(_SEP)
    print(f"  {'Planet':<12} {'Start':<14} {'End':<14} {'Years':>5}  {'Current?'}")
    print("  " + _SEP2)
    for md in timeline.maha_dashas:
        active = "◀  YOU ARE HERE" if md.contains(today) else ""
        years = round((md.end - md.start).days / 365.25, 1)
        print(
            f"  {_PLANET_SHORT[md.lord]:<12} {_fmt_date(md.start):<14}"
            f" {_fmt_date(md.end):<14} {years:>5}  {active}"
        )


_PLANET_NAME_MAP: dict[str, Planet] = {
    name.lower(): planet
    for planet, name in _PLANET_SHORT.items()
}
# extra aliases
_PLANET_NAME_MAP.update({
    "su": Planet.SUN, "mo": Planet.MOON, "ma": Planet.MARS,
    "me": Planet.MERCURY, "ju": Planet.JUPITER, "ve": Planet.VENUS,
    "sa": Planet.SATURN, "ra": Planet.RAHU, "ke": Planet.KETU,
    "rahu": Planet.RAHU, "ketu": Planet.KETU,
})


def _print_planet_dasha_tree(timeline: DashaTimeline, planet: Planet) -> None:
    from datetime import date as _date
    today = _date.today()

    md = next((m for m in timeline.maha_dashas if m.lord == planet), None)
    if md is None:
        print(f"  {_PLANET_SHORT[planet]} Maha Dasha not found in this timeline.")
        return

    name = _PLANET_SHORT[planet]
    years = round((md.end - md.start).days / 365.25, 1)
    active_md = "  ◀ CURRENT" if md.contains(today) else ""

    print()
    print(_SEP)
    print(f"  {(name + ' MAHA DASHA'):^76}")
    print(_SEP)
    print(f"  {_fmt_date(md.start)}  →  {_fmt_date(md.end)}   ({years} years){active_md}")
    print()

    for ad in md.sub_periods:
        active_ad = " ◀ current" if ad.contains(today) else ""
        print(
            f"  {_PLANET_SHORT[ad.lord]:<10}  "
            f"{_fmt_date(ad.start)} → {_fmt_date(ad.end)}{active_ad}"
        )
        for pd in ad.sub_periods:
            active_pd = " ◀" if pd.contains(today) else ""
            print(
                f"      {_PLANET_SHORT[pd.lord]:<10}  "
                f"{_fmt_date(pd.start)} → {_fmt_date(pd.end)}{active_pd}"
            )
        print()


def _print_antar_timeline(md: DashaPeriod) -> None:
    from datetime import date as _date
    today = _date.today()
    print()
    print(_SEP)
    print(f"  {('ANTAR DASHAS — ' + _PLANET_SHORT[md.lord] + ' Maha Dasha'):^76}")
    print(_SEP)
    print(f"  {'Planet':<12} {'Start':<14} {'End':<14}  {'Current?'}")
    print("  " + _SEP2)
    for ad in md.sub_periods:
        active = "◀  current" if ad.contains(today) else ""
        print(
            f"  {_PLANET_SHORT[ad.lord]:<12} {_fmt_date(ad.start):<14}"
            f" {_fmt_date(ad.end):<14}  {active}"
        )


def _menu_dasha(h: Horoscope, timeline: DashaTimeline) -> None:
    from datetime import date as _date, datetime as _datetime
    today = _date.today()

    while True:
        print()
        print(_SEP)
        print(f"  {'VIMSHOTTARI DASHA':^76}")
        print(_SEP)
        print("   1. Current period (today)")
        print("   2. Full Maha Dasha timeline")
        print("   3. Antar Dashas for current Maha Dasha")
        print("   4. Antar Dashas for any Maha Dasha")
        print("   5. Lookup any date")
        print("   6. Full tree for a planet  (e.g. Moon, Rahu, Sa)")
        print("   0. Back")

        choice = input("\n  Enter number: ").strip()

        if choice == "0":
            return

        elif choice == "1":
            _print_snapshot(timeline, today)
            input("\n  Press Enter to continue...")

        elif choice == "2":
            _print_maha_timeline(timeline)
            input("\n  Press Enter to continue...")

        elif choice == "3":
            md, _, _ = timeline.current_snapshot(today)
            if md:
                _print_antar_timeline(md)
            else:
                print("  No active Maha Dasha today.")
            input("\n  Press Enter to continue...")

        elif choice == "4":
            _print_maha_timeline(timeline)
            raw = input("\n  Enter Maha Dasha number (1–9): ").strip()
            try:
                idx = int(raw) - 1
                if 0 <= idx < len(timeline.maha_dashas):
                    _print_antar_timeline(timeline.maha_dashas[idx])
                else:
                    print("  Invalid number.")
            except ValueError:
                print("  Invalid input.")
            input("\n  Press Enter to continue...")

        elif choice == "5":
            raw = input("\n  Enter date (YYYY-MM-DD): ").strip()
            try:
                lookup = _datetime.strptime(raw, "%Y-%m-%d").date()
                _print_snapshot(timeline, lookup)
            except ValueError:
                print("  Invalid date format. Use YYYY-MM-DD.")
            input("\n  Press Enter to continue...")

        elif choice == "6":
            names = ", ".join(sorted({n for n in _PLANET_NAME_MAP if len(n) > 2}))
            raw = input(f"\n  Planet name ({names}): ").strip().lower()
            planet = _PLANET_NAME_MAP.get(raw)
            if planet is None:
                print(f"  Unknown planet '{raw}'. Try: {names}")
            else:
                _print_planet_dasha_tree(timeline, planet)
            input("\n  Press Enter to continue...")

        else:
            print("  Invalid choice, try again.")


_SIGN_NAMES = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]


def _print_sade_sati(result: SadeSatiResult) -> None:
    from datetime import date as _date
    today = _date.today()

    moon_name = _SIGN_NAMES[result.moon_sign_index]

    print()
    print(_SEP)
    print(f"  {'SADE SATI & DHAIYA — Moon in ' + moon_name:^76}")
    print(_SEP)
    print("  Sade Sati = Saturn transiting 12th/1st/2nd from natal Moon (~7.5 yrs)")
    print("  Dhaiya    = Saturn transiting 4th or 8th from natal Moon (~2.5 yrs each)")
    print()

    # ── Sade Sati periods ──
    print(f"  {'SADE SATI PERIODS':}")
    print("  " + "─" * 78)
    print(f"  {'Phase':<34} {'Start':<14} {'End':<14}  {'Yrs':>4}  Status")
    print("  " + "─" * 78)

    for p in result.sade_sati_periods:
        active = "◀ ACTIVE NOW" if p.start <= today < p.end else ""
        past   = "past" if p.end <= today else ""
        status = active or past
        print(
            f"  {p.phase.value:<34} {_fmt_date(p.start):<14}"
            f" {_fmt_date(p.end):<14}  {p.duration_years:>4}  {status}"
        )

    print()

    # ── Dhaiya periods ──
    print(f"  {'DHAIYA (SMALL PANOTI) PERIODS':}")
    print("  " + "─" * 78)
    print(f"  {'Type':<34} {'Start':<14} {'End':<14}  {'Yrs':>4}  Status")
    print("  " + "─" * 78)

    for p in result.dhaiya_periods:
        active = "◀ ACTIVE NOW" if p.start <= today < p.end else ""
        past   = "past" if p.end <= today else ""
        status = active or past
        print(
            f"  {p.kind.value:<34} {_fmt_date(p.start):<14}"
            f" {_fmt_date(p.end):<14}  {p.duration_years:>4}  {status}"
        )

    print()
    print("  " + "─" * 78)
    if result.is_in_sade_sati:
        cs = result.current_sade_sati
        print(f"  *** Currently in SADE SATI — {cs.phase.value.strip()} ***")
        print(f"      Ends: {_fmt_date(cs.end)}")
    elif result.is_in_dhaiya:
        cd = result.current_dhaiya
        print(f"  *** Currently in DHAIYA — {cd.kind.value} ***")
        print(f"      Ends: {_fmt_date(cd.end)}")
    else:
        # Find next
        future_ss = [p for p in result.sade_sati_periods if p.start > today]
        future_dh = [p for p in result.dhaiya_periods   if p.start > today]
        if future_ss:
            print(f"  Next Sade Sati : {future_ss[0].phase.value.strip()}")
            print(f"                   {_fmt_date(future_ss[0].start)} → {_fmt_date(future_ss[0].end)}")
        if future_dh:
            print(f"  Next Dhaiya    : {future_dh[0].kind.value}")
            print(f"                   {_fmt_date(future_dh[0].start)} → {_fmt_date(future_dh[0].end)}")


def _menu_transits(
    h: Horoscope,
    timeline: DashaTimeline,
    transits: TransitResult,
    avarga: AshtakavargaResult,
) -> None:
    from datetime import date as _date
    while True:
        print()
        print(_SEP)
        print(f"  {'TRANSITS':^76}")
        print(_SEP)
        print("   1. Today's transits (current sky vs natal)")
        print("   2. Transits for a specific date")
        print("   3. Slow planet transit timeline (date range)  [Option C]")
        print("   4. Transits during a dasha period             [Option B]")
        print("   0. Back")

        choice = input("\n  Enter number: ").strip()

        if choice == "0":
            return

        elif choice == "1":
            print_transits(transits, avarga)
            input("\n  Press Enter to continue...")

        elif choice == "2":
            raw = input("\n  Enter date (YYYY-MM-DD): ").strip()
            try:
                from datetime import datetime as _dt, timezone
                lookup_dt = _dt.strptime(raw, "%Y-%m-%d").replace(
                    hour=12, tzinfo=timezone.utc
                )
                specific = calculate_transits(h, _EPHE_PATH, as_of=lookup_dt)
                print_transits(specific, avarga)
            except ValueError:
                print("  Invalid date format. Use YYYY-MM-DD.")
            input("\n  Press Enter to continue...")

        elif choice == "3":
            from datetime import date as _date
            today = _date.today()
            raw_start = input(f"\n  Start date (YYYY-MM-DD) [{today.strftime('%Y-%m-%d')}]: ").strip()
            raw_end   = input(f"  End date   (YYYY-MM-DD) [{(today.replace(year=today.year+5)).strftime('%Y-%m-%d')}]: ").strip()
            try:
                start = _date.fromisoformat(raw_start) if raw_start else today
                end   = _date.fromisoformat(raw_end)   if raw_end   else today.replace(year=today.year + 5)
                months = (end.year - start.year) * 12 + (end.month - start.month) + 1
                print(f"\n  Scanning {months} months — please wait...")
                result = scan_transits(h, timeline, start, end, _EPHE_PATH)
                print_transit_timeline(result)
            except ValueError:
                print("  Invalid date format. Use YYYY-MM-DD.")
            input("\n  Press Enter to continue...")

        elif choice == "4":
            # Show Maha Dasha list, let user pick one, then optionally an Antar
            from datetime import date as _date
            today = _date.today()
            print()
            print(f"  {'#':<3} {'Maha Dasha':<12} {'Start':<14} {'End':<14}  Active?")
            print("  " + "─" * 60)
            for i, md in enumerate(timeline.maha_dashas, 1):
                active = "◀ now" if md.contains(today) else ""
                print(
                    f"  {i:<3} {_PLANET_SHORT[md.lord]:<12}"
                    f" {_fmt_date(md.start):<14} {_fmt_date(md.end):<14}  {active}"
                )

            raw = input("\n  Select Maha Dasha number: ").strip()
            try:
                idx = int(raw) - 1
                if not (0 <= idx < len(timeline.maha_dashas)):
                    print("  Invalid number.")
                    input("\n  Press Enter to continue...")
                    continue
            except ValueError:
                print("  Invalid input.")
                input("\n  Press Enter to continue...")
                continue

            maha = timeline.maha_dashas[idx]

            # Offer Antar Dasha sub-selection
            print()
            print(f"  Antar Dashas for {_PLANET_SHORT[maha.lord]}:")
            print(f"  {'0':<3} {'(full Maha Dasha)':<12}")
            for j, ad in enumerate(maha.sub_periods, 1):
                active = "◀ now" if ad.contains(today) else ""
                print(
                    f"  {j:<3} {_PLANET_SHORT[ad.lord]:<12}"
                    f" {_fmt_date(ad.start):<14} {_fmt_date(ad.end):<14}  {active}"
                )

            raw2 = input("\n  Select Antar Dasha (0 for full Maha): ").strip()
            try:
                aidx = int(raw2)
            except ValueError:
                aidx = 0

            antar = maha.sub_periods[aidx - 1] if 1 <= aidx <= len(maha.sub_periods) else None
            period = antar if antar else maha
            months = (period.end.year - period.start.year) * 12 + (period.end.month - period.start.month) + 1
            print(f"\n  Scanning {months} months — please wait...")
            result = scan_dasha_period(h, timeline, maha, antar, _EPHE_PATH)
            print_dasha_transit_analysis(result, h.positions, maha, antar)
            input("\n  Press Enter to continue...")

        else:
            print("  Invalid choice, try again.")


def _main_menu(
    h: Horoscope,
    timeline: DashaTimeline,
    aspect_matrix: object,
    sade_sati: SadeSatiResult,
    maitri: MaitriResult,
    avarga: AshtakavargaResult,
    yogas: list[YogaMatch],
    transits: TransitResult,
) -> None:
    while True:
        print()
        print(_SEP)
        print(f"  {'MAIN MENU':^76}")
        print(_SEP)
        print("   1. Birth Chart (D1 — full detail)")
        print("   2. Divisional Charts")
        print("   3. Vimshottari Dasha")
        print("   4. Graha Drishti (Planetary Aspects)")
        print("   5. Sade Sati & Dhaiya")
        print("   6. Graha Maitri (Planetary Friendship)")
        print("   7. Ashtakavarga")
        print("   8. Yoga Analysis")
        print("   9. Transits (Current Sky vs Natal)")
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
        elif choice == "3":
            _menu_dasha(h, timeline)
        elif choice == "4":
            print_aspect_matrix(aspect_matrix)
            input("\n  Press Enter to continue...")
        elif choice == "5":
            _print_sade_sati(sade_sati)
            input("\n  Press Enter to continue...")
        elif choice == "6":
            print_maitri(maitri)
            input("\n  Press Enter to continue...")
        elif choice == "7":
            print_ashtakavarga(avarga)
            input("\n  Press Enter to continue...")
        elif choice == "8":
            print_yogas(yogas)
            input("\n  Press Enter to continue...")
        elif choice == "9":
            _menu_transits(h, timeline, transits, avarga)
        else:
            print("  Invalid choice, try again.")


# ── entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    global _EPHE_PATH
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--ephe", metavar="PATH", default=None)
    args, _ = parser.parse_known_args()
    if args.ephe:
        _EPHE_PATH = args.ephe

    print()
    print(_SEP)
    print(f"  {'NAKSHATRA — VEDIC ASTROLOGY':^76}")
    print(_SEP)
    if _EPHE_PATH:
        print(f"  Ephemeris : {os.path.abspath(_EPHE_PATH)}")

    birth, *_ = _collect_birth_data()

    print("\n  Computing chart...")
    h = HoroscopeCalculator().calculate(
        birth.model_copy(update={"ephemeris_path": _EPHE_PATH})
    )

    moon_pos = h.planet(Planet.MOON)
    assert moon_pos is not None
    timeline = VimshottariCalculator().calculate(moon_pos, birth.datetime_utc.date())
    aspect_matrix = DrishtiCalculator().calculate(h.positions)
    moon_sign_index = int(moon_pos.longitude / 30) % 12
    sade_sati = calculate_sade_sati(moon_sign_index, birth.datetime_utc.date())
    maitri = calculate_maitri(h.positions)
    lagna_pos = h.planet(Planet.ASCENDANT)
    assert lagna_pos is not None
    avarga = calculate_ashtakavarga(h.positions, lagna_pos.longitude)
    yogas    = YogaCalculator().calculate(h)
    transits = calculate_transits(h, _EPHE_PATH)
    print("  Done.")

    _main_menu(h, timeline, aspect_matrix, sade_sati, maitri, avarga, yogas, transits)


if __name__ == "__main__":
    main()
