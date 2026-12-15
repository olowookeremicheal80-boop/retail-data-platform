select
  order_item_id,
  order_id,
  product_id,
  quantity,
  unit_price,
  discount_pct,
  created_at,
  updated_at
from {{ source('staging', 'order_items') }}
where quantity > 0 and unit_price >= 0
