-- Partitioning is OFF by default: the BigQuery sandbox expires partitions
-- older than 60 days (by partition date), silently deleting historic sales.
-- With billing enabled, set partition_fct_sales: true in dbt_project.yml, and
-- check the dataset no longer has a default partition expiration.
{{
    config(
        partition_by=(
            {"field": "transfer_date", "data_type": "date", "granularity": "month"}
            if var("partition_fct_sales") else none
        ),
        cluster_by=["district", "postcode"]
    )
}}

-- One row per transaction.

select
    transaction_id,
    transfer_date,
    price,
    {{ dbt_utils.generate_surrogate_key(['property_type', 'is_new_build', 'tenure']) }}
        as property_key,
    postcode,
    is_standard_sale,
    -- As recorded at the time of sale; dim_location holds the latest values.
    town_city,
    district,
    county
from {{ ref('stg_price_paid') }}
