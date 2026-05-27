"""Unit tests for Pydantic model validation and computed fields."""
from __future__ import annotations

from datetime import datetime, timezone, timedelta

import pytest
from pydantic import ValidationError

from nakshatra.core.enums.ayanamsa import Ayanamsa
from nakshatra.core.enums.nakshatra import Nakshatra
from nakshatra.core.enums.planet import Planet
from nakshatra.core.enums.sign import Element, Quality, Sign
from nakshatra.core.models.birth_data import BirthData
from nakshatra.core.models.house_system import HouseSystem
from nakshatra.core.models.planet_position import PlanetPosition


class TestBirthData:
    def test_valid(self) -> None:
        bd = BirthData(
            datetime_utc=datetime(2000, 1, 1, tzinfo=timezone.utc),
            latitude=28.6,
            longitude=77.2,
        )
        assert bd.ayanamsa == Ayanamsa.LAHIRI

    def test_naive_datetime_rejected(self) -> None:
        with pytest.raises(ValidationError, match="timezone-aware"):
            BirthData(
                datetime_utc=datetime(2000, 1, 1),  # no tzinfo
                latitude=0.0,
                longitude=0.0,
            )

    def test_non_utc_datetime_rejected(self) -> None:
        ist = timezone(timedelta(hours=5, minutes=30))
        with pytest.raises(ValidationError, match="zero UTC offset"):
            BirthData(
                datetime_utc=datetime(2000, 1, 1, tzinfo=ist),
                latitude=0.0,
                longitude=0.0,
            )

    def test_latitude_out_of_range(self) -> None:
        with pytest.raises(ValidationError):
            BirthData(
                datetime_utc=datetime(2000, 1, 1, tzinfo=timezone.utc),
                latitude=91.0,
                longitude=0.0,
            )

    def test_longitude_out_of_range(self) -> None:
        with pytest.raises(ValidationError):
            BirthData(
                datetime_utc=datetime(2000, 1, 1, tzinfo=timezone.utc),
                latitude=0.0,
                longitude=181.0,
            )

    def test_immutable(self) -> None:
        bd = BirthData(
            datetime_utc=datetime(2000, 1, 1, tzinfo=timezone.utc),
            latitude=0.0,
            longitude=0.0,
        )
        with pytest.raises(ValidationError):
            bd.latitude = 10.0  # type: ignore[misc]


class TestPlanetPosition:
    @pytest.mark.parametrize("longitude,expected_sign", [
        (0.0, Sign.ARIES),
        (15.0, Sign.ARIES),
        (29.99, Sign.ARIES),
        (30.0, Sign.TAURUS),
        (59.99, Sign.TAURUS),
        (90.0, Sign.CANCER),
        (180.0, Sign.LIBRA),
        (270.0, Sign.CAPRICORN),
        (359.99, Sign.PISCES),
    ])
    def test_sign_from_longitude(self, longitude: float, expected_sign: Sign) -> None:
        pos = PlanetPosition(planet=Planet.SUN, longitude=longitude, latitude=0.0, speed=1.0)
        assert pos.sign == expected_sign

    @pytest.mark.parametrize("longitude,expected_nak", [
        (0.0, Nakshatra.ASHWINI),           # 0 / 13.333 = 0
        (13.33, Nakshatra.ASHWINI),         # still 0
        (13.34, Nakshatra.BHARANI),         # 13.34 / 13.333 = 1
        (26.67, Nakshatra.KRITTIKA),        # 2
        (359.0, Nakshatra.REVATI),          # 359 / 13.333 = 26
    ])
    def test_nakshatra(self, longitude: float, expected_nak: Nakshatra) -> None:
        pos = PlanetPosition(planet=Planet.MOON, longitude=longitude, latitude=0.0, speed=13.0)
        assert pos.nakshatra == expected_nak

    def test_pada(self) -> None:
        span = 360.0 / 27.0  # ~13.333°
        pada_span = span / 4.0
        pos = PlanetPosition(planet=Planet.MOON, longitude=pada_span * 1.5, latitude=0.0, speed=13.0)
        assert pos.nakshatra_pada == 2

    def test_retrograde(self) -> None:
        direct = PlanetPosition(planet=Planet.MARS, longitude=90.0, latitude=0.0, speed=0.5)
        retro = PlanetPosition(planet=Planet.MARS, longitude=90.0, latitude=0.0, speed=-0.1)
        assert not direct.is_retrograde
        assert retro.is_retrograde

    def test_degrees_in_sign(self) -> None:
        pos = PlanetPosition(planet=Planet.SUN, longitude=45.75, latitude=0.0, speed=1.0)
        assert abs(pos.degrees_in_sign - 15.75) < 1e-9


class TestSignProperties:
    @pytest.mark.parametrize("sign,expected_element", [
        (Sign.ARIES, Element.FIRE),
        (Sign.TAURUS, Element.EARTH),
        (Sign.GEMINI, Element.AIR),
        (Sign.CANCER, Element.WATER),
        (Sign.LEO, Element.FIRE),
        (Sign.PISCES, Element.WATER),
    ])
    def test_element(self, sign: Sign, expected_element: Element) -> None:
        assert sign.element == expected_element

    @pytest.mark.parametrize("sign,expected_quality", [
        (Sign.ARIES, Quality.MOVABLE),
        (Sign.TAURUS, Quality.FIXED),
        (Sign.GEMINI, Quality.DUAL),
        (Sign.CANCER, Quality.MOVABLE),
        (Sign.CAPRICORN, Quality.MOVABLE),
        (Sign.AQUARIUS, Quality.FIXED),
        (Sign.PISCES, Quality.DUAL),
    ])
    def test_quality(self, sign: Sign, expected_quality: Quality) -> None:
        assert sign.quality == expected_quality

    @pytest.mark.parametrize("sign,expected_odd", [
        (Sign.ARIES, True),
        (Sign.TAURUS, False),
        (Sign.LEO, True),
        (Sign.VIRGO, False),
    ])
    def test_is_odd(self, sign: Sign, expected_odd: bool) -> None:
        assert sign.is_odd == expected_odd


class TestHouseSystem:
    def test_asc_sign(self) -> None:
        hs = HouseSystem(asc_longitude=45.0)
        assert hs.asc_sign == Sign.TAURUS

    def test_whole_sign_houses(self) -> None:
        hs = HouseSystem(asc_longitude=45.0)  # Taurus ascendant
        assert hs.house_sign(1) == Sign.TAURUS
        assert hs.house_sign(2) == Sign.GEMINI
        assert hs.house_sign(7) == Sign.SCORPIO
        assert hs.house_sign(12) == Sign.ARIES

    def test_house_number_out_of_range(self) -> None:
        hs = HouseSystem(asc_longitude=0.0)
        with pytest.raises(ValueError):
            hs.house_sign(0)
        with pytest.raises(ValueError):
            hs.house_sign(13)
