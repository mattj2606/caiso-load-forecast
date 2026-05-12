# data/

Local data storage. Contents are gitignored — this README and the layout convention are the only
committed artifacts.

## Layout

```
data/
├── raw/                          # output of `just ingest`
│   └── year=YYYY/
│       └── part.parquet          # joined EIA demand + CAISO forecast + weather
├── predictions/                  # output of the inference endpoint
│   └── YYYY-MM-DD.parquet
└── monitoring/
    └── metrics.parquet           # one row per `just monitor` run
```

## Schemas

### `raw/year=*/part.parquet`

| Column | Type | Notes |
|---|---|---|
| `timestamp` | datetime64[ns, UTC] | Hour-ending |
| `eia_d` | float | Realized demand (MWh) |
| `eia_df` | float | CAISO published day-ahead forecast (MWh) |
| `temperature_2m` | float | Pop-weighted, °C |
| `dew_point_2m` | float | Pop-weighted, °C |
| `wind_speed_10m` | float | Pop-weighted, km/h |

### `predictions/*.parquet`

| Column | Type | Notes |
|---|---|---|
| `request_id` | string | UUID4 per request |
| `prediction_made_at` | datetime64[ns, UTC] | Wall-clock when inference ran |
| `target_timestamp` | datetime64[ns, UTC] | Hour the forecast is for |
| `p10`, `p50`, `p90` | float | Quantile forecasts (MWh) |
| `features_json` | string | JSON-encoded feature row for audit |

### `monitoring/metrics.parquet`

| Column | Type | Notes |
|---|---|---|
| `evaluated_at` | datetime64[ns, UTC] | |
| `window_start`, `window_end` | datetime64[ns, UTC] | The hours being scored |
| `mape_model` | float | |
| `mape_caiso` | float | Baseline MAPE on the same window |
| `relative_improvement` | float | `(mape_caiso - mape_model) / mape_caiso` |
| `pinball_p10`, `pinball_p50`, `pinball_p90` | float | |
| `drift_score` | float | PSI vs training distribution |
