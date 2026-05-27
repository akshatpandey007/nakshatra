from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from ..enums.planet import Planet
from ..enums.sign import Sign
from ..enums.varga import VargaType


class VargaPlanetPosition(BaseModel):
    model_config = ConfigDict(frozen=True)

    planet: Planet
    sign: Sign


class VargaChart(BaseModel):
    model_config = ConfigDict(frozen=True)

    varga_type: VargaType
    positions: dict[Planet, VargaPlanetPosition]

    def get(self, planet: Planet) -> VargaPlanetPosition | None:
        return self.positions.get(planet)

    def sign_of(self, planet: Planet) -> Sign | None:
        pos = self.positions.get(planet)
        return pos.sign if pos else None
