# Notebooks

Use this directory for EDA and one-off experiments. The expected sequence:

| Notebook | Purpose |
|---|---|
| `01_eda.ipynb` | Demand seasonality, weather correlation, duck-curve evolution |
| `02_baseline.ipynb` | Naive baselines (persistence, lag-168h) and CAISO published forecast MAPE |
| `03_lightgbm_baseline.ipynb` | First LightGBM model in a notebook — get a number to beat before porting to Metaflow |
| `04_quantile_calibration.ipynb` | Reliability diagrams for the quantile model |

Rule: notebooks are for exploration. Anything that produces a result in the
paper must also be runnable from `just train` or a script under `src/`.
