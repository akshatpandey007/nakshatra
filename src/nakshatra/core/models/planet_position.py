from __future__ import annotations

from pydantic import BaseModel, ConfigDict, computed_field

from ..enums.nakshatra import Nakshatra
from ..enums.planet import Planet
from ..enums.sign import Sign

_NAKSHATRA_SPAN: float = 360.0 / 27.0   # ~13.3333°
_PADA_SPAN: float = _NAKSHATRA_SPAN / 4.0  # ~3.3333°


class PlanetPosition(BaseModel):
    model_config = ConfigDict(frozen=True)

    planet: Planet
    longitude: float  # sidereal, 0–360°
    latitude: float   # ecliptic latitude in degrees
    speed: float      # degrees/day; negative = retrograde

    @computed_field  # type: ignore[misc]
    @property
    def sign(self) -> Sign:
        return Sign.from_longitude(self.longitude)

    @computed_field  # type: ignore[misc]
    @property
    def degrees_in_sign(self) -> float:
        return self.longitude % 30.0

    @computed_field  # type: ignore[misc]
    @property
    def is_retrograde(self) -> bool:
        # Rahu/Ketu are always mathematically retrograde; Ascendant has speed=0
        return self.speed < 0.0

    @computed_field  # type: ignore[misc]
    @property
    def nakshatra(self) -> Nakshatra:
        # Use integer truncation — never round
        return Nakshatra(int(self.longitude / _NAKSHATRA_SPAN) % 27)

    @computed_field  # type: ignore[misc]
    @property
    def nakshatra_pada(self) -> int:
        pos_in_nakshatra = self.longitude % _NAKSHATRA_SPAN
        return int(pos_in_nakshatra / _PADA_SPAN) + 1
