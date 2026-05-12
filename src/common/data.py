"""Data clients for EIA (demand + CAISO forecast) and Open-Meteo (weather).

EIA reference:
    https://www.eia.gov/opendata/browser/electricity/rto/region-data
Open-Meteo reference:
    https://open-meteo.com/en/docs/historical-weather-api
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime

import httpx
import pandas as pd

EIA_BASE_URL = os.getenv("EIA_BASE_URL", "https://api.eia.gov/v2")
OPEN_METEO_BASE_URL = os.getenv(
    "OPEN_METEO_BASE_URL",
    "https://archive-api.open-meteo.com/v1/archive",
)


@dataclass(frozen=True)
class City:
    name: str
    lat: float
    lon: float
    weight: float


class EIAClient:
    """Pulls hourly demand and CAISO's published day-ahead forecast."""

    def __init__(self, api_key: str | None = None, timeout: float = 30.0) -> None:
        key = api_key or os.environ.get("EIA_API_KEY", "")
        if not key:
            msg = "EIA_API_KEY is not set. Register at eia.gov/opendata/register.php"
            raise RuntimeError(msg)
        self.api_key = key
        self._client = httpx.Client(timeout=timeout)

    def _fetch_series(
        self,
        ba: str,
        series_type: str,
        start: datetime,
        end: datetime,
    ) -> pd.DataFrame:
        """series_type: 'D' for demand, 'DF' for day-ahead forecast."""
        url = f"{EIA_BASE_URL}/electricity/rto/region-data/data/"
        params = {
            "api_key": self.api_key,
            "frequency": "hourly",
            "data[0]": "value",
            "facets[respondent][]": ba,
            "facets[type][]": series_type,
            "start": start.strftime("%Y-%m-%dT%H"),
            "end": end.strftime("%Y-%m-%dT%H"),
            "sort[0][column]": "period",
            "sort[0][direction]": "asc",
            "length": 5000,
        }
        resp = self._client.get(url, params=params)
        resp.raise_for_status()
        rows = resp.json()["response"]["data"]
        df = pd.DataFrame(rows)
        if df.empty:
            return df
        df["timestamp"] = pd.to_datetime(df["period"], utc=True)
        df["value"] = pd.to_numeric(df["value"])
        return df[["timestamp", "value"]].rename(columns={"value": f"eia_{series_type.lower()}"})

    def fetch_demand(self, ba: str, start: datetime, end: datetime) -> pd.DataFrame:
        """Hourly realized demand (MWh) for the given balancing authority."""
        return self._fetch_series(ba, "D", start, end)

    def fetch_day_ahead_forecast(
        self,
        ba: str,
        start: datetime,
        end: datetime,
    ) -> pd.DataFrame:
        """CAISO's published day-ahead forecast (MWh) — the baseline to beat."""
        return self._fetch_series(ba, "DF", start, end)


class OpenMeteoClient:
    """Pulls historical hourly weather. No API key required."""

    def __init__(self, timeout: float = 30.0) -> None:
        self._client = httpx.Client(timeout=timeout)

    def fetch_historical(
        self,
        city: City,
        start: datetime,
        end: datetime,
        hourly_vars: tuple[str, ...] = (
            "temperature_2m",
            "dew_point_2m",
            "wind_speed_10m",
        ),
    ) -> pd.DataFrame:
        params = {
            "latitude": city.lat,
            "longitude": city.lon,
            "start_date": start.strftime("%Y-%m-%d"),
            "end_date": end.strftime("%Y-%m-%d"),
            "hourly": ",".join(hourly_vars),
            "timezone": "UTC",
        }
        resp = self._client.get(OPEN_METEO_BASE_URL, params=params)
        resp.raise_for_status()
        hourly = resp.json()["hourly"]
        df = pd.DataFrame(hourly)
        df["timestamp"] = pd.to_datetime(df["time"], utc=True)
        df["city"] = city.name
        return df.drop(columns=["time"])


def population_weighted_weather(
    per_city: dict[str, pd.DataFrame],
    cities: list[City],
    value_cols: tuple[str, ...] = (
        "temperature_2m",
        "dew_point_2m",
        "wind_speed_10m",
    ),
) -> pd.DataFrame:
    """Combine per-city weather into a single load-area-weighted series."""
    weights = {c.name: c.weight for c in cities}
    total_w = sum(weights.values())
    weights = {k: v / total_w for k, v in weights.items()}

    out: pd.DataFrame | None = None
    for name, df in per_city.items():
        w = weights[name]
        scaled = df.set_index("timestamp")[list(value_cols)] * w
        out = scaled if out is None else out.add(scaled, fill_value=0)
    return out.reset_index() if out is not None else pd.DataFrame()
