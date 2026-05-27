from __future__ import annotations

from pydantic import BaseModel, ConfigDict, computed_field

from ..enums.sign import Sign


class HouseSystem(BaseModel):
    model_config = ConfigDict(frozen=True)

    asc_longitude: float  # sidereal longitude of Ascendant, 0–360°

    @computed_field  # type: ignore[misc]
    @property
    def asc_sign(self) -> Sign:
        return Sign.from_longitude(self.asc_longitude)

    def house_sign(self, house_number: int) -> Sign:
        """Sign occupying a given house (1–12) in the whole-sign house system."""
        if not 1 <= house_number <= 12:
            raise ValueError(f"house_number must be 1–12, got {house_number}")
        return Sign((self.asc_sign.value + house_number - 1) % 12)
