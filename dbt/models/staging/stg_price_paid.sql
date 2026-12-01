-- One row per transaction: cleaned, typed and decoded. No filtering or joins.

with source as (

    select * from {{ source('raw', 'price_paid') }}

),

-- Trim every text column and turn empty strings into NULL.
cleaned as (

    select
        nullif(trim(transaction_id), '') as transaction_id,
        nullif(trim(price), '') as price,
        nullif(trim(date_of_transfer), '') as date_of_transfer,
        nullif(trim(postcode), '') as postcode,
        nullif(trim(property_type), '') as property_type,
        nullif(trim(old_new), '') as old_new,
        nullif(trim(duration), '') as duration,
        nullif(trim(paon), '') as paon,
        nullif(trim(saon), '') as saon,
        nullif(trim(street), '') as street,
        nullif(trim(locality), '') as locality,
        nullif(trim(town_city), '') as town_city,
        nullif(trim(district), '') as district,
        nullif(trim(county), '') as county,
        nullif(trim(ppd_category_type), '') as ppd_category_type,
        nullif(trim(record_status), '') as record_status
    from source

)

select
    transaction_id,

    -- SAFE_ functions return NULL instead of failing on bad input;
    -- the not_null tests then catch any such rows.
    safe_cast(price as int64) as price,
    date(safe.parse_datetime('%Y-%m-%d %H:%M', date_of_transfer)) as transfer_date,

    postcode,

    property_type,
    case property_type
        when 'D' then 'detached'
        when 'S' then 'semi-detached'
        when 'T' then 'terraced'
        when 'F' then 'flat/maisonette'
        when 'O' then 'other'
    end as property_type_label,

    old_new,
    case old_new
        when 'Y' then true
        when 'N' then false
    end as is_new_build,

    duration,
    case duration
        when 'F' then 'freehold'
        when 'L' then 'leasehold'
        else 'unknown'
    end as tenure,

    ppd_category_type,
    ppd_category_type = 'A' as is_standard_sale,

    record_status,

    paon,
    saon,
    street,
    locality,
    town_city,
    district,
    county

from cleaned
