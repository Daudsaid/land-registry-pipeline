with deduped as (

    select * from {{ ref('int_price_paid_deduped') }}

)

select
    d.transaction_id,
    d.price,
    d.date_of_transfer::date as date_day,
    d.property_type as property_type_key,
    {{ dbt_utils.generate_surrogate_key(['d.postcode', 'd.town_city', 'd.district', 'd.county']) }} as geography_key,
    d.is_new_build,
    d.duration,
    d.paon,
    d.saon,
    d.street,
    d.ppd_category_type

from deduped d
