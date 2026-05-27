from enum import IntEnum


class Planet(IntEnum):
    SUN = 0
    MOON = 1
    MERCURY = 2
    VENUS = 3
    MARS = 4
    JUPITER = 5
    SATURN = 6
    # SE TRUE_NODE = 11; using same value so _SE_PLANET_IDS mapping is trivial
    RAHU = 11
    # Sentinels: not passed to Swiss Ephemeris directly
    KETU = -1       # derived: (Rahu + 180) % 360
    ASCENDANT = -2  # derived: from swe.houses() ASCMC[0]
