-- Junk dimension: every property_type x is_new_build x tenure combination seen.

with combinations as (

    select distinct
        property_type,
        property_type_label,
        is_new_build,
        tenure
    from {{ ref('stg_price_paid') }}

)

select
    -- fct_sales builds the same hash from the same columns, in the same order.
    {{ dbt_utils.generate_surrogate_key(['property_type', 'is_new_build', 'tenure']) }}
        as property_key,
    property_type,
    property_type_label,
    is_new_build,
    tenure
from combinations
