from __future__ import annotations

import swisseph as swe  # type: ignore[import-untyped]


class EphemerisError(Exception):
    """Raised when Swiss Ephemeris returns an error for a calculation."""


class SwissEphemerisBackend:
    """Thin, stateless wrapper around pyswisseph.

    Thread safety: this class itself is stateless. The caller (HoroscopeCalculator)
    must hold _SE_LOCK for the full duration of one horoscope calculation, because
    swe.set_sid_mode() and swe.set_ephe_path() mutate process-global state.
    """

    def set_ephemeris_path(self, path: str) -> None:
        swe.set_ephe_path(path)

    def julian_day(
        self, year: int, month: int, day: int, hour_decimal: float
    ) -> float:
        return swe.julday(year, month, day, hour_decimal, swe.GREG_CAL)

    def planet_position(
        self, planet_se_id: int, jd_ut: float, flags: int
    ) -> tuple[float, float, float]:
        result, ret = swe.calc_ut(jd_ut, planet_se_id, flags)
        # ret is retflags (int >= 0) on success, or an error string on failure.
        # SE may return flags != requested (e.g. MOSEPH fallback) — that is fine.
        if isinstance(ret, str) and ret:
            raise EphemerisError(
                f"swe.calc_ut failed for planet_se_id={planet_se_id}: {ret}"
            )
        # result layout: [longitude, latitude, distance, speed_lon, speed_lat, speed_dist]
        return float(result[0]), float(result[1]), float(result[3])

    def houses(
        self, jd_ut: float, lat: float, lon: float, hsys: bytes
    ) -> tuple[list[float], list[float]]:
        cusps, ascmc = swe.houses(jd_ut, lat, lon, hsys)
        return list(cusps), list(ascmc)

    def ayanamsa_value(self, jd_ut: float, sid_mode: int) -> float:
        swe.set_sid_mode(sid_mode)
        return float(swe.get_ayanamsa_ut(jd_ut))
