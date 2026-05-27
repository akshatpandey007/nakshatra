from __future__ import annotations

from datetime import datetime, timezone

from .backend import EphemerisBackend


def julian_day_from_datetime(dt: datetime, backend: EphemerisBackend) -> float:
    """Convert a UTC-aware datetime to a Julian Day number (UT).

    The datetime must already be UTC (zero UTC offset). Use zoneinfo or
    pytz to convert local birth times before calling this function.
    """
    utc_dt = dt.astimezone(timezone.utc)
    hour_decimal = (
        utc_dt.hour
        + utc_dt.minute / 60.0
        + utc_dt.second / 3600.0
        + utc_dt.microsecond / 3_600_000_000.0
    )
    return backend.julian_day(utc_dt.year, utc_dt.month, utc_dt.day, hour_decimal)
