set dotenv-load

# Show available recipes grouped by category
default:
    @just --list --unsorted

# ──────────────────────────────────────────────────────────────────
# env: bootstrap the project
# ──────────────────────────────────────────────────────────────────

# Install dependencies via uv
sync:
    uv sync

# Create a local .env from env.shared
env:
    cp env.shared .env
    @echo "Created .env. Add EIA_API_KEY before running ingestion."

# Remove caches and build artifacts (does not touch data/)
clean:
    find . -type d \( -name __pycache__ -o -name .ruff_cache -o -name .pytest_cache -o -name .ipynb_checkpoints \) -prune -exec rm -rf {} +

# ──────────────────────────────────────────────────────────────────
# dev: testing, linting, environment health
# ──────────────────────────────────────────────────────────────────

# Run unit tests (integration tests excluded by default)
test:
    uv run pytest

# Run integration tests (hits EIA + Open-Meteo — needs EIA_API_KEY)
test-integration:
    uv run pytest -m integration

# Verify the environment: imports, Open-Meteo reachable, EIA key check
smoke:
    uv run python src/scripts/smoke_test.py

# Check lint and formatting
lint:
    uv run ruff check .
    uv run ruff format --check .

# Auto-fix lint and re-format
fix:
    uv run ruff check --fix .
    uv run ruff format .

# ──────────────────────────────────────────────────────────────────
# data: ingestion and EDA
# ──────────────────────────────────────────────────────────────────

# Pull fresh CAISO demand + CAISO forecast + Open-Meteo weather
ingest:
    uv run src/pipelines/ingest.py run

# Pull a small (7-day) sample for development without burning quota
ingest-sample:
    uv run src/pipelines/ingest.py run --lookback_days 7

# ──────────────────────────────────────────────────────────────────
# train: model training and registration
# ──────────────────────────────────────────────────────────────────

# Run the full training pipeline (CV → final fit → MLflow register)
train:
    uv run src/pipelines/training.py run

# Start the local MLflow tracking server (UI at http://localhost:5000)
mlflow:
    uv run mlflow server --host 127.0.0.1 --port 5000

# ──────────────────────────────────────────────────────────────────
# serve: model serving and inference
# ──────────────────────────────────────────────────────────────────

# Serve the registered model locally on :8080
serve:
    uv run mlflow models serve -m models:/caiso-load-forecast/Production -p 8080 --no-conda

# Send a sample request to the locally served model
sample:
    uv run python src/scripts/sample_request.py

# ──────────────────────────────────────────────────────────────────
# monitor: closed-loop drift + performance tracking
# ──────────────────────────────────────────────────────────────────

# Run the monitoring pipeline (join actuals, compute metrics, drift)
monitor:
    uv run src/pipelines/monitoring.py run

# Launch the local Gradio dashboard
dashboard:
    uv run python space/app.py

# ──────────────────────────────────────────────────────────────────
# publish: push artifacts to Hugging Face
# ──────────────────────────────────────────────────────────────────

# Push the processed dataset to HF Hub
publish-dataset:
    uv run python src/scripts/publish_dataset.py

# Push the registered model to HF Hub
publish-model:
    uv run python src/scripts/publish_model.py

# Push the Gradio Space to HF Hub
publish-space:
    uv run python src/scripts/publish_space.py
