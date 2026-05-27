# Nakshatra

JHora-accurate Vedic astrology core library in Python.

## Install

```bash
uv venv .venv && uv pip install -e ".[dev]"
```

## Usage

```python
from datetime import datetime, timezone
from nakshatra.core import BirthData, HoroscopeCalculator, Planet, VargaType

birth = BirthData(
    datetime_utc=datetime(1985, 6, 15, 8, 30, tzinfo=timezone.utc),
    latitude=28.6139,   # New Delhi
    longitude=77.2090,
    # ephemeris_path="/path/to/ephe",  # optional: directory with .se1 files
)

calc = HoroscopeCalculator()
h = calc.calculate(birth)

print(h.houses.asc_sign)                          # Lagna sign
print(h.planet(Planet.MOON).sign)                 # D1 Moon sign
print(h.varga(VargaType.D9).sign_of(Planet.MOON)) # D9 Moon sign
```

## Running tests

```bash
# Unit tests — no ephemeris files needed
uv run pytest tests/unit/ -v

# Accuracy tests — requires Swiss Ephemeris .se1 files
uv run pytest tests/integration/ -v -m accuracy
```
