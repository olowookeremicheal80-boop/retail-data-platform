{{ config(materialized='table') }}

select
  {{ dbt_utils.generate_surrogate_key(['product_id']) }} as product_sk,
  product_id as product_nk,
  product_name,
  sku,
  category_id,
  cat.category_name,
  unit_price,
  cost_price,
  is_active
from {{ ref('stg_products') }} p
left join {{ ref('stg_categories') }} cat using (category_id)
