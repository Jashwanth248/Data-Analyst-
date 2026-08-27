with route_metrics as (
    select
        route,
        origin,
        destination,
        count(*) as scheduled_flights,
        round(median(arrival_delay_min) filter (where not cancelled), 2) as median_arrival_delay_min,
        round(quantile_cont(arrival_delay_min, 0.90) filter (where not cancelled), 2) as p90_arrival_delay_min,
        round(100.0 * avg(case when cancelled then 1 else 0 end), 2) as cancellation_rate_pct,
        round(100.0 * avg(case when not cancelled and arrival_delay_min >= 60 then 1 else 0 end), 2) as severe_delay_rate_pct,
        round(sum(case when not cancelled then greatest(arrival_delay_min, 0) else 0 end), 0) as total_delay_minutes
    from {{ ref('stg_flights') }}
    group by 1,2,3
)
select
    *,
    round(greatest(0, 100 - greatest(p90_arrival_delay_min, 0) * 0.45 - cancellation_rate_pct * 4 - severe_delay_rate_pct * 1.5), 2) as reliability_score
from route_metrics
