from __future__ import annotations

from typing import Protocol

from ..enums.ayanamsa import Ayanamsa
from ..ephemeris.backend import EphemerisBackend


class AyanamsaProvider(Protocol):
    """Protocol for ayanamsa correction providers.

    Each implementation wraps one SE_SIDM_* mode and delegates the
    actual calculation to the EphemerisBackend.
    """

    @property
    def ayanamsa(self) -> Ayanamsa:
        """The ayanamsa system this provider implements."""
        ...

    def se_mode_id(self) -> int:
        """The SE_SIDM_* integer constant for swe.set_sid_mode()."""
        ...

    def correction(self, backend: EphemerisBackend, jd_ut: float) -> float:
        """Return the ayanamsa value in degrees for the given Julian Day.

        Subtract this value from a tropical longitude to obtain a sidereal longitude.
        """
        ...
