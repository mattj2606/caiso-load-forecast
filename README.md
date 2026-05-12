# Probabilistic Day-Ahead Load Forecasting for CAISO

An end-to-end machine learning system that produces probabilistic 24-hour-ahead
electricity demand forecasts for the California Independent System Operator
(CAISO) and benchmarks them live against CAISO's own published day-ahead
forecast.

## Headline result

> _Populated after week 2 of the [roadmap](docs/roadmap.md). Placeholder for:_
> _"24-hour-ahead MAPE of X.X% on CAISO system load, a relative improvement of_
> _Y.Y% over CAISO's published day-ahead forecast on the evaluation window."_

## Quick start

```bash
just sync             # install dependencies
just env              # create .env from env.shared
# add EIA_API_KEY to .env (free key at eia.gov/opendata/register.php)
just smoke            # verify Open-Meteo + EIA are reachable
just mlflow           # start tracking server (separate terminal)
just ingest           # pull 2 years of CAISO + weather → data/raw/
just train            # CV → final fit → register in MLflow
just monitor          # close the loop
```

Run `just` with no arguments to see all recipes grouped by category.

## Repository map

```
caiso-forecast/
├── README.md                   # you are here
├── CLAUDE.md                   # rules for AI assistants working in this repo
├── LICENSE                     # MIT
├── justfile                    # task runner — `just` shows all recipes
├── pyproject.toml              # uv-managed deps
│
├── docs/                       # project documentation
│   ├── architecture.md         # system design + component contracts
│   ├── data-sources.md         # EIA + Open-Meteo schemas and quirks
│   ├── modeling.md             # modeling decisions and why
│   ├── deployment.md           # HF Spaces, AWS, MLflow
│   ├── roadmap.md              # week-by-week plan
│   └── glossary.md             # CAISO/MWh/MAPE/duck curve definitions
│
├── paper/                      # research-format writeup
│   ├── methods.md              # 8-section methodology paper
│   ├── references.bib          # bibtex bibliography
│   └── figures/                # generated charts
│
├── config/                     # YAML configuration for flows
├── data/                       # gitignored — see data/README.md for schemas
├── notebooks/                  # EDA and baseline experiments
├── space/                      # Hugging Face Space (Gradio app)
├── src/                        # Python source (PYTHONPATH=src)
│   ├── common/                 # data clients, features, metrics
│   ├── pipelines/              # Metaflow flows (ingest, training, monitoring)
│   ├── inference/              # MLflow PythonModel serving wrapper
│   └── scripts/                # one-shot utilities (smoke, publish, sample)
└── tests/                      # pytest suite (mirrors src/)
```

Every top-level directory has its own `README.md` describing layout and conventions.

## System overview

```
EIA API ────┐
            ├──► ingest flow ──► parquet ──► training flow ──► MLflow registry
Open-Meteo ─┘                                                       │
                                                                    ▼
realized demand ──► monitoring flow ◄────────── inference endpoint ─┘
                                                       │
                                                  HF Space (public demo)
```

Full architecture in [docs/architecture.md](docs/architecture.md).

## Methodology

The research-format methodology is in [paper/methods.md](paper/methods.md), with
references in [paper/references.bib](paper/references.bib). The key
methodological references are Hong & Fan (2016) for probabilistic load
forecasting theory, Sprangers et al. (2023) for the LightGBM + feature
engineering recipe, and Hong et al. (2019) for the GEFCom2017 benchmark.

## Public artifacts (after deployment)

| Artifact | URL | Built by |
|---|---|---|
| HF Space (live demo) | `huggingface.co/spaces/<you>/caiso-forecast` | `just publish-space` |
| HF Dataset (cleaned parquet) | `huggingface.co/datasets/<you>/caiso-load-2022-2024` | `just publish-dataset` |
| HF Model (LightGBM boosters) | `huggingface.co/<you>/caiso-forecast` | `just publish-model` |

See [docs/deployment.md](docs/deployment.md) for details on each.

## Citation

```bibtex
@misc{caiso-forecast,
  title  = {Probabilistic Day-Ahead Load Forecasting for CAISO},
  author = {TODO},
  year   = {2026},
  url    = {https://github.com/TODO/caiso-forecast}
}
```
