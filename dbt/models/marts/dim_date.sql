with dates as (

    select distinct date_of_transfer::date as date_day
    from {{ ref('int_price_paid_deduped') }}

)

select
    date_day,
    extract(year from date_day)::int as year,
    extract(month from date_day)::int as month,
    extract(quarter from date_day)::int as quarter,
    to_char(date_day, 'Month') as month_name,
    extract(dow from date_day)::int as day_of_week

from dates
