# retail-data-platform
I use Python for extract and load because it is easy to run and I can logs whenever it’s fail.

Source is from Supabase shop schema. I load it to staging, then use dbt to build star schema for analytics.
Fact table is fact_order_items, one row is one order item.
I use updated_at for incremental load so it will not be duplicate rows.

## How to run
1. Copy .env.example to .env and fill your details
2. pip install -r requirements.txt
3. python src/main.py
4. cd dbt_project and run dbt build
5. Run sql/analysis_queries.sql

## Grain
One row = one order line item in fact_order_items
