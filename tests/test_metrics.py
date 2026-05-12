import numpy as np
import pytest

from common.metrics import average_pinball_loss, mae, mape, pinball_loss


def test_mape_zero_when_perfect():
    y = np.array([100.0, 200.0, 300.0])
    assert mape(y, y) == 0.0


def test_mae_zero_when_perfect():
    y = np.array([1.0, 2.0, 3.0])
    assert mae(y, y) == 0.0


def test_pinball_loss_zero_when_perfect():
    y = np.array([10.0, 20.0, 30.0])
    assert pinball_loss(y, y, quantile=0.5) == 0.0


def test_pinball_loss_asymmetric():
    """Underprediction at q=0.9 should be penalized more than overprediction."""
    y = np.array([100.0])
    under = pinball_loss(y, np.array([90.0]), quantile=0.9)
    over = pinball_loss(y, np.array([110.0]), quantile=0.9)
    assert under > over


def test_pinball_loss_rejects_invalid_quantile():
    y = np.array([1.0])
    with pytest.raises(ValueError, match="quantile must be"):
        pinball_loss(y, y, quantile=1.5)


def test_average_pinball_loss_averages_correctly():
    y = np.array([10.0, 20.0])
    preds = {0.1: y, 0.5: y, 0.9: y}
    assert average_pinball_loss(y, preds) == 0.0
