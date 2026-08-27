from pathlib import Path
from src.airline_ops.generate import GenerationConfig, generate_flights
from src.airline_ops.warehouse import initialize_database, query_df


def test_kpi_views_build(tmp_path: Path):
    db = tmp_path / "test.duckdb"
    df = generate_flights(GenerationConfig(days=2, flights_per_day=100, seed=13))
    initialize_database(df, db)
    result = query_df("SELECT COUNT(*) n FROM mart_flight_performance", db)
    assert result.iloc[0]["n"] == 200
