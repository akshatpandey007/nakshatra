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


def _offset_date(origin: date, days_float: float) -> date:
    """Convert a float day-offset from origin to a date, rounding to nearest day."""
    return origin + timedelta(days=round(days_float))


def _build_pratyantar(
    antar_lord: Planet,
    antar_origin: date,
    antar_total_days: float,
) -> tuple[DashaPeriod, ...]:
    """Build Pratyantar periods accumulated from antar_origin (no compounding rounding)."""
    start_idx = DASHA_ORDER.index(antar_lord)
    elapsed = 0.0
    periods: list[DashaPeriod] = []

    for i in range(9):
        lord = DASHA_ORDER[(start_idx + i) % 9]
        span_days = antar_total_days * DASHA_YEARS[lord] / 120.0
        start = _offset_date(antar_origin, elapsed)
        elapsed += span_days
        end = _offset_date(antar_origin, elapsed)
        periods.append(DashaPeriod(lord=lord, start=start, end=end, level=3))

    return tuple(periods)


def _build_antar(
    maha_lord: Planet,
    maha_origin: date,
    maha_total_days: float,
) -> tuple[DashaPeriod, ...]:
    """Build Antar periods accumulated from maha_origin (no compounding rounding)."""
    start_idx = DASHA_ORDER.index(maha_lord)
    elapsed = 0.0
    periods: list[DashaPeriod] = []

    for i in range(9):
        lord = DASHA_ORDER[(start_idx + i) % 9]
        span_days = maha_total_days * DASHA_YEARS[lord] / 120.0
        start = _offset_date(maha_origin, elapsed)
        elapsed += span_days
        end = _offset_date(maha_origin, elapsed)
        sub = _build_pratyantar(lord, start, span_days)
        periods.append(
            DashaPeriod(lord=lord, start=start, end=end, level=2, sub_periods=sub)
        )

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
        elapsed_fraction = position_in_nak / NAKSHATRA_SPAN   # portion already consumed

        start_lord = NAKSHATRA_LORDS[nak_index]
        start_idx = DASHA_ORDER.index(start_lord)

        # The first Maha Dasha started BEFORE birth — Moon was already inside this nakshatra
        first_dasha_total_days = DASHA_YEARS[start_lord] * YEAR_DAYS
        elapsed_days = elapsed_fraction * first_dasha_total_days
        first_dasha_origin = _offset_date(birth_date, -elapsed_days)

        # Build all 9 Maha Dashas anchored from first_dasha_origin (no compounding)
        elapsed = 0.0
        maha_periods: list[DashaPeriod] = []

        for i in range(9):
            lord = DASHA_ORDER[(start_idx + i) % 9]
            span_days = DASHA_YEARS[lord] * YEAR_DAYS
            start = _offset_date(first_dasha_origin, elapsed)
            elapsed += span_days
            end = _offset_date(first_dasha_origin, elapsed)
            antars = _build_antar(lord, start, span_days)
            maha_periods.append(
                DashaPeriod(lord=lord, start=start, end=end, level=1, sub_periods=antars)
            )

        return DashaTimeline(birth_date=birth_date, maha_dashas=tuple(maha_periods))
