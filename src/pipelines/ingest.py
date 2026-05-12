"""Ingest hourly CAISO demand, CAISO day-ahead forecast, and Open-Meteo weather."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from metaflow import Config, FlowSpec, Parameter, step

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


class Ingest(FlowSpec):
    """Pulls fresh data and writes partitioned parquet under data/raw/."""

    config = Config("config", default="config/local.yml")
    lookback_days = Parameter("lookback_days", default=730)

    @step
    def start(self):
        self.end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
        self.start_ts = self.end - timedelta(days=self.lookback_days)
        self.next(self.fetch_demand, self.fetch_forecast, self.fetch_weather)

    @step
    def fetch_demand(self):
        """Pull realized hourly demand from EIA."""
        from common.data import EIAClient  # noqa: F401

        self.demand = None  # TODO: client.fetch_demand(...)
        self.next(self.join)

    @step
    def fetch_forecast(self):
        """Pull CAISO's published day-ahead forecast — the baseline to beat."""
        from common.data import EIAClient  # noqa: F401

        self.caiso_forecast = None  # TODO: client.fetch_day_ahead_forecast(...)
        self.next(self.join)

    @step
    def fetch_weather(self):
        """Pull Open-Meteo historical weather for each load city."""
        from common.data import OpenMeteoClient  # noqa: F401

        self.weather = None  # TODO: client.fetch_historical(...)
        self.next(self.join)

    @step
    def join(self, inputs):
        self.merge_artifacts(inputs)
        self.next(self.persist)

    @step
    def persist(self):
        """Write merged frame to data/raw/year=YYYY/part.parquet."""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        # TODO: write self.demand.merge(self.weather).merge(self.caiso_forecast)
        self.next(self.end)

    @step
    def end(self):
        pass


if __name__ == "__main__":
    Ingest()
