-- Fails if a distinct transaction id in raw (not deleted) is missing from the fact.
select count(*) as missing
from (select distinct trim(transaction_id, '{}') as transaction_id from {{ source('raw', 'price_paid') }}
      where record_status <> 'D') r
anti join {{ ref('fct_sales') }} f using (transaction_id)
having count(*) > 0
