-- Monthly volumes and medians, standard (A) sales vs every sale.
select
    transfer_month,
    count(*)                                                    as sales_all,
    sum(is_standard_sale::int)                                  as sales_standard,
    round(median(price))                                        as median_all,
    round(median(case when is_standard_sale then price end))    as median_standard,
    round(100.0 * avg(is_new_build::int), 2)                    as new_build_pct
from {{ ref('fct_sales') }}
group by transfer_month
order by transfer_month
