# Data Dictionary

## `fact_flights`

| Column | Meaning |
|---|---|
| flight_id | Unique operational flight identifier |
| event_ts | Event observation timestamp |
| carrier | Airline carrier code |
| flight_number | Flight number |
| origin | Origin IATA airport code |
| destination | Destination IATA airport code |
| scheduled_departure | Planned departure timestamp |
| actual_departure | Actual departure; null if cancelled |
| scheduled_arrival | Planned arrival timestamp |
| actual_arrival | Actual arrival; null if cancelled |
| distance_miles | Approximate great-circle route distance |
| departure_delay_min | Departure delay in minutes |
| arrival_delay_min | Arrival delay in minutes |
| delay_cause | Primary simulated delay cause |
| cancelled | Cancellation indicator |
| status | completed / cancelled |

## Derived fields

| Field | Meaning |
|---|---|
| flight_date | Scheduled departure date |
| departure_hour | Scheduled departure hour |
| route | `ORIGIN → DESTINATION` |
| on_time_flag | Completed and arrival delay < 15 min |
| severe_delay_flag | Completed and arrival delay ≥ 60 min |
| performance_bucket | Early / On Time / Delayed / Severely Delayed / Cancelled |
