{{ config(
  materialized='incremental',
  unique_key='order_item_id',
  on_schema_change='sync_all_columns'
) }}

select
  oi.order_item_id,
  o.order_id,
  o.customer_id,
  oi.product_id,
  o.order_date,
  dc.customer_sk,
  dp.product_sk,
  oi.quantity,
  oi.unit_price,
  oi.discount_pct,
  oi.quantity * oi.unit_price * (1 - oi.discount_pct) as line_revenue,
  oi.quantity * dp.cost_price as line_cost,
  (oi.quantity * oi.unit_price * (1 - oi.discount_pct)) - (oi.quantity * dp.cost_price) as line_profit,
  o.order_status,
  oi.created_at,
  oi.updated_at
from {{ ref('stg_order_items') }} oi
join {{ ref('stg_orders') }} o using (order_id)
left join {{ ref('dim_customer') }} dc on o.customer_id = dc.customer_nk
left join {{ ref('dim_product') }} dp on oi.product_id = dp.product_nk

{% if is_incremental() %}
  where oi.updated_at > (select max(updated_at) from {{ this }})
{% endif %}
