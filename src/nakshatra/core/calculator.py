from __future__ import annotations

import threading

from .ayanamsa.implementations import get_provider
from .charts.calculator import VargaChartCalculator
from .enums.planet import Planet
from .enums.varga import VargaType
from .ephemeris.backend import EphemerisBackend
from .ephemeris.julian_day import julian_day_from_datetime
from .ephemeris.swiss_ephemeris import SwissEphemerisBackend
from .models.birth_data import BirthData
from .models.horoscope import Horoscope
from .models.planet_position import PlanetPosition
from .positions.houses import HouseCalculator
from .positions.planetary import PlanetaryPositionCalculator

# Process-global lock: pyswisseph mutates global state in swe.set_sid_mode()
# and swe.set_ephe_path(). Hold this lock for the full duration of one calculation.
_SE_LOCK = threading.Lock()


class HoroscopeCalculator:
    """Public facade for computing a complete Vedic horoscope.

    Usage::

        from nakshatra.core import BirthData, HoroscopeCalculator
        from datetime import datetime, timezone

        birth = BirthData(
            datetime_utc=datetime(1985, 6, 15, 8, 30, tzinfo=timezone.utc),
            latitude=28.6139,
            longitude=77.2090,
        )
        calc = HoroscopeCalculator()
        horoscope = calc.calculate(birth)
        print(horoscope.houses.asc_sign)
        print(horoscope.varga(VargaType.D9).sign_of(Planet.MOON))
    """

    def __init__(self, backend: EphemerisBackend | None = None) -> None:
        self._backend: EphemerisBackend = backend or SwissEphemerisBackend()

    def calculate(self, birth_data: BirthData) -> Horoscope:
        """Compute a full horoscope: D1–D60 positions for all 9 grahas + Lagna."""
        with _SE_LOCK:
            if birth_data.ephemeris_path:
                self._backend.set_ephemeris_path(birth_data.ephemeris_path)

            jd_ut = julian_day_from_datetime(birth_data.datetime_utc, self._backend)
            ayanamsa_provider = get_provider(birth_data.ayanamsa)

            # Planetary sidereal positions (9 grahas)
            planet_calc = PlanetaryPositionCalculator(
                self._backend, ayanamsa_provider, use_mean_node=birth_data.use_mean_node
            )
            positions = planet_calc.calculate(jd_ut)

            # Sidereal Ascendant (whole-sign house system)
            house_calc = HouseCalculator(self._backend, ayanamsa_provider)
            houses = house_calc.calculate(
                jd_ut, birth_data.latitude, birth_data.longitude
            )

            # Add Ascendant as a position entry so it appears in all varga charts
            positions[Planet.ASCENDANT] = PlanetPosition(
                planet=Planet.ASCENDANT,
                longitude=houses.asc_longitude,
                latitude=0.0,
                speed=0.0,
            )

            # Compute all 16 divisional charts
            varga_calc = VargaChartCalculator()
            vargas = {
                varga_type: varga_calc.calculate(positions, varga_type)
                for varga_type in VargaType
            }

        return Horoscope(
            birth_data=birth_data,
            positions=positions,
            houses=houses,
            vargas=vargas,
        )
