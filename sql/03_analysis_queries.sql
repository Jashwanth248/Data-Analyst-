-- Executive KPI snapshot
SELECT COUNT(*) AS scheduled_flights,
  ROUND(100 * AVG(CASE WHEN NOT cancelled AND arrival_delay_min < 15 THEN 1 ELSE 0 END), 2) AS on_time_rate_pct,
  ROUND(AVG(CASE WHEN NOT cancelled THEN arrival_delay_min END), 2) AS avg_arrival_delay_min,
  ROUND(100 * AVG(CASE WHEN cancelled THEN 1 ELSE 0 END), 2) AS cancellation_rate_pct
FROM mart_flight_performance;

-- Routes creating the largest total delay burden
SELECT route, flights, total_delay_minutes, avg_arrival_delay_min, on_time_rate_pct
FROM mart_route_performance
WHERE flights >= 20
ORDER BY total_delay_minutes DESC
LIMIT 15;

-- Delay causes
SELECT delay_cause, COUNT(*) affected_flights, ROUND(AVG(arrival_delay_min), 1) avg_arrival_delay_min
FROM mart_flight_performance
WHERE delay_cause <> 'none' AND NOT cancelled
GROUP BY delay_cause
ORDER BY affected_flights DESC;

-- Hour-of-day effect
SELECT departure_hour, COUNT(*) flights, ROUND(AVG(arrival_delay_min), 1) avg_arrival_delay_min,
  ROUND(100 * AVG(CASE WHEN arrival_delay_min < 15 THEN 1 ELSE 0 END), 1) on_time_rate_pct
FROM mart_flight_performance
WHERE NOT cancelled
GROUP BY departure_hour ORDER BY departure_hour;
