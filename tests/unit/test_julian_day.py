"""Unit tests for Julian Day conversion."""
from __future__ import annotations

from datetime import datetime, timezone

from nakshatra.core.ephemeris.julian_day import julian_day_from_datetime


def test_j2000_epoch(mock_backend: object) -> None:
    """J2000.0 = Jan 1 2000 12:00 UTC → JD 2451545.0 (mocked, but verifies call path)."""
    from tests.conftest import MockEphemerisBackend
    backend = MockEphemerisBackend()
    dt = datetime(2000, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
    jd = julian_day_from_datetime(dt, backend)
    assert jd == 2451545.0  # MockEphemerisBackend always returns this


def test_hour_decimal_computation() -> None:
    """Verify the hour_decimal breakdown is correct by inspecting mock call args."""
    from tests.conftest import MockEphemerisBackend

    calls: list[tuple[int, int, int, float]] = []

    class CapturingBackend(MockEphemerisBackend):
        def julian_day(self, year: int, month: int, day: int, hour_decimal: float) -> float:
            calls.append((year, month, day, hour_decimal))
            return 0.0

    dt = datetime(1889, 11, 14, 18, 8, 38, tzinfo=timezone.utc)
    julian_day_from_datetime(dt, CapturingBackend())

    assert calls == [(1889, 11, 14, 18 + 8 / 60 + 38 / 3600)], calls
