-- Why the official index uses category A only: mean and median price by category and year.
select
    transfer_year,
    ppd_category,
    count(*)                         as sales,
    round(median(price))             as median_price,
    round(avg(price))                as mean_price,
    sum((price >= 5000000)::int)     as sales_over_5m
from {{ ref('fct_sales') }}
group by all
order by transfer_year, ppd_category
