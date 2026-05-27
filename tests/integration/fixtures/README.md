# JHora Reference Fixtures

These JSON files contain planetary positions exported from Jagannath Hora (JHora)
for well-known birth charts. They drive the accuracy parity tests in `test_jhora_parity.py`.

## Generating fixtures

1. Open JHora → File → New Chart
2. Enter the birth data for the reference chart
3. Set ayanamsa to **Lahiri** (default)
4. Read off each planet's sidereal longitude from the D1 chart table
5. Populate `nehru_jhora.json` with the format below

## `nehru_jhora.json` format

```json
{
  "birth": {
    "name": "Jawaharlal Nehru",
    "datetime_utc": "1889-11-14T18:08:38Z",
    "latitude": 25.45,
    "longitude": 81.84,
    "ayanamsa": "LAHIRI"
  },
  "ayanamsa_value": 22.3847,
  "positions": {
    "SUN":     208.34,
    "MOON":    290.12,
    "MERCURY": 217.56,
    "VENUS":   225.89,
    "MARS":    218.45,
    "JUPITER": 247.33,
    "SATURN":  208.11,
    "RAHU":     42.78,
    "KETU":    222.78
  },
  "D9": {
    "MOON": "CANCER"
  }
}
```

> **Note**: Replace all placeholder values above with actual JHora output before running
> the accuracy tests. The test will skip automatically if the file doesn't exist.
