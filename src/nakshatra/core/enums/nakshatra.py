from __future__ import annotations

from enum import IntEnum


class Nakshatra(IntEnum):
    ASHWINI = 0
    BHARANI = 1
    KRITTIKA = 2
    ROHINI = 3
    MRIGASHIRA = 4
    ARDRA = 5
    PUNARVASU = 6
    PUSHYA = 7
    ASHLESHA = 8
    MAGHA = 9
    PURVA_PHALGUNI = 10
    UTTARA_PHALGUNI = 11
    HASTA = 12
    CHITRA = 13
    SWATI = 14
    VISHAKHA = 15
    ANURADHA = 16
    JYESHTHA = 17
    MULA = 18
    PURVA_ASHADHA = 19
    UTTARA_ASHADHA = 20
    SHRAVANA = 21
    DHANISTHA = 22
    SHATABHISHA = 23
    PURVA_BHADRAPADA = 24
    UTTARA_BHADRAPADA = 25
    REVATI = 26


# Vimshottari dasha lord for each nakshatra (in order: Ketu, Venus, Sun, Moon, Mars,
# Rahu, Jupiter, Saturn, Mercury — repeating)
_VIMSHOTTARI_LORDS: tuple[str, ...] = (
    "Ketu",      # Ashwini
    "Venus",     # Bharani
    "Sun",       # Krittika
    "Moon",      # Rohini
    "Mars",      # Mrigashira
    "Rahu",      # Ardra
    "Jupiter",   # Punarvasu
    "Saturn",    # Pushya
    "Mercury",   # Ashlesha
    "Ketu",      # Magha
    "Venus",     # Purva Phalguni
    "Sun",       # Uttara Phalguni
    "Moon",      # Hasta
    "Mars",      # Chitra
    "Rahu",      # Swati
    "Jupiter",   # Vishakha
    "Saturn",    # Anuradha
    "Mercury",   # Jyeshtha
    "Ketu",      # Mula
    "Venus",     # Purva Ashadha
    "Sun",       # Uttara Ashadha
    "Moon",      # Shravana
    "Mars",      # Dhanistha
    "Rahu",      # Shatabhisha
    "Jupiter",   # Purva Bhadrapada
    "Saturn",    # Uttara Bhadrapada
    "Mercury",   # Revati
)


def vimshottari_lord(nakshatra: Nakshatra) -> str:
    return _VIMSHOTTARI_LORDS[nakshatra.value]
