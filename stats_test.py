import os
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

df = pd.read_csv("master_orders.csv")

d = df[(df["order_status"] == "delivered")
       & df["order_delivered_customer_date"].notna()
       & df["review_score"].notna()].copy()
d["is_late"] = d["is_late"].astype(str) == "True"

late = d[d["is_late"]]["review_score"]
ontime = d[~d["is_late"]]["review_score"]

print("Orders analysed:", len(d))
print("Late orders:", len(late), "| On-time orders:", len(ontime))
print("Average review score - late:", round(late.mean(), 2), "| on-time:", round(ontime.mean(), 2))

# Test 1: Mann-Whitney U (review score is ordinal, so we avoid assuming a normal distribution)
u, p1 = stats.mannwhitneyu(late, ontime, alternative="two-sided")
effect = 2 * u / (len(late) * len(ontime)) - 1
print("\nTest 1 - Mann-Whitney U: late vs on-time review scores")
print("  p-value: {:.3e}".format(p1))
print("  Effect size (rank-biserial, -1 to 1): {:.3f}".format(effect))

# Test 1b: Welch t-test as a cross-check
t, p1b = stats.ttest_ind(late, ontime, equal_var=False)
print("  Welch t-test p-value: {:.3e}".format(p1b))

# Test 2: Chi-square, late delivery vs bad review (score 1 or 2)
d["bad_review"] = d["review_score"] <= 2
table = pd.crosstab(d["is_late"], d["bad_review"])
chi2, p2, dof, expected = stats.chi2_contingency(table)
bad_pct = d.groupby("is_late")["bad_review"].mean() * 100
print("\nTest 2 - Chi-square: late delivery vs bad review (1-2 stars)")
print("  Bad reviews on-time: {:.1f}% | late: {:.1f}%".format(bad_pct[False], bad_pct[True]))
print("  p-value: {:.3e}".format(p2))

# Test 3: Spearman correlation, delivery days vs review score
rho, p3 = stats.spearmanr(d["delivery_days"], d["review_score"])
print("\nTest 3 - Spearman correlation: delivery days vs review score")
print("  rho: {:.3f} | p-value: {:.3e}".format(rho, p3))

os.makedirs("charts", exist_ok=True)
plt.figure(figsize=(5, 4))
plt.bar(["On-time", "Late"], [bad_pct[False], bad_pct[True]])
plt.ylabel("% of orders with 1-2 star review")
plt.title("Bad reviews: on-time vs late delivery")
plt.tight_layout()
plt.savefig("charts/bad_reviews_by_lateness.png")
plt.close()
print("\nSaved charts/bad_reviews_by_lateness.png")