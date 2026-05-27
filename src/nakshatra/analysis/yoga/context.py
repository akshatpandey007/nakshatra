"""ChartContext — precomputed lookups for the yoga engine."""
from __future__ import annotations

from nakshatra.core.enums.planet import Planet
from nakshatra.core.models.horoscope import Horoscope
from nakshatra.core.enums.varga import VargaType

from .constants import (
    SIGN_LORDS, EXALTATION, DEBILITATION, OWN_SIGNS, MOOLATRIKONA,
    NATURAL_FRIENDS, NATURAL_ENEMIES, NATURAL_BENEFICS, NATURAL_MALEFICS,
    ASPECT_HOUSES, COMBUST_ORBS, HOUSE_TYPES, SIGN_TYPES, SEVEN_GRAHAS,
)


def _dignity_str(planet: Planet, sign: int) -> str:
    """Full dignity string including friendly/neutral/enemy."""
    if sign == EXALTATION.get(planet):
        return "exalted"
    if sign == MOOLATRIKONA.get(planet):
        return "moolatrikona"
    if sign in OWN_SIGNS.get(planet, frozenset()):
        return "own"
    if sign == DEBILITATION.get(planet):
        return "debilitated"
    sign_lord = SIGN_LORDS[sign]
    if sign_lord == planet:
        return "own"
    if sign_lord in NATURAL_FRIENDS.get(planet, frozenset()):
        return "friendly"
    if sign_lord in NATURAL_ENEMIES.get(planet, frozenset()):
        return "enemy"
    return "neutral"


