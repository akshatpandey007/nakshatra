from enum import IntEnum


class VargaType(IntEnum):
    D1 = 1    # Rasi — birth chart
    D2 = 2    # Hora — wealth
    D3 = 3    # Drekkana — siblings, courage
    D4 = 4    # Chaturthamsa — property, fortune
    D7 = 7    # Saptamsa — children
    D9 = 9    # Navamsa — spouse, dharma (most important varga)
    D10 = 10  # Dasamsa — career, profession
    D12 = 12  # Dwadasamsa — parents
    D16 = 16  # Shodasamsa — vehicles, comforts
    D20 = 20  # Vimshamsa — spiritual progress
    D24 = 24  # Chaturvimshamsa — education, learning
    D27 = 27  # Saptavimshamsa / Nakshatramsa — strength, vitality
    D30 = 30  # Trimshamsa — evils, health afflictions
    D40 = 40  # Khavedamsa — maternal legacy
    D45 = 45  # Akshavedamsa — paternal legacy
    D60 = 60  # Shashtiamsa — past karma (most subtle varga)
