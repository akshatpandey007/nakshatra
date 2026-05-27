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
    return origin + timedelta(days=round(days_float))


def _build_pratyantar(
    antar_lord: Planet,
    antar_origin: date,
    antar_total_days: float,
) -> tuple[DashaPeriod, ...]:
    start_idx = DASHA_ORDER.index(antar_lord)
    elapsed = 0.0
    periods: list[DashaPeriod] = []
    for i in range(9):
        lord = DASHA_ORDER[(start_idx + i) % 9]
        span = antar_total_days * DASHA_YEARS[lord] / 120.0
        start = _offset_date(antar_origin, elapsed)
        elapsed += span
        end = _offset_date(antar_origin, elapsed)
        periods.append(DashaPeriod(lord=lord, start=start, end=end, level=3))
    return tuple(periods)


def _build_antar(
    maha_lord: Planet,
    maha_origin: date,
    maha_total_days: float,
) -> tuple[DashaPeriod, ...]:
    start_idx = DASHA_ORDER.index(maha_lord)
    elapsed = 0.0
    periods: list[DashaPeriod] = []
    for i in range(9):
        lord = DASHA_ORDER[(start_idx + i) % 9]
        span = maha_total_days * DASHA_YEARS[lord] / 120.0
        start = _offset_date(maha_origin, elapsed)
        elapsed += span
        end = _offset_date(maha_origin, elapsed)
        sub = _build_pratyantar(lord, start, span)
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
        elapsed_fraction = position_in_nak / NAKSHATRA_SPAN
        balance_fraction = 1.0 - elapsed_fraction

        start_lord = NAKSHATRA_LORDS[nak_index]
        start_idx = DASHA_ORDER.index(start_lord)

        first_full_days = DASHA_YEARS[start_lord] * YEAR_DAYS

        # Balance = fraction remaining * full span, rounded independently.
        # This matches standard Jyotish software (e.g. Parashara's Light).
        # Do NOT use (full_span - elapsed_rounded): that compounds rounding error.
        balance_days = round(balance_fraction * first_full_days)
        elapsed_days = round(elapsed_fraction * first_full_days)

        # First Maha Dasha started before birth; compute its start for display
        first_start = birth_date - timedelta(days=elapsed_days)
        first_end = birth_date + timedelta(days=balance_days)

        # Build all 9 Maha Dashas; start from first_end, accumulate without compounding
        maha_periods: list[DashaPeriod] = []

        # First Maha Dasha (partial — balance only)
        first_antars = _build_antar(start_lord, first_start, first_full_days)
        maha_periods.append(
            DashaPeriod(
                lord=start_lord,
                start=first_start,
                end=first_end,
                level=1,
                sub_periods=first_antars,
            )
        )

        # Remaining 8 Maha Dashas — full spans accumulated from first_end
        cursor = first_end
        elapsed = 0.0
        for i in range(1, 9):
            lord = DASHA_ORDER[(start_idx + i) % 9]
            span = DASHA_YEARS[lord] * YEAR_DAYS
            start = _offset_date(first_end, elapsed)
            elapsed += span
            end = _offset_date(first_end, elapsed)
            antars = _build_antar(lord, start, span)
            maha_periods.append(
                DashaPeriod(lord=lord, start=start, end=end, level=1, sub_periods=antars)
            )
            cursor = end  # noqa: F841

        return DashaTimeline(birth_date=birth_date, maha_dashas=tuple(maha_periods))