class ChartContext:
    def __init__(self, horoscope: Horoscope) -> None:
        self.horoscope   = horoscope
        self.positions   = horoscope.positions
        self.lagna_sign  = horoscope.houses.asc_sign.value

        # sign index for each planet present
        self._sign: dict[Planet, int] = {
            p: int(pos.longitude / 30) % 12
            for p, pos in self.positions.items()
        }
        # house (1-12 from Lagna) for each planet
        self._house: dict[Planet, int] = {
            p: (s - self.lagna_sign) % 12 + 1
            for p, s in self._sign.items()
        }
        # house → list of planets
        self._house_planets: dict[int, list[Planet]] = {h: [] for h in range(1, 13)}
        for p, h in self._house.items():
            self._house_planets[h].append(p)
        # sign → list of planets
        self._sign_planets: dict[int, list[Planet]] = {s: [] for s in range(12)}
        for p, s in self._sign.items():
            self._sign_planets[s].append(p)

        # D9 chart (may be None if not computed)
        self._d9 = horoscope.varga(VargaType.D9)

    # ── basic lookups ─────────────────────────────────────────────────────────

    def sign_of(self, planet: Planet) -> int | None:
        return self._sign.get(planet)

    def house_of(self, planet: Planet) -> int | None:
        return self._house.get(planet)

    def planets_in_house(self, house: int) -> list[Planet]:
        return self._house_planets.get(house, [])

    def planets_in_sign(self, sign: int) -> list[Planet]:
        return self._sign_planets.get(sign, [])

    def house_lord(self, house: int) -> Planet:
        sign = (self.lagna_sign + house - 1) % 12
        return SIGN_LORDS[sign]

    # ── dignity ───────────────────────────────────────────────────────────────

    def dignity(self, planet: Planet) -> str | None:
        s = self._sign.get(planet)
        if s is None:
            return None
        return _dignity_str(planet, s)

    def navamsa_dignity(self, planet: Planet) -> str | None:
        if self._d9 is None:
            return None
        sign_enum = self._d9.sign_of(planet)
        if sign_enum is None:
            return None
        return _dignity_str(planet, sign_enum.value)

    # ── aspects ───────────────────────────────────────────────────────────────

    def aspects(self, src: Planet, tgt: Planet) -> bool:
        """True if src casts a Parashari aspect onto tgt's sign."""
        ss = self._sign.get(src)
        ts = self._sign.get(tgt)
        if ss is None or ts is None:
            return False
        h = (ts - ss) % 12 + 1
        return h in ASPECT_HOUSES.get(src, frozenset())

    def aspects_house(self, planet: Planet, house: int) -> bool:
        """True if planet aspects the given house number from Lagna."""
        ps = self._sign.get(planet)
        if ps is None:
            return False
        target_sign = (self.lagna_sign + house - 1) % 12
        h = (target_sign - ps) % 12 + 1
        return h in ASPECT_HOUSES.get(planet, frozenset())

    def mutual_aspect(self, a: Planet, b: Planet) -> bool:
        return self.aspects(a, b) and self.aspects(b, a)

    # ── special checks ────────────────────────────────────────────────────────

    def is_combust(self, planet: Planet) -> bool:
        orb = COMBUST_ORBS.get(planet)
        if orb is None:
            return False
        sun = self.positions.get(Planet.SUN)
        p   = self.positions.get(planet)
        if sun is None or p is None:
            return False
        diff = abs((p.longitude - sun.longitude + 180) % 360 - 180)
        return diff < orb

    def is_papa_kartari(self, planet: Planet) -> bool:
        s = self._sign.get(planet)
        if s is None:
            return False
        prev_sign = (s - 1) % 12
        next_sign = (s + 1) % 12
        prev_has_malefic = any(p in NATURAL_MALEFICS for p in self._sign_planets.get(prev_sign, []))
        next_has_malefic = any(p in NATURAL_MALEFICS for p in self._sign_planets.get(next_sign, []))
        return prev_has_malefic and next_has_malefic

    def is_shubha_kartari(self, planet: Planet) -> bool:
        s = self._sign.get(planet)
        if s is None:
            return False
        prev_sign = (s - 1) % 12
        next_sign = (s + 1) % 12
        prev_has_benefic = any(p in NATURAL_BENEFICS for p in self._sign_planets.get(prev_sign, []))
        next_has_benefic = any(p in NATURAL_BENEFICS for p in self._sign_planets.get(next_sign, []))
        return prev_has_benefic and next_has_benefic

    def house_from(self, ref_planet: Planet, house_n: int) -> int:
        """Sign index of house_n counted from ref_planet's sign."""
        s = self._sign.get(ref_planet)
        if s is None:
            return -1
        return (s + house_n - 1) % 12

    def is_related(self, a: Planet, b: Planet) -> bool:
        """Sambandha: conjunction OR mutual aspect OR parivartana."""
        if a == b:
            return True
        sa = self._sign.get(a)
        sb = self._sign.get(b)
        if sa is None or sb is None:
            return False
        # Conjunction
        if sa == sb:
            return True
        # Mutual aspect
        if self.mutual_aspect(a, b):
            return True
        # Parivartana (sign exchange)
        a_lord_sign = None
        for sign, lord in enumerate(SIGN_LORDS):
            if lord == a and sign == sb:
                a_lord_sign = sign
        b_lord_sign = None
        for sign, lord in enumerate(SIGN_LORDS):
            if lord == b and sign == sa:
                b_lord_sign = sign
        if a_lord_sign is not None and b_lord_sign is not None:
            return True
        # Simpler parivartana check: a is in b's own sign AND b is in a's own sign
        if sb in OWN_SIGNS.get(a, frozenset()) and sa in OWN_SIGNS.get(b, frozenset()):
            return True
        return False

    def is_kala_sarpa(self) -> bool:
        rahu = self._sign.get(Planet.RAHU)
        if rahu is None:
            return False
        others = [self._sign.get(p) for p in SEVEN_GRAHAS if p != Planet.RAHU]
        if any(s is None for s in others):
            return False
        # All planets between Rahu and Rahu+180 (going zodiacally)
        def between_rahu(s: int) -> bool:
            return (s - rahu) % 12 < 6
        return all(between_rahu(s) for s in others) or all(not between_rahu(s) for s in others)

    def debilitated_planets(self) -> list[Planet]:
        return [p for p in SEVEN_GRAHAS if self._sign.get(p) == DEBILITATION.get(p)]

    def is_benefic_planet(self, planet: Planet) -> bool:
        return planet in NATURAL_BENEFICS

    def is_malefic_planet(self, planet: Planet) -> bool:
        return planet in NATURAL_MALEFICS
