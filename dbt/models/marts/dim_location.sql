-- One row per postcode, described as it was at that postcode's latest sale.
-- Sales with no postcode have no row here.

select
    postcode,
    town_city,
    district,
    county,
    transfer_date as latest_transfer_date
from {{ ref('stg_price_paid') }}
where postcode is not null
-- QUALIFY filters on a window function: keep the newest row per postcode.
-- transaction_id breaks same-day ties, so rebuilds give the same result.
qualify row_number() over (
    partition by postcode
    order by transfer_date desc, transaction_id desc
) = 1
