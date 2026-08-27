-- Replace PROJECT.DATASET with your target BigQuery project/dataset.

CREATE OR REPLACE TABLE `PROJECT.DATASET.daily_flight_kpis`
PARTITION BY flight_date
CLUSTER BY carrier AS
SELECT
  DATE(scheduled_departure) AS flight_date,
  carrier,
  COUNT(*) AS scheduled_flights,
  COUNTIF(cancelled) AS cancelled_flights,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(cancelled), COUNT(*)), 2) AS cancellation_rate_pct,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(NOT cancelled AND arrival_delay_min < 15), COUNTIF(NOT cancelled)), 2) AS on_time_rate_pct,
  ROUND(AVG(IF(NOT cancelled, arrival_delay_min, NULL)), 2) AS avg_arrival_delay_min,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(NOT cancelled AND arrival_delay_min >= 60), COUNTIF(NOT cancelled)), 2) AS severe_delay_rate_pct
FROM `PROJECT.DATASET.fact_flights`
GROUP BY flight_date, carrier;

CREATE OR REPLACE TABLE `PROJECT.DATASET.airport_performance`
CLUSTER BY airport AS
SELECT
  origin AS airport,
  COUNT(*) AS flights,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(NOT cancelled AND arrival_delay_min < 15), COUNTIF(NOT cancelled)), 2) AS on_time_rate_pct,
  ROUND(AVG(IF(NOT cancelled, arrival_delay_min, NULL)), 2) AS avg_arrival_delay_min,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(cancelled), COUNT(*)), 2) AS cancellation_rate_pct
FROM `PROJECT.DATASET.fact_flights`
GROUP BY airport;
