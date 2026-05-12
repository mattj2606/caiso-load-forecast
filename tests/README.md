# tests/

Pytest suite. Mirrors `src/` layout.

## Running

```bash
just test                  # unit tests only
just test-integration      # also runs tests marked @pytest.mark.integration
```

Integration tests hit real APIs (EIA, Open-Meteo) and are excluded by default to keep `just test`
fast and offline-safe.

## Conventions

- One test file per `src/` file. `src/common/metrics.py` → `tests/common/test_metrics.py`.
- Each test function asserts one behavior. If you find yourself writing two unrelated assertions,
  split into two tests.
- Mark integration tests explicitly:
  ```python
  @pytest.mark.integration
  def test_eia_returns_demand_for_recent_window():
      ...
  ```
- Fixtures shared across files live in `conftest.py` at the lowest common directory.

## What's tested today

| Suite | What it covers |
|---|---|
| `test_metrics.py` | MAPE, MAE, pinball loss correctness and edge cases |

## What needs tests next

- Feature engineering (`common/features.py`) — verify no leakage in `add_lag_features`
- EIA client (integration) — verify a recent demand window returns rows
- Open-Meteo client (integration) — verify the historical archive returns expected columns
- Inference wrapper — load a fixture booster and verify p10 ≤ p50 ≤ p90 always
