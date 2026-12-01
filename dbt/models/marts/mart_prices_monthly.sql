-- Grain: district x year_month x property_type_label. Standard sales only.

select
    sales.district,
    dates.year_month,
    properties.property_type_label,
    count(*) as sales_count,
    -- Approximate median: split prices into 100 buckets, take the 50th boundary.
    approx_quantiles(sales.price, 100)[offset(50)] as median_price,
    round(avg(sales.price), 2) as avg_price
from {{ ref('fct_sales') }} as sales
inner join {{ ref('dim_date') }} as dates
    on sales.transfer_date = dates.date_day
inner join {{ ref('dim_property') }} as properties
    on sales.property_key = properties.property_key
where sales.is_standard_sale
group by
    sales.district,
    dates.year_month,
    properties.property_type_label
