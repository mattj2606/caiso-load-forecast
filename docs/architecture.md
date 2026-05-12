# Architecture

## Overview

```
                    ┌──────────────────┐
                    │   EIA API v2     │
                    │ (CISO demand +   │
                    │  day-ahead fcst) │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐         ┌──────────────────┐
                    │  ingest flow     │◄────────│   Open-Meteo     │
                    │  (Metaflow)      │         │ (historical wx)  │
                    └────────┬─────────┘         └──────────────────┘
                             │
                    ┌────────▼─────────┐
                    │  data/raw/*.pq   │  partitioned by year
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │  training flow   │  TimeSeriesSplit CV
                    │  (LightGBM ×3    │  + quantile loss
                    │   quantiles)     │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │  MLflow registry │
                    └────────┬─────────┘
                             │
                ┌────────────┴───────────┐
                │                        │
       ┌────────▼─────────┐    ┌─────────▼────────┐
       │ inference        │    │  monitoring flow │
       │ endpoint         │◄───┤  (drift + perf   │
       │ (Lambda or HF    │    │   vs CAISO)      │
       │  Space)          │    └──────────────────┘
       └──────────────────┘
```

## Component contracts

### Ingest (`src/pipelines/ingest.py`)

- **Input:** environment (`EIA_API_KEY`, `BALANCING_AUTHORITY`), `--lookback_days`
- **Output:** `data/raw/year=YYYY/part.parquet` with columns
  `[timestamp, eia_d, eia_df, temperature_2m, dew_point_2m, wind_speed_10m]`
- **Schedule:** hourly cron in production; manual locally
- **Idempotency:** overwrites partitions for the requested window

### Training (`src/pipelines/training.py`)

- **Input:** `data/raw/`, `config/local.yml`
- **Output:** registered MLflow model `caiso-load-forecast`, one booster per quantile
- **Eval:** rolling-origin time-series CV (5 folds, gap = `horizon_hours`)
- **Gate:** model registered only if MAPE on holdout beats CAISO's published forecast

### Inference (`src/inference/backend.py`)

- **Input:** dict-of-features for one target timestamp
- **Output:** `{p10, p50, p90}` in MWh
- **Latency target:** <50 ms per request (LightGBM is ~5 ms; rest is serialization)

### Monitoring (`src/pipelines/monitoring.py`)

- **Trigger:** hourly cron
- **Input:** predictions table, EIA realized demand for `now - horizon`
- **Output:** one row per run in `data/monitoring/metrics.parquet`
- **Metrics:** model MAPE, CAISO MAPE, relative improvement, pinball loss, drift score

## Data flow guarantees

1. All timestamps are UTC at rest. Conversion to America/Los_Angeles happens only at display time.
2. Joins are on `timestamp` exact match — no fuzzy windowing.
3. No interpolation across DST gaps. NaT rows are dropped from training, flagged in monitoring.
4. Weather features at inference time come from forecast endpoints, not reanalysis. The train/serve
   distribution shift on weather is an open limitation (see [../paper/methods.md](../paper/methods.md) §7).

## Why these choices

- **Metaflow** for pipelines: matches the parent ml.school project. Cards give per-step visualizations.
- **MLflow** for tracking + registry: standard. Local server during dev, remote on AWS later.
- **LightGBM** for the model: matches the published literature on tabular load forecasting
  (Sprangers et al. 2023, Liakos et al. 2025) and serves in single-digit milliseconds.
- **Quantile loss** (not point estimate): grid ops decisions are made on the upper tail.
- **HF Space** for serving the public demo: free, indexable by ML researchers, no infra to manage.
- **AWS Lambda + ONNX** for production serving: optional, separate from the HF Space which acts
  as the public demo.
