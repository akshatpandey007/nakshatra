# Nakshatra — Developer Guide

## Accuracy contract
All planetary longitudes must be within **0.0167° (1 arcminute)** of Jagannath Hora (JHora) output.

## Critical implementation rules

**Ayanamsa**: Always subtract ayanamsa manually after fetching tropical positions. Never pass `SEFLG_SIDEREAL` to `swe.calc_ut()` — JHora does not do this and the internal SE correction produces a ~0.001° deviation.

```python
tropical_lon = backend.planet_position(se_id, jd_ut, SEFLG_SWIEPH | SEFLG_SPEED)[0]
sidereal_lon = (tropical_lon - ayanamsa_value) % 360.0
```

**Thread safety**: `pyswisseph` has process-global state (`swe.set_sid_mode`, `swe.set_ephe_path`). The `_SE_LOCK` in `src/nakshatra/core/calculator.py` must be held for the full duration of one `HoroscopeCalculator.calculate()` call.

**Rahu/Ketu**: Use `swe.TRUE_NODE` (SE id=11) for Rahu. Ketu is always `(rahu_lon + 180) % 360` — never call SE for Ketu.

**No I/O in core**: `src/nakshatra/core/` must have zero HTTP, database, or filesystem dependencies (ephemeris path is the only exception).

## How to add a new divisional chart (varga)

Adding a standard varga requires exactly 3 changes — no algorithm code:

1. **`src/nakshatra/core/enums/varga.py`**: Add `D_N = N` to `VargaType`.
2. **`src/nakshatra/core/charts/registry.py`**: Register a `VargaRule(...)`:
   ```python
   VargaType.D_N: VargaRule(
       varga_type=VargaType.D_N,
       algorithm_type=AlgorithmType.UNIFORM,
       divisions=N,
       step=1,
       base_sign_offsets=(0, 3, 6, ...),  # length-12 tuple
   ),
   ```
3. **`tests/unit/test_varga_algorithms.py`**: Add parametrized test cases.

For irregular charts (non-uniform segments like D30), implement a new `VargaAlgorithm` in `src/nakshatra/core/charts/algorithms/` following the Protocol in `base.py`, then add an `AlgorithmType` entry and register it in the `_ALGORITHMS` dict in `charts/calculator.py`.

## Algorithm families

| Algorithm | Charts | File |
|---|---|---|
| `IdentityAlgorithm` | D1 | `algorithms/identity.py` |
| `UniformSequentialAlgorithm` | D3,D4,D7,D9,D10,D12,D16,D20,D24,D27,D40,D45,D60 | `algorithms/uniform.py` |
| `HoraAlgorithm` | D2 | `algorithms/hora.py` |
| `TrimshamsaAlgorithm` | D30 | `algorithms/trimshamsa.py` |

## Verification workflow

After any change to ephemeris or chart algorithms:
```bash
# Run unit tests (no SE files needed)
pytest tests/unit/ -v

# Run accuracy tests (requires SE files and populated fixtures)
pytest tests/integration/ -v -m accuracy
```

Reference charts for manual spot-checks:
- **Nehru**: Nov 14 1889, 18:08:38 UTC, Allahabad (25.45°N, 81.84°E) → Lagna=Virgo, Sun=Libra, Moon=Capricorn
- **Gandhi**: Oct 2 1869, 02:35 UTC, Porbandar (21.64°N, 69.61°E)

## Project layout

```
src/nakshatra/core/
├── enums/          — pure data, no dependencies
├── models/         — Pydantic v2 frozen models
├── ephemeris/      — Swiss Ephemeris wrapper + Protocol
├── ayanamsa/       — ayanamsa providers (Lahiri, Raman, KP, Yukteshwar)
├── positions/      — planetary + house calculators
├── charts/         — varga algorithms, registry, calculator
└── calculator.py   — public facade (HoroscopeCalculator)
```

Future packages (do not add to core):
- `nakshatra.analysis` — Dashas, Yogas, Shadbala, Ashtakavarga, transits
- `nakshatra.backend` — REST API
- `nakshatra.frontend` — chart rendering
