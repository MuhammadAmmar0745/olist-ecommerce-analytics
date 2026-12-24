import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect("olist.db")

query = """
SELECT o.order_id, c.customer_unique_id, c.customer_state, o.order_status,
       o.order_purchase_timestamp, o.order_delivered_customer_date,
       o.order_estimated_delivery_date,
       it.items_value, it.freight, pay.payment_value, r.review_score
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
LEFT JOIN (SELECT order_id, SUM(price) AS items_value, SUM(freight_value) AS freight
           FROM order_items GROUP BY order_id) it ON o.order_id = it.order_id
LEFT JOIN (SELECT order_id, SUM(payment_value) AS payment_value
           FROM order_payments GROUP BY order_id) pay ON o.order_id = pay.order_id
LEFT JOIN (SELECT order_id, AVG(review_score) AS review_score
           FROM order_reviews GROUP BY order_id) r ON o.order_id = r.order_id
"""
df = pd.read_sql_query(query, conn)
conn.close()

for col in ["order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"]:
    df[col] = pd.to_datetime(df[col])

df["delivery_days"] = (df["order_delivered_customer_date"] - df["order_purchase_timestamp"]).dt.days
df["is_late"] = df["order_delivered_customer_date"] > df["order_estimated_delivery_date"]

print("Master table shape:", df.shape)
print("\nMissing values:")
print(df.isna().sum())

delivered = df[(df["order_status"] == "delivered") & df["order_delivered_customer_date"].notna()].copy()
print("\nDelivered orders used for analysis:", len(delivered))
print("\nDelivery days summary:")
print(delivered["delivery_days"].describe())
print("\nAverage review score: late vs on-time")
print(delivered.groupby("is_late")["review_score"].mean())

os.makedirs("charts", exist_ok=True)

delivered["month"] = delivered["order_purchase_timestamp"].dt.to_period("M")
monthly = delivered.groupby("month").size().loc["2017-01":"2018-08"]
plt.figure(figsize=(10, 4))
plt.plot(monthly.index.astype(str), monthly.values, marker="o")
plt.xticks(rotation=90)
plt.title("Delivered orders per month")
plt.tight_layout()
plt.savefig("charts/monthly_orders.png")
plt.close()

plt.figure(figsize=(6, 4))
delivered["review_score"].round().value_counts().sort_index().plot(kind="bar")
plt.title("Review score distribution")
plt.xlabel("Review score")
plt.tight_layout()
plt.savefig("charts/review_scores.png")
plt.close()

plt.figure(figsize=(6, 4))
delivered["delivery_days"].clip(upper=60).hist(bins=30)
plt.title("Delivery time in days (capped at 60)")
plt.tight_layout()
plt.savefig("charts/delivery_days.png")
plt.close()

df.to_csv("master_orders.csv", index=False)
print("\nSaved master_orders.csv and 3 charts in the charts folder.")