# Flight Operations Data Contract

## Grain

One row represents one scheduled flight operation observed by the analytics platform.

## Required fields

`flight_id`, `event_ts`, `carrier`, `flight_number`, `origin`, `destination`, `scheduled_departure`, `scheduled_arrival`, `cancelled`, and `status`.

## Rules

- `flight_id` is non-null and unique.
- Origin and destination are three-character airport codes and must differ.
- Scheduled arrival occurs after scheduled departure.
- Completed flights must have arrival-delay values in a plausible analytical range.
- Cancelled flights may have null actual departure/arrival timestamps.
- Event timestamps are stored separately from scheduled operational timestamps.

## Quality dimensions

| Dimension | Check |
|---|---|
| Uniqueness | no duplicate `flight_id` |
| Completeness | required operational fields populated |
| Validity | valid airport-code format and timestamp order |
| Consistency | cancellation/status logic is coherent |
| Freshness | real-time events are monitored against an ingestion SLA |
| Referential integrity | airport codes map to the airport dimension |

Invalid records should be rejected before the curated analytical layer. In a cloud deployment, rejected events would be written to a dead-letter topic/table with the validation reason.
