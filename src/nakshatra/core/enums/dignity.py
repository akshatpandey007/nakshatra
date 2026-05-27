from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .planet import Planet
    from .sign import Sign


class Dignity(Enum):
    EXALTED = "Exal"        # Uccha
    MOOLATRIKONA = "MT"     # Moolatrikona
    OWN = "Own"             # Swakshetra
    DEBILITATED = "Deb"     # Neecha


# Exaltation sign index for each planet
_EXALTATION: dict[int, int] = {
    0:  0,   # Sun   → Aries
    1:  1,   # Moon  → Taurus
    4:  9,   # Mars  → Capricorn
    2:  5,   # Mercury → Virgo
    5:  3,   # Jupiter → Cancer
    3:  11,  # Venus → Pisces
    6:  6,   # Saturn → Libra
}

# Debilitation = opposite of exaltation
_DEBILITATION: dict[int, int] = {
    k: (v + 6) % 12 for k, v in _EXALTATION.items()
}

# Own signs (planet_se_id → set of sign indices)
_OWN: dict[int, set[int]] = {
    0:  {4},        # Sun   → Leo
    1:  {3},        # Moon  → Cancer
    4:  {0, 7},     # Mars  → Aries, Scorpio
    2:  {2, 5},     # Mercury → Gemini, Virgo
    5:  {8, 11},    # Jupiter → Sagittarius, Pisces
    3:  {1, 6},     # Venus → Taurus, Libra
    6:  {9, 10},    # Saturn → Capricorn, Aquarius
}

# Moolatrikona: (sign_index, from_deg, to_deg) — inclusive
_MOOLATRIKONA: dict[int, tuple[int, float, float]] = {
    0:  (4,  0.0, 20.0),   # Sun   → Leo 0–20°
    1:  (1,  4.0, 20.0),   # Moon  → Taurus 4–20°
    4:  (0,  0.0, 12.0),   # Mars  → Aries 0–12°
    2:  (5, 16.0, 20.0),   # Mercury → Virgo 16–20°
    5:  (8,  0.0, 10.0),   # Jupiter → Sagittarius 0–10°
    3:  (6,  0.0, 15.0),   # Venus → Libra 0–15°
    6:  (10, 0.0, 20.0),   # Saturn → Aquarius 0–20°
}


def get_dignity_from_sign(planet_se_id: int, sign_index: int) -> Dignity | None:
    """Return dignity for a planet in a divisional chart where only sign is known.

    Moolatrikona is checked by sign only (degree range is not available in vargas).
    Priority: Exalted > Moolatrikona > Own > Debilitated.
    """
    if planet_se_id not in _EXALTATION:
        return None
    if sign_index == _EXALTATION[planet_se_id]:
        return Dignity.EXALTED
    mt = _MOOLATRIKONA.get(planet_se_id)
    if mt and sign_index == mt[0]:
        return Dignity.MOOLATRIKONA
    if sign_index in _OWN.get(planet_se_id, set()):
        return Dignity.OWN
    if sign_index == _DEBILITATION[planet_se_id]:
        return Dignity.DEBILITATED
    return None


def get_dignity(planet_se_id: int, longitude: float) -> Dignity | None:
    """Return the strongest dignity for a planet at the given sidereal longitude.

    Priority: Exalted > Moolatrikona > Own > Debilitated.
    Returns None if none of the above apply.
    Rahu/Ketu (se_id 11, -1) are not evaluated.
    """
    if planet_se_id not in _EXALTATION:
        return None

    sign_index = int(longitude / 30) % 12
    deg_in_sign = longitude % 30.0

    if sign_index == _EXALTATION[planet_se_id]:
        return Dignity.EXALTED

    mt = _MOOLATRIKONA.get(planet_se_id)
    if mt and sign_index == mt[0] and mt[1] <= deg_in_sign < mt[2]:
        return Dignity.MOOLATRIKONA

    if sign_index in _OWN.get(planet_se_id, set()):
        return Dignity.OWN

    if sign_index == _DEBILITATION[planet_se_id]:
        return Dignity.DEBILITATED

    return None
