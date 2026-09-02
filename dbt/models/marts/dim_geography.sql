with geo as (

    select distinct
        postcode,
        town_city,
        district,
        county
    from {{ ref('int_price_paid_deduped') }}

)

select
    {{ dbt_utils.generate_surrogate_key(['postcode', 'town_city', 'district', 'county']) }} as geography_key,
    postcode,
    town_city,
    district,
    county

from geo
