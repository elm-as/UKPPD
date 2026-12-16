-- 2024 vs 2023 change in the standard-sale median: raw, and with property type weights fixed at 2023 shares.
with by_type as (
    select
        property_type_name,
        transfer_year,
        count(*)            as sales,
        median(price)       as median_price
    from {{ ref('fct_sales') }}
    where is_standard_sale
    group by all
),

pivoted as (
    select
        property_type_name,
        max(case when transfer_year = 2023 then sales end)        as sales_2023,
        max(case when transfer_year = 2024 then sales end)        as sales_2024,
        max(case when transfer_year = 2023 then median_price end) as median_2023,
        max(case when transfer_year = 2024 then median_price end) as median_2024
    from by_type
    group by property_type_name
)

select
    property_type_name,
    sales_2023,
    sales_2024,
    round(100.0 * sales_2023 / sum(sales_2023) over (), 2) as share_2023_pct,
    round(100.0 * sales_2024 / sum(sales_2024) over (), 2) as share_2024_pct,
    median_2023,
    median_2024,
    round(100.0 * (median_2024 / median_2023 - 1), 2)      as median_change_pct
from pivoted
order by sales_2023 desc
