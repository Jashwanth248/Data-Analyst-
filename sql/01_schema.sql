CREATE TABLE IF NOT EXISTS fact_flights (
    flight_id VARCHAR PRIMARY KEY,
    event_ts TIMESTAMPTZ,
    carrier VARCHAR,
    flight_number INTEGER,
    origin VARCHAR,
    destination VARCHAR,
    scheduled_departure TIMESTAMPTZ,
    actual_departure TIMESTAMPTZ,
    scheduled_arrival TIMESTAMPTZ,
    actual_arrival TIMESTAMPTZ,
    distance_miles DOUBLE,
    departure_delay_min DOUBLE,
    arrival_delay_min DOUBLE,
    delay_cause VARCHAR,
    cancelled BOOLEAN,
    status VARCHAR
);

CREATE TABLE IF NOT EXISTS dim_airports (
    iata VARCHAR PRIMARY KEY,
    airport VARCHAR,
    city VARCHAR,
    state VARCHAR,
    country VARCHAR,
    latitude DOUBLE,
    longitude DOUBLE
);
