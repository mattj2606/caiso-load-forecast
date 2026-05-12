# Modeling Decisions

This page explains *why* each modeling choice was made. The *what* lives in
[../paper/methods.md](../paper/methods.md).

## Why LightGBM and not a transformer

Three independent signals:

1. **Literature.** Sprangers et al. (2023) and Liakos et al. (2025) show LightGBM matching or
   beating TFT and LSTM ensembles on system-level load.
2. **Data scale.** Two years of hourly data is ~17,500 rows. Transformers are sample-inefficient at
   this scale. Gradient boosting fits in seconds and serves in milliseconds.
3. **Operational cost.** A LightGBM model serves on Lambda free tier. A transformer needs a GPU
   endpoint or aggressive quantization.

When someone asks "why not deep learning," the answer is "I checked the literature, I checked the
data scale, and I checked the serving cost — none favor deep learning here."

## Why quantile loss and not MSE

Grid operators don't dispatch generation against a point forecast. They reserve against the upper
tail of forecast uncertainty. Producing `p10/p50/p90` directly serves the actual decision; producing
a point estimate and adding error bars later is brittle.

We fit one LightGBM booster per quantile with `objective='quantile'` and `alpha=q`. This follows
the GEFCom2014 winning approach (Gaillard et al. 2016).

## Why TimeSeriesSplit with a gap

Random KFold leaks the future into the past on time-series data. `TimeSeriesSplit` enforces a
walk-forward partition. We additionally add a `gap=horizon_hours` between the train and validation
windows because at inference time, the model will not have seen the 24 hours immediately preceding
the target.

This is the single most important methodological choice and the most common error in portfolio
load-forecasting projects.

## Why population-weighted weather

Load is driven by HVAC, which is driven by temperature. CAISO's footprint spans the coast (mild),
the desert (extreme), and the central valley (extreme but different). Weighting by population
gives a single weather series that correlates with system-wide load better than any individual
city. Weights are documented in [../config/local.yml](../config/local.yml) and refined post-EDA.

## Why HDH/CDH features

Temperature → load is nonlinear: there's a comfort zone where neither heating nor cooling kicks
in. Heating-degree-hours (`max(18 - T, 0)`) and cooling-degree-hours (`max(T - 22, 0)`) are the
standard nonlinear transform that makes this relationship learnable for a linear-friendly model.
LightGBM can learn the kink without them, but giving the kink directly improves sample efficiency.

## What we deliberately don't do

| Choice | Why not |
|---|---|
| Multi-region (multiple BAs) | Adds complexity, no methodological signal. Single BA first. |
| Hierarchical reconciliation across zones | Interesting but post-MVP. CAISO has three zones. |
| Online/incremental retraining | Retraining is cheap; just retrain nightly. |
| Solar generation as a feature | Net-load forecasting is a different problem. Would change scope. |
| Demand response calendar | Not publicly available in clean form. |
| LSTM / TFT / N-BEATS | Defended above. Cite them when asked, don't implement. |
