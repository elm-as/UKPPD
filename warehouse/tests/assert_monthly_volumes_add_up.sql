-- Fails if monthly sales do not add up to the fact row count.
select *
from (select sum(sales_all) as s from {{ ref('mart_monthly_market') }}) m,
     (select count(*) as n from {{ ref('fct_sales') }}) f
where m.s <> f.n
