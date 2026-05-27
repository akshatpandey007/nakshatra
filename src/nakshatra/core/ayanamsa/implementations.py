from __future__ import annotations

from ..enums.ayanamsa import Ayanamsa
from ..ephemeris.backend import EphemerisBackend


class LahiriProvider:
    @property
    def ayanamsa(self) -> Ayanamsa:
        return Ayanamsa.LAHIRI

    def se_mode_id(self) -> int:
        return int(Ayanamsa.LAHIRI)

    def correction(self, backend: EphemerisBackend, jd_ut: float) -> float:
        return backend.ayanamsa_value(jd_ut, self.se_mode_id())


class RamanProvider:
    @property
    def ayanamsa(self) -> Ayanamsa:
        return Ayanamsa.RAMAN

    def se_mode_id(self) -> int:
        return int(Ayanamsa.RAMAN)

    def correction(self, backend: EphemerisBackend, jd_ut: float) -> float:
        return backend.ayanamsa_value(jd_ut, self.se_mode_id())


class KrishnamurtiProvider:
    @property
    def ayanamsa(self) -> Ayanamsa:
        return Ayanamsa.KRISHNAMURTI

    def se_mode_id(self) -> int:
        return int(Ayanamsa.KRISHNAMURTI)

    def correction(self, backend: EphemerisBackend, jd_ut: float) -> float:
        return backend.ayanamsa_value(jd_ut, self.se_mode_id())


class YukteshwarProvider:
    @property
    def ayanamsa(self) -> Ayanamsa:
        return Ayanamsa.YUKTESHWAR

    def se_mode_id(self) -> int:
        return int(Ayanamsa.YUKTESHWAR)

    def correction(self, backend: EphemerisBackend, jd_ut: float) -> float:
        return backend.ayanamsa_value(jd_ut, self.se_mode_id())


_PROVIDERS: dict[Ayanamsa, object] = {
    Ayanamsa.LAHIRI: LahiriProvider(),
    Ayanamsa.RAMAN: RamanProvider(),
    Ayanamsa.KRISHNAMURTI: KrishnamurtiProvider(),
    Ayanamsa.YUKTESHWAR: YukteshwarProvider(),
}


def get_provider(ayanamsa: Ayanamsa) -> LahiriProvider | RamanProvider | KrishnamurtiProvider | YukteshwarProvider:
    provider = _PROVIDERS.get(ayanamsa)
    if provider is None:
        raise ValueError(f"No provider registered for ayanamsa: {ayanamsa}")
    return provider  # type: ignore[return-value]
