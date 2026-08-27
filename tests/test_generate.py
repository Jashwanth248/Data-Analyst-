from src.airline_ops.generate import GenerationConfig, generate_flights


def test_generate_flights_has_expected_rows():
    df = generate_flights(GenerationConfig(days=2, flights_per_day=25, seed=7))
    assert len(df) == 50
    assert df["flight_id"].is_unique
    assert (df["origin"] != df["destination"]).all()


def test_cancelled_flights_have_no_actual_arrival():
    df = generate_flights(GenerationConfig(days=2, flights_per_day=100, seed=9))
    cancelled = df[df.cancelled]
    assert cancelled["actual_arrival"].isna().all()
    assert cancelled["actual_departure"].isna().all()
