"""Train probabilistic LightGBM with TimeSeriesSplit CV and register to MLflow.

Methodology references:
- Hong & Fan (2016): probabilistic load forecasting evaluation (pinball loss).
- Sprangers et al. (2023): probabilistic LightGBM with quantile objective.
- Gaillard et al. (2016): winning GEFCom2014 quantile-regression approach.
"""

from __future__ import annotations

from metaflow import Config, FlowSpec, card, current, step


class Training(FlowSpec):
    """Time-series CV + final fit + MLflow registry."""

    config = Config("config", default="config/local.yml")

    @card
    @step
    def start(self):
        """Load merged parquet, set up MLflow run."""
        import mlflow

        mlflow.set_experiment("caiso-load-forecast")
        self.mlflow_run_id = mlflow.start_run(run_name=current.run_id).info.run_id
        mlflow.end_run()
        self.next(self.build_features)

    @step
    def build_features(self):
        """Apply calendar + weather + lag + rolling features."""
        # TODO: read data/raw/, call common.features.*
        self.next(self.cross_validate)

    @card
    @step
    def cross_validate(self):
        """TimeSeriesSplit with a gap = forecast horizon. No random KFold here."""
        # from sklearn.model_selection import TimeSeriesSplit
        # for train_idx, val_idx in TimeSeriesSplit(n_splits=..., gap=...).split(X):
        #     fit lightgbm with objective='quantile' for each q in [0.1, 0.5, 0.9]
        #     compute pinball loss, MAPE, MAE
        self.cv_scores = {}
        self.next(self.train_final)

    @card
    @step
    def train_final(self):
        """Refit on full training set after CV selection."""
        # one LightGBM booster per quantile in self.config.model.quantiles
        self.next(self.evaluate_vs_baseline)

    @card
    @step
    def evaluate_vs_baseline(self):
        """Headline result: MAPE vs CAISO's published day-ahead forecast."""
        # join model predictions with CAISO forecast on the holdout window
        # log MAPE_model, MAPE_caiso, relative_improvement to MLflow
        self.next(self.register)

    @step
    def register(self):
        """Register the model in the MLflow registry if it beats the baseline."""
        # mlflow.pyfunc.log_model(..., registered_model_name='caiso-load-forecast')
        self.next(self.end)

    @step
    def end(self):
        pass


if __name__ == "__main__":
    Training()
