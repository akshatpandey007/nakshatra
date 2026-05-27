"""Natural (Naisargika) planetary friendships from BPHS."""
from __future__ import annotations

from nakshatra.core.enums.planet import Planet

# fmt: off
# Natural friends, enemies, and neutrals for each of the 7 grahas.
# Rahu/Ketu are excluded — their natural maitri is not standardised in BPHS.
NATURAL_FRIENDS: dict[Planet, frozenset[Planet]] = {
    Planet.SUN:     frozenset({Planet.MOON, Planet.MARS, Planet.JUPITER}),
    Planet.MOON:    frozenset({Planet.SUN, Planet.MERCURY}),
    Planet.MARS:    frozenset({Planet.SUN, Planet.MOON, Planet.JUPITER}),
    Planet.MERCURY: frozenset({Planet.SUN, Planet.VENUS}),
    Planet.JUPITER: frozenset({Planet.SUN, Planet.MOON, Planet.MARS}),
    Planet.VENUS:   frozenset({Planet.MERCURY, Planet.SATURN}),
    Planet.SATURN:  frozenset({Planet.MERCURY, Planet.VENUS}),
}

NATURAL_ENEMIES: dict[Planet, frozenset[Planet]] = {
    Planet.SUN:     frozenset({Planet.VENUS, Planet.SATURN}),
    Planet.MOON:    frozenset(),
    Planet.MARS:    frozenset({Planet.MERCURY}),
    Planet.MERCURY: frozenset({Planet.MOON}),
    Planet.JUPITER: frozenset({Planet.MERCURY, Planet.VENUS}),
    Planet.VENUS:   frozenset({Planet.SUN, Planet.MOON}),
    Planet.SATURN:  frozenset({Planet.SUN, Planet.MOON, Planet.MARS}),
}
# fmt: on

# Temporary friendship houses (2,3,4,10,11,12 from the planet = friend)
TEMP_FRIEND_HOUSES: frozenset[int] = frozenset({2, 3, 4, 10, 11, 12})
