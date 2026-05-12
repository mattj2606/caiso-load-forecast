# caiso-forecast

Probabilistic day-ahead electricity load forecasting for CAISO. The goal is to
beat CAISO's own published day-ahead forecast on MAPE while producing
calibrated p10/p50/p90 quantiles.

## Project structure

```
src/
├── common/         # data clients (EIA, Open-Meteo), feature engineering, metrics
├── pipelines/      # Metaflow flows: ingest, training, monitoring
└── inference/      # MLflow PythonModel wrapper

paper/              # research-format writeup + bibtex bibliography
notebooks/          # EDA and baseline experiments
config/             # YAML pipeline configs
tests/              # mirrors src/
```

`PYTHONPATH=src` is set in the dev container.

## Tooling

- `uv` for Python package management — never use pip/poetry/conda
- `just` as the task runner — run `just` to see all recipes
- `ruff` for lint + format
- `pytest` for tests; integration tests are excluded by default and run with
  `uv run pytest -m integration`
- Metaflow for pipelines, MLflow for tracking + registry

## Modeling conventions

- **Time-series CV only.** Use `sklearn.model_selection.TimeSeriesSplit` with a
  gap equal to the forecast horizon. Never use random KFold on this data.
- **Quantile loss.** Default to fitting LightGBM with `objective='quantile'`
  for p10/p50/p90, not point estimates.
- **Baseline.** Every evaluation compares against CAISO's published day-ahead
  forecast (sourced from EIA). No baseline → no result.
- **Eval metrics.** MAPE for point comparison, pinball loss for quantile
  calibration, reliability diagrams in the paper.

## Data conventions

- Hourly resolution, timestamps in UTC. Convert to America/Los_Angeles only at
  display time.
- DST handling: do not interpolate the spring-forward gap; pandas will produce
  NaT for the missing hour, which is correct.
- Data lands in `data/` as parquet, partitioned by year. `data/` is gitignored.

## Research-format expectations

This repo is presented as a reproducible research artifact, not just a portfolio
project. That means:

- Methodology lives in `paper/methods.md`, written like a paper section.
- References live in `paper/references.bib` and are cited inline in
  `methods.md` and the README using author-year keys.
- Every result chart in `paper/figures/` must be regenerable from a single
  command (typically a notebook or a `just` recipe).
- The README's headline result must be a single sentence with a number.

## Commit guidelines

Concise, "why" over "what". Match the style of the ml.school parent project.
