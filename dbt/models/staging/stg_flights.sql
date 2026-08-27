with source as (
    select * from {{ source('operations', 'fact_flights') }}
),
cleaned as (
    select
        cast(flight_id as varchar) as flight_id,
        cast(event_ts as timestamptz) as event_ts,
        upper(trim(carrier)) as carrier,
        cast(flight_number as integer) as flight_number,
        upper(trim(origin)) as origin,
        upper(trim(destination)) as destination,
        cast(scheduled_departure as timestamptz) as scheduled_departure,
        cast(actual_departure as timestamptz) as actual_departure,
        cast(scheduled_arrival as timestamptz) as scheduled_arrival,
        cast(actual_arrival as timestamptz) as actual_arrival,
        cast(distance_miles as double) as distance_miles,
        cast(departure_delay_min as double) as departure_delay_min,
        cast(arrival_delay_min as double) as arrival_delay_min,
        lower(trim(delay_cause)) as delay_cause,
        cast(cancelled as boolean) as cancelled,
        lower(trim(status)) as status,
        cast(scheduled_departure as date) as flight_date,
        extract(hour from scheduled_departure) as departure_hour,
        upper(trim(origin)) || ' → ' || upper(trim(destination)) as route,
        case when not cancelled and arrival_delay_min < 15 then 1 else 0 end as on_time_flag,
        case when not cancelled and arrival_delay_min >= 60 then 1 else 0 end as severe_delay_flag
    from source
)
select * from cleaned
