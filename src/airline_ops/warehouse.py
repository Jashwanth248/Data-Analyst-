from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from .config import AIRPORTS_PATH, DB_PATH

SCHEMA_SQL = Path(__file__).resolve().parents[2] / "sql" / "01_schema.sql"
MARTS_SQL = Path(__file__).resolve().parents[2] / "sql" / "02_marts.sql"


def connect(path: Path = DB_PATH):
    return duckdb.connect(str(path))


def initialize_database(flights: pd.DataFrame, path: Path = DB_PATH) -> None:
    airports = pd.read_csv(AIRPORTS_PATH)
    with connect(path) as con:
        con.execute(SCHEMA_SQL.read_text())
        con.register("flights_df", flights)
        con.register("airports_df", airports)
        con.execute("DELETE FROM fact_flights")
        con.execute("DELETE FROM dim_airports")
        con.execute("INSERT INTO fact_flights SELECT * FROM flights_df")
        con.execute("INSERT INTO dim_airports SELECT IATA, AIRPORT, CITY, STATE, COUNTRY, LATITUDE, LONGITUDE FROM airports_df")
        con.execute(MARTS_SQL.read_text())


def append_flights(flights: pd.DataFrame, path: Path = DB_PATH) -> None:
    with connect(path) as con:
        con.register("batch_df", flights)
        con.execute("INSERT OR REPLACE INTO fact_flights SELECT * FROM batch_df")
        con.execute(MARTS_SQL.read_text())


def query_df(sql: str, path: Path = DB_PATH) -> pd.DataFrame:
    with connect(path) as con:
        return con.execute(sql).df()
