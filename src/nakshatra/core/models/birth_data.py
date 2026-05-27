from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, field_validator

from ..enums.ayanamsa import Ayanamsa


class BirthData(BaseModel):
    model_config = ConfigDict(frozen=True)

    datetime_utc: datetime
    latitude: float
    longitude: float
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI
    use_mean_node: bool = False  # True = Mean Node (Parashara's Light default); False = True Node (JHora default)
    ephemeris_path: str | None = None

    @field_validator("datetime_utc")
    @classmethod
    def must_be_utc(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            raise ValueError("datetime_utc must be timezone-aware (UTC)")
        offset = v.utcoffset()
        if offset is None or offset.total_seconds() != 0:
            raise ValueError("datetime_utc must have zero UTC offset — convert to UTC first")
        return v

    @field_validator("latitude")
    @classmethod
    def valid_latitude(cls, v: float) -> float:
        if not -90.0 <= v <= 90.0:
            raise ValueError(f"latitude {v} out of range [-90, 90]")
        return v

    @field_validator("longitude")
    @classmethod
    def valid_longitude(cls, v: float) -> float:
        if not -180.0 <= v <= 180.0:
            raise ValueError(f"longitude {v} out of range [-180, 180]")
        return v
