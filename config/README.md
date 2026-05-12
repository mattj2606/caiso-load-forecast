# config/

YAML configuration loaded by Metaflow flows via `metaflow.Config`.

| File | Used by | Purpose |
|---|---|---|
| `local.yml` | all flows (default) | Local development settings |
| `production.yml` | all flows (when invoked with `--config-value`) | Production tuning (TBD) |

## Adding a new config

1. Drop a YAML file in this directory.
2. Reference it from a flow: `Config("config", default="config/<file>.yml")`.
3. Override at runtime: `uv run src/pipelines/training.py --config config config/<file>.yml run`.

## Schema

The current schema is documented inline in `local.yml`. If we add a third config we'll factor the
schema into a Pydantic model under `src/common/`.
