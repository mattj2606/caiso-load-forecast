# Glossary

Terms used across this project, sorted alphabetically.

| Term | Definition |
|---|---|
| **Balancing authority (BA)** | The entity responsible for matching supply and demand in real time across a grid region. CAISO is one. EIA tracks ~70 in the US. |
| **CAISO** | California Independent System Operator. The BA for most of California. Code `CISO` in EIA. |
| **CDH** | Cooling degree hours: `max(T - 22, 0)`. A nonlinear weather feature capturing AC-driven load. |
| **CV** | Cross-validation. Here always `TimeSeriesSplit` with a gap, never random KFold. |
| **Day-ahead forecast** | A forecast made 24 hours before delivery. CAISO publishes its own; we benchmark against it. |
| **Duck curve** | Net-load shape (demand minus solar) that has emerged in California, named for its silhouette. Causes steep evening ramps. |
| **EIA** | US Energy Information Administration. Publishes free hourly demand + forecast data. |
| **GEFCom** | Global Energy Forecasting Competition. The canonical benchmark series in this field (2012, 2014, 2017). |
| **HDH** | Heating degree hours: `max(18 - T, 0)`. A nonlinear weather feature capturing heating load. |
| **Holdout** | The held-out evaluation window (here: most recent 3 months). Never touched during training or CV. |
| **MAE** | Mean absolute error, in MWh. |
| **MAPE** | Mean absolute percentage error. The headline metric for point comparison. |
| **MWh** | Megawatt-hour. Energy delivered over one hour at one megawatt. Our target variable is MWh per hour. |
| **Net load** | Demand minus variable renewables (solar/wind). Different problem from raw load forecasting. |
| **Pinball loss** | The proper scoring rule for quantile forecasts. Asymmetric: rewards calibrated quantiles. |
| **PSI** | Population Stability Index. A drift metric comparing two distributions over binned values. |
| **Quantile loss / pinball loss** | Same thing. LightGBM exposes it as `objective='quantile'`. |
| **Reanalysis** | Historical weather reconstructed by running modern forecasts backward against observations. What Open-Meteo's archive serves. |
| **Time-series CV with gap** | Walk-forward CV where train and validation windows are separated by `gap = horizon`. Prevents leakage at the forecast horizon. |
