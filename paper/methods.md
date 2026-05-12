# Probabilistic Day-Ahead Load Forecasting for CAISO

**Status:** _draft — populated as experiments complete._

## 1. Problem

The California Independent System Operator (CAISO) clears a day-ahead energy
market in which generation is committed against forecasted system load 24 hours
in advance. Forecast error directly translates into procurement cost: under-
forecasting raises the probability of real-time scarcity prices and reliability
events, while over-forecasting commits expensive generation reserves that go
unused. CAISO publishes its own day-ahead forecast, which serves as the
operational baseline against which any alternative method must be compared.

This work formulates 24-hour-ahead system load forecasting as a probabilistic
regression problem: given the history of demand, weather, and calendar context,
predict the conditional 10th, 50th, and 90th percentiles of demand for each
hour of the next day.

## 2. Related work

Hong & Fan [@hong2016probabilistic] survey probabilistic load forecasting and
formalize the use of pinball loss as the canonical scoring rule. The Global
Energy Forecasting Competition series [@hong2016gefcom2014; @hong2019gefcom2017]
established the modern benchmark suite for hierarchical probabilistic load
forecasting; winning entries have been dominated by additive and gradient-
boosted quantile models [@gaillard2016quantgam].

Sprangers, Schelter, and de Rijke [@sprangers2023plf] demonstrate that
probabilistic LightGBM with carefully engineered calendar and weather features
matches or exceeds neural alternatives on system-level load. Recent work by
Liu et al. [@liu2026probabilistic] reports a 25% skill improvement over
operational CAISO benchmarks using a joint demand-and-renewables formulation.
Liakos et al. [@liakos2025greek] reproduce the LightGBM-over-deep-learning
result on the Greek system. We adopt the LightGBM + quantile loss recipe and
benchmark against CAISO's published day-ahead forecast.

## 3. Data

- **Demand and CAISO day-ahead forecast.** Hourly observations from the EIA
  Open Data API, region code `CISO`, covering a two-year window. The day-ahead
  forecast is the published EIA `D-DF` series used directly as our baseline.
- **Weather.** Hourly historical reanalysis from Open-Meteo for five California
  cities (Los Angeles, San Francisco, Sacramento, San Diego, Fresno),
  population-weighted into a single area-mean temperature, dew point, and wind
  speed series. Weights are documented in [config/local.yml](../config/local.yml).
- **Calendar.** Hour of day, day of week, month, weekend indicator, and US
  federal holiday flag from `pandas.tseries.holiday.USFederalHolidayCalendar`.

All timestamps are stored in UTC. Daylight-saving transitions are preserved as
gaps and duplicates rather than interpolated.

## 4. Method

### 4.1 Features

Following [@sprangers2023plf]:

- **Calendar:** hour, day of week, month, weekend flag, holiday flag.
- **Target lags:** `lag_1h`, `lag_24h`, `lag_48h`, `lag_168h`.
- **Rolling statistics:** mean and standard deviation over 3 h, 24 h, and 168 h
  windows of lagged demand (shifted by 1 to prevent leakage).
- **Weather:** temperature, dew point, wind speed, plus heating- and cooling-
  degree-hours (HDH/CDH) using 18 °C and 22 °C thresholds.

### 4.2 Model

One LightGBM booster per target quantile $q \in \{0.1, 0.5, 0.9\}$, trained
with the `quantile` objective and per-quantile pinball loss as the eval metric.
Hyperparameters are listed in [config/local.yml](../config/local.yml).

### 4.3 Cross-validation

Time-series cross-validation with `sklearn.model_selection.TimeSeriesSplit`,
5 folds, with a 24-hour gap between train and validation windows to prevent
leakage at the forecast horizon. Final model is refit on the full training
window after model selection.

### 4.4 Evaluation

Held-out evaluation window: most recent three months. Reported metrics:

| Metric | Purpose |
|---|---|
| MAPE on `p50` | Point-forecast comparison against CAISO baseline |
| Pinball loss at $q=0.1, 0.5, 0.9$ | Quantile calibration |
| Mean pinball loss | Aggregate probabilistic score |
| Reliability diagram | Visual calibration check |

The headline result is the relative MAPE improvement over CAISO's published
day-ahead forecast on the held-out window.

## 5. Results

_To be populated. Placeholder layout:_

| Method | MAPE (%) | Mean pinball loss | Notes |
|---|---|---|---|
| CAISO day-ahead (baseline) | TBD | n/a | Published forecast |
| Persistence (lag-168h) | TBD | TBD | Naive baseline |
| LightGBM p50 | TBD | TBD | This work |
| LightGBM quantile ensemble | TBD | TBD | This work |

Figures to include:
- `figures/01_demand_overview.png` — two-year demand series with duck-curve overlay
- `figures/02_cv_mape.png` — per-fold MAPE during time-series CV
- `figures/03_baseline_comparison.png` — model vs CAISO forecast on holdout
- `figures/04_reliability.png` — empirical coverage of p10/p90 intervals
- `figures/05_incident_writeup.png` — a real heatwave event (e.g. July 2024)

## 6. Discussion

_Populate after results land. Anchor points: where the model wins, where
CAISO's forecast still wins, and how the duck curve has changed our error
profile over the training window._

## 7. Limitations

- Single balancing authority. Generalization to ERCOT or PJM is not tested.
- No demand-side feature (industrial calendars, large events, EV charging).
- Weather is reanalysis at training time and forecast at inference time —
  the train/serve distribution shift on weather is not corrected for.

## 8. Reproducibility

All experiments run from a Python 3.12 dev container. The full pipeline
(`just sync && just ingest && just train`) reproduces the model artifact and
metrics from the EIA + Open-Meteo public APIs.

## References

See [references.bib](references.bib).
