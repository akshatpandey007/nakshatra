from __future__ import annotations

from ..enums.planet import Planet
from ..enums.sign import Sign
from ..enums.varga import VargaType
from ..models.planet_position import PlanetPosition
from ..models.varga_chart import VargaChart, VargaPlanetPosition
from .algorithms.hora import HoraAlgorithm
from .algorithms.identity import IdentityAlgorithm
from .algorithms.trimshamsa import TrimshamsaAlgorithm
from .algorithms.uniform import UniformSequentialAlgorithm
from .registry import VargaRegistry
from .varga_rule import AlgorithmType

_ALGORITHMS: dict[AlgorithmType, IdentityAlgorithm | UniformSequentialAlgorithm | HoraAlgorithm | TrimshamsaAlgorithm] = {
    AlgorithmType.IDENTITY: IdentityAlgorithm(),
    AlgorithmType.UNIFORM: UniformSequentialAlgorithm(),
    AlgorithmType.HORA: HoraAlgorithm(),
    AlgorithmType.TRIMSHAMSA: TrimshamsaAlgorithm(),
}


class VargaChartCalculator:
    """Computes a single divisional chart given a set of sidereal positions."""

    def calculate(
        self,
        positions: dict[Planet, PlanetPosition],
        varga_type: VargaType,
    ) -> VargaChart:
        rule = VargaRegistry.get(varga_type)
        algorithm = _ALGORITHMS[rule.algorithm_type]

        varga_positions: dict[Planet, VargaPlanetPosition] = {
            planet: VargaPlanetPosition(
                planet=planet,
                sign=Sign(algorithm.compute(pos.longitude, rule)),
            )
            for planet, pos in positions.items()
        }

        return VargaChart(varga_type=varga_type, positions=varga_positions)
