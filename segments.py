import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

df = pd.read_csv("master_orders.csv", parse_dates=["order_purchase_timestamp"])
d = df[(df["order_status"] == "delivered") & df["payment_value"].notna()].copy()
snapshot = d["order_purchase_timestamp"].max() + pd.Timedelta(days=1)

rfm = d.groupby("customer_unique_id").agg(
    recency=("order_purchase_timestamp", lambda s: (snapshot - s.max()).days),
    frequency=("order_id", "nunique"),
    monetary=("payment_value", "sum"),
    avg_review=("review_score", "mean"),
).reset_index()
rfm["avg_review"] = rfm["avg_review"].fillna(rfm["avg_review"].mean())
print("Customers:", len(rfm))
print(rfm[["recency", "frequency", "monetary", "avg_review"]].describe().round(2))

X = rfm[["recency", "frequency", "monetary", "avg_review"]].copy()
X["monetary"] = np.log1p(X["monetary"])
X["frequency"] = np.log1p(X["frequency"])
X_scaled = StandardScaler().fit_transform(X)

print("\nSilhouette score for different k (higher is better):")
for k in range(2, 7):
    km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X_scaled)
    score = silhouette_score(X_scaled, km.labels_, sample_size=10000, random_state=42)
    print("  k =", k, "->", round(score, 3))

K = 4
rfm["segment"] = KMeans(n_clusters=K, n_init=10, random_state=42).fit_predict(X_scaled)

profile = rfm.groupby("segment").agg(
    customers=("customer_unique_id", "count"),
    recency=("recency", "mean"),
    frequency=("frequency", "mean"),
    monetary=("monetary", "mean"),
    avg_review=("avg_review", "mean"),
).round(2)
profile["share_%"] = (100 * profile["customers"] / len(rfm)).round(1)
print("\nSegment profile:")
print(profile)

os.makedirs("charts", exist_ok=True)
profile["customers"].plot(kind="bar", figsize=(6, 4), title="Customers per segment")
plt.tight_layout()
plt.savefig("charts/segment_sizes.png")
plt.close()

rfm.to_csv("customer_segments.csv", index=False)
print("\nSaved customer_segments.csv and charts/segment_sizes.png")