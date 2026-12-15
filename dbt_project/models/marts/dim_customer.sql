{{ config(materialized='table') }}

select
  {{ dbt_utils.generate_surrogate_key(['customer_id']) }} as customer_sk,
  customer_id as customer_nk,
  first_name,
  last_name,
  email,
  phone,
  a.city as current_city,
  a.state as current_state,
  a.country,
  c.created_at,
  c.updated_at
from {{ ref('stg_customers') }} c
left join {{ ref('stg_addresses') }} a
  on c.customer_id = a.customer_id and a.is_default = true
