from src.airline_ops.generate import GenerationConfig, generate_flights
from src.airline_ops.quality import validate_frame


def test_generated_data_passes_quality():
    df = generate_flights(GenerationConfig(days=2, flights_per_day=100, seed=11))
    checks = validate_frame(df)
    assert checks
    assert all(c["passed"] for c in checks)
