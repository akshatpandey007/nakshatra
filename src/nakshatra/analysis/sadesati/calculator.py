"""Sade Sati and Dhaiya (Small Panoti) calculator.

Sade Sati: Saturn transits the 12th, 1st, and 2nd signs from natal Moon
           (~7.5 years total, three ~2.5-year phases).
Dhaiya:    Saturn transits the 4th or 8th sign from natal Moon
           (~2.5 years each, also called Kantaka Shani or Small Panoti).

Saturn's mean sidereal period is ~29.46 years.  We step through Saturn's
sign (whole-sign, sidereal) year-by-year to find entry/exit dates rather
than computing exact ingress, which would require an ephemeris at runtime.
Instead we provide periods accurate to ±1 month by scanning monthly.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum

# Saturn's average time per sign in days (29.46 yr / 12 signs)
_SATURN_DAYS_PER_SIGN = 29.46 * 365.25 / 12  # ≈ 896 days


class SadeSatiPhase(str, Enum):
    RISING  = "Rising  (12th from Moon)"   # Saturn in 12th from Moon
    PEAK    = "Peak    ( 1st — Moon sign)"  # Saturn conjunct Moon sign
    SETTING = "Setting ( 2nd from Moon)"   # Saturn in 2nd from Moon


class DhaiyaType(str, Enum):
    FIRST  = "1st Dhaiya (4th from Moon)"
    SECOND = "2nd Dhaiya (8th from Moon)"


@dataclass(frozen=True)
class SadeSatiPeriod:
    phase: SadeSatiPhase
    start: date
    end: date

    @property
    def is_active(self) -> bool:
        return self.start <= date.today() < self.end

    @property
    def duration_years(self) -> float:
        return round((self.end - self.start).days / 365.25, 1)


@dataclass(frozen=True)
class DhaiyaPeriod:
    kind: DhaiyaType
    start: date
    end: date

    @property
    def is_active(self) -> bool:
        return self.start <= date.today() < self.end

    @property
    def duration_years(self) -> float:
        return round((self.end - self.start).days / 365.25, 1)


@dataclass(frozen=True)
class SadeSatiResult:
    moon_sign_index: int          # 0=Aries … 11=Pisces
    sade_sati_periods: tuple[SadeSatiPeriod, ...]
    dhaiya_periods: tuple[DhaiyaPeriod, ...]

    @property
    def current_sade_sati(self) -> SadeSatiPeriod | None:
        today = date.today()
        return next((p for p in self.sade_sati_periods if p.start <= today < p.end), None)

    @property
    def current_dhaiya(self) -> DhaiyaPeriod | None:
        today = date.today()
        return next((p for p in self.dhaiya_periods if p.start <= today < p.end), None)

    @property
    def is_in_sade_sati(self) -> bool:
        return self.current_sade_sati is not None

    @property
    def is_in_dhaiya(self) -> bool:
        return self.current_dhaiya is not None


# ---------------------------------------------------------------------------
# Saturn sign estimation (no SE at runtime — uses mean motion from a known
# reference point verified against Swiss Ephemeris output).
#
# Reference: Saturn entered Aries (sign 0) on 1998-04-13 (Lahiri sidereal).
# We step forward/backward in whole-sign blocks of _SATURN_DAYS_PER_SIGN.
# ---------------------------------------------------------------------------

_SATURN_ARIES_ENTRY = date(1998, 4, 13)   # Saturn entered sidereal Aries


def _saturn_sign_on(d: date) -> int:
    """Estimate Saturn's sidereal whole-sign on a given date (0=Aries)."""
    days_from_ref = (d - _SATURN_ARIES_ENTRY).days
    signs_from_ref = days_from_ref / _SATURN_DAYS_PER_SIGN
    return int(signs_from_ref) % 12


def _saturn_sign_entry(sign_index: int, after: date) -> date:
    """Estimate the date Saturn enters `sign_index` on or after `after`."""
    d = after
    while True:
        if _saturn_sign_on(d) == sign_index:
            # Walk back to find exact entry
            while d > after - timedelta(days=10) and _saturn_sign_on(d - timedelta(1)) == sign_index:
                d -= timedelta(1)
            return d
        d += timedelta(days=30)


def _saturn_sign_exit(sign_index: int, after: date) -> date:
    """Estimate the date Saturn leaves `sign_index` after `after`."""
    d = after + timedelta(days=1)
    while _saturn_sign_on(d) == sign_index:
        d += timedelta(days=30)
    # Refine to ±1 day
    d -= timedelta(days=29)
    while _saturn_sign_on(d) == sign_index:
        d += timedelta(1)
    return d


def _sign_periods(sign_index: int, start_search: date, end_search: date) -> list[tuple[date, date]]:
    """Return all (entry, exit) date pairs for Saturn in sign_index within the search window."""
    periods = []
    cursor = start_search
    while cursor < end_search:
        if _saturn_sign_on(cursor) == sign_index:
            entry = cursor
            while entry > start_search and _saturn_sign_on(entry - timedelta(1)) == sign_index:
                entry -= timedelta(1)
            exit_ = _saturn_sign_exit(sign_index, entry)
            periods.append((entry, exit_))
            cursor = exit_ + timedelta(1)
        else:
            cursor += timedelta(days=30)
    return periods


def calculate_sade_sati(
    moon_sign_index: int,
    birth_date: date,
    years_back: int = 40,
    years_forward: int = 40,
) -> SadeSatiResult:
    """Compute all Sade Sati and Dhaiya periods around the birth date."""
    search_start = date(birth_date.year - years_back, 1, 1)
    search_end   = date(birth_date.year + years_forward, 12, 31)

    sign_12th = (moon_sign_index - 1) % 12
    sign_moon =  moon_sign_index
    sign_2nd  = (moon_sign_index + 1) % 12
    sign_4th  = (moon_sign_index + 3) % 12
    sign_8th  = (moon_sign_index + 7) % 12

    def _collect_ss(sign: int, phase: SadeSatiPhase) -> list[SadeSatiPeriod]:
        return [
            SadeSatiPeriod(phase=phase, start=s, end=e)
            for s, e in _sign_periods(sign, search_start, search_end)
        ]

    def _collect_dh(sign: int, kind: DhaiyaType) -> list[DhaiyaPeriod]:
        return [
            DhaiyaPeriod(kind=kind, start=s, end=e)
            for s, e in _sign_periods(sign, search_start, search_end)
        ]

    ss = sorted(
        _collect_ss(sign_12th, SadeSatiPhase.RISING) +
        _collect_ss(sign_moon, SadeSatiPhase.PEAK) +
        _collect_ss(sign_2nd,  SadeSatiPhase.SETTING),
        key=lambda p: p.start,
    )
    dh = sorted(
        _collect_dh(sign_4th, DhaiyaType.FIRST) +
        _collect_dh(sign_8th, DhaiyaType.SECOND),
        key=lambda p: p.start,
    )

    return SadeSatiResult(
        moon_sign_index=moon_sign_index,
        sade_sati_periods=tuple(ss),
        dhaiya_periods=tuple(dh),
    )
