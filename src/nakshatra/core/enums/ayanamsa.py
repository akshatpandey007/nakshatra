from enum import IntEnum


class Ayanamsa(IntEnum):
    # Values match Swiss Ephemeris SE_SIDM_* constants
    LAHIRI = 1        # SE_SIDM_LAHIRI — Chitrapaksha, default in India
    RAMAN = 3         # SE_SIDM_RAMAN
    KRISHNAMURTI = 5  # SE_SIDM_KRISHNAMURTI (KP system)
    YUKTESHWAR = 7    # SE_SIDM_YUKTESHWAR
