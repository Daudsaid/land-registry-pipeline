with source as (

    select * from {{ source('raw', 'price_paid') }}

),

cleaned as (

    select
        transaction_id,
        cast(price as bigint) as price,
        cast(date_of_transfer as timestamp) as date_of_transfer,
        nullif(trim(postcode), '') as postcode,
        property_type,
        case old_new when 'Y' then true when 'N' then false end as is_new_build,
        case duration when 'F' then 'freehold' when 'L' then 'leasehold' end as duration,
        paon,
        nullif(trim(saon), '') as saon,
        street,
        nullif(trim(locality), '') as locality,
        town_city,
        district,
        county,
        ppd_category_type,
        record_status

    from source

)

select * from cleaned
