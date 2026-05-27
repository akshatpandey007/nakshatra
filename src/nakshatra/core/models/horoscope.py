from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from ..enums.planet import Planet
from ..enums.varga import VargaType
from .birth_data import BirthData
from .house_system import HouseSystem
from .planet_position import PlanetPosition
from .varga_chart import VargaChart


class Horoscope(BaseModel):
    model_config = ConfigDict(frozen=True)

    birth_data: BirthData
    positions: dict[Planet, PlanetPosition]
    houses: HouseSystem
    vargas: dict[VargaType, VargaChart]

    def planet(self, planet: Planet) -> PlanetPosition | None:
        return self.positions.get(planet)

    def varga(self, varga_type: VargaType) -> VargaChart | None:
        return self.vargas.get(varga_type)
