-- One row per calendar day between the first and last transfer date.

with bounds as (

    select
        min(transfer_date) as min_date,
        max(transfer_date) as max_date
    from {{ ref('stg_price_paid') }}

),

days as (

    select date_day
    from bounds,
        unnest(generate_date_array(min_date, max_date)) as date_day

)

select
    date_day,
    extract(year from date_day) as year,
    extract(quarter from date_day) as quarter,
    extract(month from date_day) as month,
    format_date('%B', date_day) as month_name,
    format_date('%Y-%m', date_day) as year_month,
    extract(dayofweek from date_day) as day_of_week  -- 1 = Sunday ... 7 = Saturday
from days
