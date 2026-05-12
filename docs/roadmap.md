# Roadmap

Six weeks of evening + weekend work. Hard rule: do not advance to the next week until the current
week's exit criterion is met.

## Week 1 — Data infrastructure

**Goal:** clean parquet of two years of CAISO + weather sitting on disk.

- [ ] Register for EIA API key, add to `.env`
- [ ] `just smoke` passes both checks
- [ ] Implement `Ingest.fetch_demand`, `fetch_forecast`, `fetch_weather`, `join`, `persist`
- [ ] `just ingest-sample` produces 7 days of joined data
- [ ] `just ingest` produces 2 years of joined data
- [ ] Pandera schema validates the joined frame

**Exit criterion:** `data/raw/year=*/part.parquet` exists, ~17,500 hourly rows, no NaNs in
non-DST hours.

## Week 2 — EDA and baseline number

**Goal:** know the number to beat.

- [ ] `notebooks/01_eda.ipynb`: demand seasonality, weather correlation, holiday effects,
  duck-curve evolution (overlay 2022 vs 2024)
- [ ] `notebooks/02_baseline.ipynb`: compute CAISO's published-forecast MAPE on a held-out
  three-month window. **This is the number to beat.**
- [ ] `notebooks/03_lightgbm_baseline.ipynb`: first LightGBM model — does it match CAISO's MAPE?

**Exit criterion:** a single number in `notebooks/02_baseline.ipynb` for CAISO's MAPE on holdout.
Notebook 3 produces a LightGBM MAPE within ~2pp of CAISO.

**Hard stop:** if notebook 3 can't match CAISO's MAPE, do not proceed to week 3. Fix the model
in a notebook before porting to Metaflow.

## Week 3 — Port to Metaflow

**Goal:** training pipeline reproduces the notebook 3 result, registers model in MLflow.

- [ ] `Training.build_features` mirrors notebook 3's feature engineering
- [ ] `Training.cross_validate` uses `TimeSeriesSplit(gap=24)`
- [ ] `Training.train_final` fits one booster per quantile
- [ ] `Training.evaluate_vs_baseline` logs MAPE_model, MAPE_caiso, relative_improvement
- [ ] `Training.register` only registers if model beats CAISO on holdout

**Exit criterion:** `just train` produces a registered model whose MAPE matches notebook 3
within 0.1pp.

## Week 4 — Serving

**Goal:** the model serves real forecasts.

- [ ] `LoadForecastModel.load_context` loads the registered MLflow PyFunc
- [ ] `LoadForecastModel.predict` returns p10/p50/p90 in MWh
- [ ] `just serve` serves the model locally on :8080
- [ ] `just sample` returns a sensible forecast for tomorrow

**Exit criterion:** `curl localhost:8080/invocations` returns three quantile forecasts.

## Week 5 — Monitoring loop

**Goal:** the loop closes.

- [ ] Predictions logged to `data/predictions/*.parquet` with request_id
- [ ] `Monitoring.fetch_actuals` pulls realized demand from EIA for `now - horizon`
- [ ] `Monitoring.compute_metrics` joins predictions to actuals, emits MAPE/pinball
- [ ] `Monitoring.detect_drift` computes PSI on weather + demand vs training window
- [ ] One row per run lands in `data/monitoring/metrics.parquet`

**Exit criterion:** running `just monitor` after a day of predictions produces a non-empty
metrics row with model MAPE, CAISO MAPE, and a drift score.

## Week 6 — Public surface

**Goal:** the project is shipped.

- [ ] Gradio app in `space/app.py` renders live MAPE + p10/p50/p90 chart
- [ ] `just publish-space` deploys to HF
- [ ] `just publish-dataset` deploys the processed parquet to HF
- [ ] `paper/methods.md` §5 (Results) is filled in with real numbers and figures
- [ ] README.md "headline result" is replaced with the real one-sentence number
- [ ] One incident writeup in the README — pick a real heatwave from the training window

**Exit criterion:** all three HF artifacts are live, README links work, the URL is shareable.

## Out of scope (deliberately)

- Multi-region forecasting
- AWS production deployment (the HF Space is the public artifact)
- Online retraining
- Net-load forecasting (demand minus solar)
- LSTM/TFT/N-BEATS implementations (cite, don't build)
