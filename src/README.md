# src/

Python source. Importable with `PYTHONPATH=src` (set in the dev container).

## Modules

```
src/
├── common/         # shared, framework-agnostic utilities
│   ├── data.py        EIA + Open-Meteo clients
│   ├── features.py    calendar/lag/rolling/HDH-CDH feature engineering
│   └── metrics.py     MAPE, MAE, pinball loss
│
├── pipelines/      # Metaflow flows (one file per flow)
│   ├── ingest.py      data fetch with parallel fan-out
│   ├── training.py    CV → final fit → MLflow registry
│   └── monitoring.py  closed-loop drift + perf
│
├── inference/      # serving wrapper
│   └── backend.py     MLflow PythonModel
│
└── scripts/        # one-shot utilities
    ├── smoke_test.py        env health check
    ├── sample_request.py    hit the local server
    └── publish_*.py         HF Hub uploads
```

## Conventions

- **No business logic in `pipelines/`.** Flows are orchestration only. The actual transforms live
  in `common/`. This keeps the Metaflow steps small and the logic unit-testable without Metaflow.
- **One responsibility per file in `common/`.** If a file grows past ~300 lines, split it.
- **Type hints on public functions** (everything not prefixed with `_`).
- **No relative imports across packages.** `from common.metrics import ...`, not `from ..common`.
- **Tests mirror the layout.** A function in `common/metrics.py` is tested in
  `tests/common/test_metrics.py`.
