import sqlite3
import pandas as pd

names = {0: "Recent & satisfied", 1: "Repeat buyers", 2: "Unhappy customers", 3: "Lapsed & satisfied"}

cust = pd.read_csv("customer_segments.csv")
cust["segment_name"] = cust["segment"].map(names)
cust.to_csv("powerbi_customers.csv", index=False)

orders = pd.read_csv("master_orders.csv", parse_dates=["order_purchase_timestamp"])
orders = orders[(orders["order_status"] == "delivered") & orders["order_delivered_customer_date"].notna()].copy()
orders["month"] = orders["order_purchase_timestamp"].dt.strftime("%Y-%m")
orders = orders[(orders["month"] >= "2017-01") & (orders["month"] <= "2018-08")]
orders["is_late"] = orders["is_late"].astype(str) == "True"
orders["delivery_status"] = orders["is_late"].map({True: "Late", False: "On time"})
orders = orders.merge(cust[["customer_unique_id", "segment_name"]], on="customer_unique_id", how="left")
orders.to_csv("powerbi_orders.csv", index=False)

conn = sqlite3.connect("olist.db")
items = pd.read_sql_query("""
    SELECT i.order_id, t.product_category_name_english AS category, i.price, i.freight_value
    FROM order_items i
    JOIN products p ON i.product_id = p.product_id
    LEFT JOIN product_category_name_translation t ON p.product_category_name = t.product_category_name
""", conn)
conn.close()
items["category"] = items["category"].fillna("unknown")
items = items.merge(orders[["order_id"]], on="order_id")
items.to_csv("powerbi_items.csv", index=False)

print("orders:", len(orders), "| items:", len(items), "| customers:", len(cust))