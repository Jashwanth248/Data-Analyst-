CREATE OR REPLACE VIEW mart_flight_performance AS
SELECT
    f.*,
    CAST(scheduled_departure AS DATE) AS flight_date,
    EXTRACT('hour' FROM scheduled_departure) AS departure_hour,
    origin || ' → ' || destination AS route,
    CASE WHEN NOT cancelled AND arrival_delay_min < 15 THEN 1 ELSE 0 END AS on_time_flag,
    CASE WHEN NOT cancelled AND arrival_delay_min >= 60 THEN 1 ELSE 0 END AS severe_delay_flag,
    CASE
        WHEN cancelled THEN 'Cancelled'
        WHEN arrival_delay_min < 0 THEN 'Early'
        WHEN arrival_delay_min < 15 THEN 'On Time'
        WHEN arrival_delay_min < 60 THEN 'Delayed'
        ELSE 'Severely Delayed'
    END AS performance_bucket
FROM fact_flights f;

CREATE OR REPLACE VIEW mart_daily_kpis AS
SELECT flight_date,
    COUNT(*) AS scheduled_flights,
    SUM(CASE WHEN cancelled THEN 1 ELSE 0 END) AS cancelled_flights,
    ROUND(100.0 * AVG(CASE WHEN cancelled THEN 1 ELSE 0 END), 2) AS cancellation_rate_pct,
    ROUND(100.0 * AVG(CASE WHEN NOT cancelled AND arrival_delay_min < 15 THEN 1 ELSE 0 END), 2) AS on_time_rate_pct,
    ROUND(AVG(CASE WHEN NOT cancelled THEN arrival_delay_min END), 2) AS avg_arrival_delay_min,
    ROUND(100.0 * AVG(CASE WHEN NOT cancelled AND arrival_delay_min >= 60 THEN 1 ELSE 0 END), 2) AS severe_delay_rate_pct
FROM mart_flight_performance GROUP BY flight_date;

CREATE OR REPLACE VIEW mart_route_performance AS
SELECT route, origin, destination, COUNT(*) AS flights,
    ROUND(AVG(CASE WHEN NOT cancelled THEN arrival_delay_min END), 2) AS avg_arrival_delay_min,
    ROUND(SUM(CASE WHEN NOT cancelled THEN GREATEST(arrival_delay_min, 0) ELSE 0 END), 0) AS total_delay_minutes,
    ROUND(100.0 * AVG(CASE WHEN NOT cancelled AND arrival_delay_min < 15 THEN 1 ELSE 0 END), 2) AS on_time_rate_pct,
    ROUND(100.0 * AVG(CASE WHEN cancelled THEN 1 ELSE 0 END), 2) AS cancellation_rate_pct
FROM mart_flight_performance GROUP BY route, origin, destination;
