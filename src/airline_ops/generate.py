from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

from .config import AIRPORTS_PATH

CARRIERS = ["AA", "DL", "UA", "WN", "AS", "B6"]
DELAY_CAUSES = ["carrier", "weather", "nas", "late_aircraft", "security"]


@dataclass
class GenerationConfig:
    days: int = 30
    flights_per_day: int = 900
    seed: int = 42


def load_airports() -> pd.DataFrame:
    airports = pd.read_csv(AIRPORTS_PATH)
    required = {"IATA", "AIRPORT", "CITY", "STATE", "LATITUDE", "LONGITUDE"}
    missing = required - set(airports.columns)
    if missing:
        raise ValueError(f"Airport reference file is missing columns: {sorted(missing)}")
    return airports.dropna(subset=["IATA", "LATITUDE", "LONGITUDE"]).copy()


def _haversine_miles(lat1, lon1, lat2, lon2):
    radius = 3958.7613
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 2 * radius * np.arcsin(np.sqrt(a))


def generate_flights(config: GenerationConfig) -> pd.DataFrame:
    rng = np.random.default_rng(config.seed)
    airports = load_airports()
    total = config.days * config.flights_per_day
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = now - timedelta(days=config.days)

    origin_idx = rng.integers(0, len(airports), total)
    dest_idx = rng.integers(0, len(airports), total)
    same = origin_idx == dest_idx
    dest_idx[same] = (dest_idx[same] + 1) % len(airports)
    origins = airports.iloc[origin_idx].reset_index(drop=True)
    dests = airports.iloc[dest_idx].reset_index(drop=True)

    minute_offsets = rng.integers(0, config.days * 24 * 60, total)
    scheduled_departure = pd.to_datetime(start) + pd.to_timedelta(minute_offsets, unit="m")
    distance = _haversine_miles(
        origins.LATITUDE.to_numpy(), origins.LONGITUDE.to_numpy(),
        dests.LATITUDE.to_numpy(), dests.LONGITUDE.to_numpy(),
    ).round(0)
    scheduled_duration = np.maximum(45, distance / 500 * 60 + 35).round().astype(int)
    scheduled_arrival = scheduled_departure + pd.to_timedelta(scheduled_duration, unit="m")

    base_delay = rng.normal(4, 13, total)
    disruption = rng.random(total) < 0.16
    base_delay[disruption] += rng.gamma(2.2, 22, disruption.sum())
    hour = pd.Series(scheduled_departure).dt.hour.to_numpy()
    evening_peak = np.where((hour >= 16) & (hour <= 20), rng.normal(8, 5, total), 0)
    departure_delay = np.maximum(-15, base_delay + evening_peak).round().astype(int)

    cancel_prob = 0.012 + np.where(disruption, 0.028, 0)
    cancelled = rng.random(total) < cancel_prob
    arrival_delay = np.maximum(-25, departure_delay + rng.normal(-2, 8, total)).round().astype(int)

    actual_departure = pd.Series(scheduled_departure + pd.to_timedelta(departure_delay, unit="m")).mask(cancelled)
    actual_arrival = pd.Series(scheduled_arrival + pd.to_timedelta(arrival_delay, unit="m")).mask(cancelled)

    cause_weights = np.array([0.28, 0.17, 0.25, 0.28, 0.02])
    causes = rng.choice(DELAY_CAUSES, total, p=cause_weights)
    causes = np.where(arrival_delay >= 15, causes, "none")
    causes = np.where(cancelled, rng.choice(DELAY_CAUSES, total, p=cause_weights), causes)

    carrier = rng.choice(CARRIERS, total)
    flight_number = rng.integers(100, 9999, total)
    flight_id = [
        f"{carrier[i]}-{flight_number[i]}-{scheduled_departure[i].strftime('%Y%m%d%H%M')}-{i}"
        for i in range(total)
    ]

    df = pd.DataFrame({
        "flight_id": flight_id,
        "event_ts": scheduled_departure,
        "carrier": carrier,
        "flight_number": flight_number,
        "origin": origins.IATA.to_numpy(),
        "destination": dests.IATA.to_numpy(),
        "scheduled_departure": scheduled_departure,
        "actual_departure": actual_departure,
        "scheduled_arrival": scheduled_arrival,
        "actual_arrival": actual_arrival,
        "distance_miles": distance,
        "departure_delay_min": np.where(cancelled, np.nan, departure_delay),
        "arrival_delay_min": np.where(cancelled, np.nan, arrival_delay),
        "delay_cause": causes,
        "cancelled": cancelled,
        "status": np.where(cancelled, "cancelled", "completed"),
    })
    return df.sort_values("scheduled_departure").reset_index(drop=True)


def generate_realtime_batch(rows: int = 12, seed: int | None = None) -> pd.DataFrame:
    now = datetime.now(timezone.utc)
    cfg = GenerationConfig(days=1, flights_per_day=rows, seed=seed or int(now.timestamp()) % 100000)
    df = generate_flights(cfg)
    offsets = np.arange(rows) * 2
    df["scheduled_departure"] = pd.to_datetime(now) - pd.to_timedelta(offsets, unit="m")
    df["event_ts"] = pd.to_datetime(now)
    duration = np.maximum(45, (df["distance_miles"] / 500 * 60 + 35)).round()
    df["scheduled_arrival"] = df["scheduled_departure"] + pd.to_timedelta(duration, unit="m")
    df["actual_departure"] = df["scheduled_departure"] + pd.to_timedelta(df["departure_delay_min"].fillna(0), unit="m")
    df["actual_arrival"] = df["scheduled_arrival"] + pd.to_timedelta(df["arrival_delay_min"].fillna(0), unit="m")
    df.loc[df.cancelled, ["actual_departure", "actual_arrival"]] = pd.NaT
    return df
