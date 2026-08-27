# Metric Definitions

The analytical layer keeps metric definitions centralized so dashboards and exports do not implement conflicting business logic.

## On-time rate

A completed flight is on time when `arrival_delay_min < 15`.

`on_time_rate = on_time_completed_flights / completed_flights`

## Cancellation rate

`cancellation_rate = cancelled_flights / scheduled_flights`

## Severe delay rate

A severe delay is a completed flight with `arrival_delay_min >= 60`.

## Route delay burden

Sum of positive arrival-delay minutes for completed flights. This measures operational impact in addition to average performance.

## P90 route delay

The 90th percentile of arrival delay for completed flights. P90 is included because a route can have an acceptable mean while still producing a poor passenger experience in the tail of the distribution.

## Route reliability score

A 0–100 operational score derived from P90 arrival delay, cancellation rate, and severe-delay rate. Higher is better. The score is intended for relative prioritization, not as an industry standard.

## Airport disruption score

A weighted composite of positive arrival delay, cancellation rate, and severe-delay rate. Higher values identify airports under stronger operational pressure. The weighting is documented and deliberately transparent so it can be adjusted by domain stakeholders.
