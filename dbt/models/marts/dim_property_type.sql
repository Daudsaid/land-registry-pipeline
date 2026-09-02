select
    property_type as property_type_key,
    case property_type
        when 'D' then 'Detached'
        when 'S' then 'Semi-Detached'
        when 'T' then 'Terraced'
        when 'F' then 'Flat'
        when 'O' then 'Other'
    end as property_type_label

from (select distinct property_type from {{ ref('int_price_paid_deduped') }}) as p
