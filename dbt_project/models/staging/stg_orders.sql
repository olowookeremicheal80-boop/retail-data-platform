select
  order_id,
  customer_id,
  shipping_address_id,
  lower(trim(order_status)) as order_status,
  total_amount,
  order_date,
  created_at,
  updated_at
from {{ source('staging', 'orders') }}
where total_amount >= 0
