select
    flight_date,
    count(*) as scheduled_flights,
    sum(case when cancelled then 1 else 0 end) as cancelled_flights,
    round(100.0 * avg(case when cancelled then 1 else 0 end), 2) as cancellation_rate_pct,
    round(100.0 * avg(case when not cancelled and arrival_delay_min < 15 then 1 else 0 end), 2) as on_time_rate_pct,
    round(avg(case when not cancelled then arrival_delay_min end), 2) as avg_arrival_delay_min,
    round(100.0 * avg(case when not cancelled and arrival_delay_min >= 60 then 1 else 0 end), 2) as severe_delay_rate_pct
from {{ ref('stg_flights') }}
group by 1
