from __future__ import annotations

from datetime import date, timedelta

from nakshatra.core.enums.planet import Planet
from nakshatra.core.models.planet_position import PlanetPosition

from .constants import (
    DASHA_ORDER,
    DASHA_YEARS,
    NAKSHATRA_LORDS,
    NAKSHATRA_SPAN,
    YEAR_DAYS,
)
from .models import DashaPeriod, DashaTimeline


def _days(years: float) -> int:
    return round(years * YEAR_DAYS)


def _build_pratyantar(
    antar_lord: Planet,
    antar_start: date,
    antar_years: float,
) -> tuple[DashaPeriod, ...]:
    """Build all 9 Pratyantar Dasha periods within one Antar Dasha."""
    start_idx = DASHA_ORDER.index(antar_lord)
    cursor = antar_start
    periods: list[DashaPeriod] = []

    for i in range(9):
        lord = DASHA_ORDER[(start_idx + i) % 9]
        pratyantar_years = antar_years * DASHA_YEARS[lord] / 120.0
        end = cursor + timedelta(days=_days(pratyantar_years))
        periods.append(DashaPeriod(lord=lord, start=cursor, end=end, level=3))
        cursor = end

    return tuple(periods)


def _build_antar(
    maha_lord: Planet,
    maha_start: date,
    maha_years: float,
) -> tuple[DashaPeriod, ...]:
    """Build all 9 Antar Dasha periods within one Maha Dasha."""
    start_idx = DASHA_ORDER.index(maha_lord)
    cursor = maha_start
    periods: list[DashaPeriod] = []

    for i in range(9):
        lord = DASHA_ORDER[(start_idx + i) % 9]
        antar_years = maha_years * DASHA_YEARS[lord] / 120.0
        end = cursor + timedelta(days=_days(antar_years))
        sub = _build_pratyantar(lord, cursor, antar_years)
        periods.append(
            DashaPeriod(lord=lord, start=cursor, end=end, level=2, sub_periods=sub)
        )
        cursor = end

    return tuple(periods)


class VimshottariCalculator:
    """Compute the full Vimshottari Dasha timeline from Moon position + birth date."""

    def calculate(
        self,
        moon_position: PlanetPosition,
        birth_date: date,
    ) -> DashaTimeline:
        nak_index = int(moon_position.longitude / NAKSHATRA_SPAN)
        position_in_nak = moon_position.longitude % NAKSHATRA_SPAN
        balance_fraction = 1.0 - (position_in_nak / NAKSHATRA_SPAN)

        start_lord = NAKSHATRA_LORDS[nak_index]
        start_idx = DASHA_ORDER.index(start_lord)

        first_years = DASHA_YEARS[start_lord] * balance_fraction
        cursor = birth_date
        maha_periods: list[DashaPeriod] = []

        for i in range(9):
            lord = DASHA_ORDER[(start_idx + i) % 9]
            years = first_years if i == 0 else float(DASHA_YEARS[lord])
            end = cursor + timedelta(days=_days(years))
            antars = _build_antar(lord, cursor, years)
            maha_periods.append(
                DashaPeriod(lord=lord, start=cursor, end=end, level=1, sub_periods=antars)
            )
            cursor = end

        return DashaTimeline(birth_date=birth_date, maha_dashas=tuple(maha_periods))
