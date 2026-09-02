with staged as (

    select * from {{ ref('stg_price_paid') }}

),

ranked as (

    select
        *,
        row_number() over (
            partition by transaction_id
            order by date_of_transfer asc
        ) as row_num

    from staged

),

deduped as (

    select *
    from ranked
    where row_num = 1

)

select
    transaction_id,
    price,
    date_of_transfer,
    postcode,
    property_type,
    is_new_build,
    duration,
    paon,
    saon,
    street,
    locality,
    town_city,
    district,
    county,
    ppd_category_type,
    record_status

from deduped
