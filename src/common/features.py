"""Feature engineering for hourly load forecasting.

Feature choices follow Sprangers et al. (2023) and Hong & Fan (2016): calendar,
weather (with lags), and target lags at hourly/daily/weekly horizons.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar


def add_calendar_features(df: pd.DataFrame, ts_col: str = "timestamp") -> pd.DataFrame:
    """Hour, day-of-week, month, weekend flag, US federal holiday flag."""
    out = df.copy()
    ts = pd.to_datetime(out[ts_col])
    out["hour"] = ts.dt.hour
    out["dow"] = ts.dt.dayofweek
    out["month"] = ts.dt.month
    out["is_weekend"] = (ts.dt.dayofweek >= 5).astype("int8")

    holidays = USFederalHolidayCalendar().holidays(start=ts.min(), end=ts.max())
    out["is_holiday"] = ts.dt.normalize().isin(holidays).astype("int8")
    return out


def add_lag_features(
    df: pd.DataFrame,
    target_col: str,
    lags_hours: list[int],
) -> pd.DataFrame:
    """Lagged copies of the target, sorted by timestamp."""
    out = df.copy()
    for lag in lags_hours:
        out[f"{target_col}_lag_{lag}h"] = out[target_col].shift(lag)
    return out


def add_rolling_features(
    df: pd.DataFrame,
    target_col: str,
    windows_hours: list[int],
) -> pd.DataFrame:
    """Rolling mean and std, computed on lagged target to avoid leakage."""
    out = df.copy()
    shifted = out[target_col].shift(1)
    for w in windows_hours:
        out[f"{target_col}_rollmean_{w}h"] = shifted.rolling(w).mean()
        out[f"{target_col}_rollstd_{w}h"] = shifted.rolling(w).std()
    return out


def add_temperature_features(
    df: pd.DataFrame,
    temp_col: str = "temperature_c",
) -> pd.DataFrame:
    """Heating/cooling degree hours — the standard nonlinear weather transform."""
    out = df.copy()
    t = out[temp_col]
    out["hdh"] = np.maximum(18.0 - t, 0)
    out["cdh"] = np.maximum(t - 22.0, 0)
    return out
