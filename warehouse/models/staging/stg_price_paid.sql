-- One row per transaction id. Monthly update files can add (A), change (C) or delete (D) a record:
-- the latest landed version wins and deleted records disappear. Yearly files only hold A records.
with ranked as (
    select
        *,
        row_number() over (partition by transaction_id order by source_file desc, record_status desc) as version_rank
    from {{ source('raw', 'price_paid') }}
)

select
    trim(transaction_id, '{}')                  as transaction_id,
    price,
    transfer_date::date                         as transfer_date,
    strftime(transfer_date, '%Y-%m')            as transfer_month,
    year(transfer_date)                         as transfer_year,
    postcode,
    split_part(postcode, ' ', 1)                as postcode_district,
    property_type,
    new_build = 'Y'                             as is_new_build,
    tenure = 'L'                                as is_leasehold,
    town,
    district,
    county,
    ppd_category,
    ppd_category = 'A'                          as is_standard_sale,
    source_file
from ranked
where version_rank = 1
  and record_status <> 'D'
