import os
import time
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

def get_engine(prefix):
    return create_engine(
        f"postgresql+psycopg2://{os.getenv(prefix+'_USER')}:{os.getenv(prefix+'_PASSWORD')}@{os.getenv(prefix+'_HOST')}:{os.getenv(prefix+'_PORT')}/{os.getenv(prefix+'_NAME')}"
    )

SMALL = ["categories", "customers", "addresses", "products"]
BIG = ["orders", "order_items", "payments"]

def get_watermark(wh, table):
    try:
        with wh.connect() as conn:
            r = conn.execute(text("SELECT last_successful_run FROM staging.pipeline_watermark WHERE table_name=:t"), {"t": table}).fetchone()
            return r[0] if r else None
    except:
        return None

def run():
    src = get_engine("SOURCE_DB")
    wh = get_engine("WAREHOUSE_DB")
    with wh.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS staging"))
        conn.execute(text("CREATE TABLE IF NOT EXISTS staging.pipeline_watermark (table_name TEXT PRIMARY KEY, last_successful_run TIMESTAMPTZ)"))
    for table in SMALL + BIG:
        for attempt in range(3):
            try:
                print(f"START {table}")
                is_big = table in BIG
                wm = get_watermark(wh, table) if is_big else None
                if wm is None:
                    q = f"SELECT * FROM shop.{table}"
                else:
                    q = f"SELECT * FROM shop.{table} WHERE updated_at > '{wm}'"
                if table == "order_items":
                    parts = []
                    for chunk in pd.read_sql(q, src, chunksize=10000):
                        parts.append(chunk)
                    df = pd.concat(parts) if parts else pd.DataFrame()
                else:
                    df = pd.read_sql(q, src)
                print(f"read {len(df)} rows from {table}")
                if not df.empty:
                    df.to_sql(f"{table}_tmp", wh, schema="staging", if_exists="replace", index=False)
                    pk_map = {"categories":"category_id","customers":"customer_id","addresses":"address_id","products":"product_id","orders":"order_id","order_items":"order_item_id","payments":"payment_id"}
                    pk = pk_map[table]
                    cols = ", ".join(df.columns)
                    with wh.begin() as conn:
                        conn.execute(text(f"DELETE FROM staging.{table} WHERE {pk} IN (SELECT {pk} FROM staging.{table}_tmp)"))
                        conn.execute(text(f"INSERT INTO staging.{table} ({cols}) SELECT {cols} FROM staging.{table}_tmp"))
                        conn.execute(text(f"DROP TABLE staging.{table}_tmp"))
                        if "updated_at" in df.columns:
                            max_ts = str(df["updated_at"].max())
                            conn.execute(text("INSERT INTO staging.pipeline_watermark VALUES (:t, :ts) ON CONFLICT (table_name) DO UPDATE SET last_successful_run=:ts"), {"t": table, "ts": max_ts})
                print(f"DONE {table}")
                break
            except Exception as e:
                print(f"FAIL {table} try {attempt+1}: {e}")
                time.sleep(5)
                if attempt == 2:
                    raise
    print("All done")

if __name__ == "__main__":
    run()
