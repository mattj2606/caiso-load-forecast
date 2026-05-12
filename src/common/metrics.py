"""Evaluation metrics for point and probabilistic load forecasts."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.floating]


def mape(y_true: Array, y_pred: Array) -> float:
    """Mean Absolute Percentage Error, expressed as a percentage."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    return float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100)


def mae(y_true: Array, y_pred: Array) -> float:
    """Mean Absolute Error in the same units as y_true."""
    return float(np.mean(np.abs(np.asarray(y_true) - np.asarray(y_pred))))


def pinball_loss(y_true: Array, y_pred: Array, quantile: float) -> float:
    """Pinball loss at a single quantile. Lower is better."""
    if not 0 < quantile < 1:
        msg = f"quantile must be in (0, 1), got {quantile}"
        raise ValueError(msg)
    diff = np.asarray(y_true) - np.asarray(y_pred)
    return float(np.mean(np.maximum(quantile * diff, (quantile - 1) * diff)))


def average_pinball_loss(
    y_true: Array,
    y_pred_quantiles: dict[float, Array],
) -> float:
    """Mean pinball loss across a dict of {quantile: predictions}."""
    return float(
        np.mean([pinball_loss(y_true, pred, q) for q, pred in y_pred_quantiles.items()]),
    )
