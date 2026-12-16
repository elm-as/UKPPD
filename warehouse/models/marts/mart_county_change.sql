-- Standard-sale median and volume by county, 2023 vs 2024, for counties with at least 2,000 sales a year.
with yearly as (
    select county, transfer_year, count(*) as sales, median(price) as median_price
    from {{ ref('fct_sales') }}
    where is_standard_sale
    group by all
)

select
    county,
    max(case when transfer_year = 2023 then sales end)                       as sales_2023,
    max(case when transfer_year = 2024 then sales end)                       as sales_2024,
    max(case when transfer_year = 2023 then median_price end)                as median_2023,
    max(case when transfer_year = 2024 then median_price end)                as median_2024,
    round(100.0 * (max(case when transfer_year = 2024 then median_price end)
                   / max(case when transfer_year = 2023 then median_price end) - 1), 2) as median_change_pct,
    round(100.0 * (max(case when transfer_year = 2024 then sales end)::double
                   / max(case when transfer_year = 2023 then sales end) - 1), 2)        as volume_change_pct
from yearly
group by county
having min(sales) >= 2000
order by sales_2024 desc
