"""MLflow PythonModel wrapper for serving the trained quantile forecaster.

Loads one LightGBM booster per quantile and returns p10/p50/p90 forecasts for
a target timestamp given an input frame of features.
"""

from __future__ import annotations

from typing import Any

import mlflow.pyfunc
import pandas as pd


class LoadForecastModel(mlflow.pyfunc.PythonModel):
    def load_context(self, context: Any) -> None:  # noqa: ANN401
        """Load one booster per quantile from the MLflow artifacts dir."""
        # self.boosters = {q: lgb.Booster(model_file=context.artifacts[f'q{q}']) ...}
        self.boosters: dict[float, Any] = {}

    def predict(
        self,
        context: Any,  # noqa: ANN401, ARG002
        model_input: pd.DataFrame,
    ) -> pd.DataFrame:
        """Return a frame indexed by target timestamp with columns p10/p50/p90."""
        return pd.DataFrame(
            {q: booster.predict(model_input) for q, booster in self.boosters.items()},
        )
