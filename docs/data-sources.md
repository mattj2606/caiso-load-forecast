# Data Sources

## EIA Open Data API v2

**Base URL:** https://api.eia.gov/v2
**Registration:** https://www.eia.gov/opendata/register.php (free, instant)
**Auth:** `api_key` query param
**Rate limit:** 5000 requests/hour per key (generous)

### Endpoint

`/electricity/rto/region-data/data/`

### Series we use

| `type` code | Description | Variable in our schema |
|---|---|---|
| `D` | Demand (realized) | `eia_d` |
| `DF` | Day-ahead demand forecast | `eia_df` |

`DF` is **CAISO's own published forecast** — the baseline our model is benchmarked against.

### Balancing authority

`respondent=CISO` is CAISO.

### Time semantics

- `period` is hour-ending in UTC, e.g. `2024-07-15T08` means the hour ending 2024-07-15 08:00 UTC.
- We store as `timestamp = pd.to_datetime(period, utc=True)`.
- CAISO's local zone is `America/Los_Angeles`. Convert only at display time.

### Known quirks

- The `DF` series has occasional gaps when CAISO revises forecasts. Treat NaN as "no published baseline" — exclude from baseline-comparison metrics but keep the row for the model.
- DST spring-forward (early March) leaves a one-hour gap in `period`. Do not interpolate.
- DST fall-back (early November) duplicates a local hour but is unique in UTC, so no special handling needed.

## Open-Meteo

**Historical archive:** https://archive-api.open-meteo.com/v1/archive
**Forecast:** https://api.open-meteo.com/v1/forecast
**Auth:** none required (free, no key)
**Rate limit:** 10000 requests/day (more than enough)

### Cities

Population-weighted across CAISO's footprint (configured in [../config/local.yml](../config/local.yml)):

| City | Weight | Notes |
|---|---|---|
| Los Angeles | 0.35 | LA + Inland Empire load center |
| San Francisco | 0.20 | Bay Area |
| Sacramento | 0.20 | Valley + heat-driven demand |
| San Diego | 0.15 | South coast |
| Fresno | 0.10 | Central Valley extreme heat |

Weights are rough — refine after EDA.

### Variables we pull

- `temperature_2m` (°C)
- `dew_point_2m` (°C) — proxy for humidity
- `wind_speed_10m` (km/h) — affects rooftop solar production indirectly

### Joining

Open-Meteo timestamps are local-to-UTC depending on the `timezone` param. We always request
`timezone=UTC` so joins to EIA are direct equality on `timestamp`.
