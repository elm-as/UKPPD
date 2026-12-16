-- Sale fact: one row per current transaction, with the property type name.
select s.*, t.property_type_name
from {{ ref('stg_price_paid') }} s
join {{ ref('property_types') }} t using (property_type)
