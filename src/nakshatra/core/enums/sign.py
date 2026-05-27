from __future__ import annotations

from enum import IntEnum


class Element(IntEnum):
    FIRE = 0
    EARTH = 1
    AIR = 2
    WATER = 3


class Quality(IntEnum):
    MOVABLE = 0   # Chara
    FIXED = 1     # Sthira
    DUAL = 2      # Dwiswabhava


class Sign(IntEnum):
    ARIES = 0
    TAURUS = 1
    GEMINI = 2
    CANCER = 3
    LEO = 4
    VIRGO = 5
    LIBRA = 6
    SCORPIO = 7
    SAGITTARIUS = 8
    CAPRICORN = 9
    AQUARIUS = 10
    PISCES = 11

    @property
    def element(self) -> Element:
        # Aries=Fire, Taurus=Earth, Gemini=Air, Cancer=Water, Leo=Fire, ...
        return Element(self.value % 4)

    @property
    def quality(self) -> Quality:
        # Aries=Movable, Taurus=Fixed, Gemini=Dual, Cancer=Movable, ...
        return Quality(self.value % 3)

    @property
    def is_odd(self) -> bool:
        # Odd (Vishama) signs in Jyotish: Aries, Gemini, Leo, Libra, Sagittarius, Aquarius
        # These have even indices (0, 2, 4, 6, 8, 10) in our 0-based enum
        return self.value % 2 == 0

    @classmethod
    def from_longitude(cls, longitude: float) -> Sign:
        return cls(int(longitude / 30) % 12)
