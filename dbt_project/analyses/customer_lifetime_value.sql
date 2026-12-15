-- CLV + Retention Analysis
select
  customer_id,
  count(distinct order_id) as total_orders,
  sum(line_revenue) as lifetime_revenue,
  sum(line_profit) as lifetime_profit,
  min(order_date) as first_order_date,
  max(order_date) as last_order_date,
  avg(line_revenue) as avg_order_value
from {{ ref('fact_order_items') }}
group by 1
order by lifetime_revenue desc
limit 100
