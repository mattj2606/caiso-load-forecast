"""Closed-loop monitoring: join realized demand to logged predictions.

Runs hourly. For each prediction made >= forecast_horizon ago, pull the actual
realized demand from EIA, compute MAE/MAPE/pinball loss, compare against CAISO's
published forecast for the same hour. Emit a single drift score.
"""

from __future__ import annotations

from metaflow import Config, FlowSpec, card, step


class Monitoring(FlowSpec):
    config = Config("config", default="config/local.yml")

    @step
    def start(self):
        """Load predictions logged by the inference endpoint."""
        self.next(self.fetch_actuals)

    @step
    def fetch_actuals(self):
        """Pull realized demand for the prediction window from EIA."""
        self.next(self.compute_metrics)

    @card
    @step
    def compute_metrics(self):
        """MAPE/MAE/pinball loss for model + CAISO baseline. Relative improvement."""
        # from common.metrics import mape, pinball_loss
        self.next(self.detect_drift)

    @card
    @step
    def detect_drift(self):
        """PSI or KS on weather + demand distributions vs the training window."""
        self.next(self.end)

    @step
    def end(self):
        """Write a single row to data/monitoring/metrics.parquet per run."""


if __name__ == "__main__":
    Monitoring()
