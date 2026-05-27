"""Slow planet transit scanner — sign ingresses over a date range, correlated with dashas."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import TYPE_CHECKING

from nakshatra.core.enums.planet import Planet
from nakshatra.core.enums.sign import Sign
from nakshatra.core.models.horoscope import Horoscope

from .calculator import calculate_transits

if TYPE_CHECKING:
    from nakshatra.analysis.dasha.models import DashaTimeline, DashaPeriod

_SLOW_PLANETS = [Planet.SATURN, Planet.JUPITER, Planet.RAHU, Planet.KETU]


@dataclass(frozen=True)
class TransitIngress:
    """A slow planet crossing into a new sign (monthly resolution)."""
    approx_date: date          # 1st of the month when change was detected
    planet: Planet
    sign: Sign
    natal_house: int
    is_retrograde: bool
    maha_lord: Planet | None
    antar_lord: Planet | None


@dataclass(frozen=True)
class MonthlySnapshot:
    year: int
    month: int
    signs:  dict[Planet, Sign]
    houses: dict[Planet, int]
    retro:  dict[Planet, bool]
    maha_lord:  Planet | None
    antar_lord: Planet | None


@dataclass
class ScanResult:
    start_date: date
    end_date:   date
    natal_lagna_sign: int
    natal_moon_sign:  int
    ingresses: list[TransitIngress]
    monthly:   list[MonthlySnapshot]


def _advance_month(d: date) -> date:
    if d.month == 12:
        return date(d.year + 1, 1, 1)
    return date(d.year, d.month + 1, 1)


def scan_transits(
    natal: Horoscope,
    timeline: "DashaTimeline",
    start: date,
    end: date,
    ephemeris_path: str | None = None,
) -> ScanResult:
    """
    Iterate month by month from start to end.
    For each month compute slow planet signs and detect sign changes (ingresses).
    Tag every snapshot and ingress with the running Maha+Antar dasha.
    """
    natal_lagna_sign = natal.houses.asc_sign.value
    natal_moon_pos   = natal.planet(Planet.MOON)
    natal_moon_sign  = int(natal_moon_pos.longitude / 30) % 12 if natal_moon_pos else 0

    monthly: list[MonthlySnapshot] = []
    ingresses: list[TransitIngress] = []
    prev_signs: dict[Planet, Sign] = {}

    current = date(start.year, start.month, 1)
    while current <= end:
        # Use the 15th at noon UTC as the representative moment for the month
        dt = datetime(current.year, current.month, 15, 12, 0, tzinfo=timezone.utc)
        result = calculate_transits(natal, ephemeris_path, as_of=dt)

        md, ad, _ = timeline.current_snapshot(current)
        maha_lord  = md.lord if md else None
        antar_lord = ad.lord if ad else None

        signs:  dict[Planet, Sign] = {}
        houses: dict[Planet, int]  = {}
        retro:  dict[Planet, bool] = {}

        for planet in _SLOW_PLANETS:
            info = result.get(planet)
            if info:
                signs[planet]  = info.sign
                houses[planet] = info.natal_house
                retro[planet]  = info.is_retrograde

        # Detect ingresses (sign changed vs previous month)
        for planet in _SLOW_PLANETS:
            if planet in prev_signs and planet in signs:
                if prev_signs[planet] != signs[planet]:
                    ingresses.append(TransitIngress(
                        approx_date=current,
                        planet=planet,
                        sign=signs[planet],
                        natal_house=houses.get(planet, 0),
                        is_retrograde=retro.get(planet, False),
                        maha_lord=maha_lord,
                        antar_lord=antar_lord,
                    ))

        prev_signs = dict(signs)
        monthly.append(MonthlySnapshot(
            year=current.year, month=current.month,
            signs=signs, houses=houses, retro=retro,
            maha_lord=maha_lord, antar_lord=antar_lord,
        ))

        current = _advance_month(current)

    return ScanResult(
        start_date=start,
        end_date=end,
        natal_lagna_sign=natal_lagna_sign,
        natal_moon_sign=natal_moon_sign,
        ingresses=ingresses,
        monthly=monthly,
    )


def scan_dasha_period(
    natal: Horoscope,
    timeline: "DashaTimeline",
    maha: "DashaPeriod",
    antar: "DashaPeriod | None" = None,
    ephemeris_path: str | None = None,
) -> ScanResult:
    """Convenience wrapper: scan the full extent of a Maha or Antar dasha period."""
    period = antar if antar else maha
    return scan_transits(
        natal, timeline,
        start=period.start,
        end=period.end,
        ephemeris_path=ephemeris_path,
    )
