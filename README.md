# Olist E-commerce Analytics: SQL, Statistics, Customer Segmentation and Power BI

An end-to-end analytics project on the public Olist Brazilian e-commerce dataset (about 100k orders, 2016-2018, 9 relational tables). It covers data loading, SQL analysis, exploratory analysis, statistical testing, customer segmentation and an interactive Power BI dashboard.

**Tools:** Python (pandas, SciPy, scikit-learn, matplotlib), SQL (SQLite), Power BI

## Questions
1. How did sales develop over time, and which categories, payment types and states matter most?
2. Are late deliveries associated with worse customer reviews, and how large is the difference?
3. Which customer groups exist, and how do they differ in recency, spending and satisfaction?

## Key findings

**Sales**
- 96,478 of 99,441 orders (97%) were delivered. The dashboard covers delivered orders from Jan 2017 to Aug 2018 (2016 has very little data): about 96K orders and 13.2M BRL revenue.
- Orders peaked in November 2017 (7,289 delivered orders).
- Top categories by revenue: health_beauty, watches_gifts, bed_bath_table.
- Credit card accounts for about 78% of payment value. About 42% of orders come from the state of SP.

**Delivery and reviews**
- Average delivery time is 12.6 days; 8.1% of delivered orders arrived later than the estimated date.
- Average review score: **2.57 for late orders vs 4.29 for on-time orders** (95,824 orders analysed, 7,661 of them late).
- 54.0% of late orders received a 1-2 star review, against 9.2% of on-time orders (chi-square, p < 0.001).
- Mann-Whitney U test: p < 0.001, rank-biserial effect size r = -0.55 (large). Spearman correlation between delivery days and review score: rho = -0.235.
- Being late relative to the promised date matters more than the raw number of delivery days.

**Customer segments** (K-Means on recency, frequency, log monetary value and average review, 93,357 customers)

| Segment | Share | Recency (days) | Avg spend (BRL) | Avg review |
|---|---|---|---|---|
| Recent and satisfied | 45.6% | 123 | 152.75 | 4.69 |
| Lapsed and satisfied | 34.6% | 394 | 158.67 | 4.63 |
| Unhappy customers | 16.8% | 232 | 186.82 | 1.70 |
| Repeat buyers | 3.0% | 220 | 308.59 | 4.21 |

- Only about 3% of customers ordered more than once, so retention is a clear weak point.
- The "Unhappy customers" segment has by far the highest share of late deliveries (about 29%, against roughly 3-7% in the other segments). Late delivery was not used to build the segments, so this supports the delivery finding independently.
- This segment is 16.8% of customers but roughly a fifth of revenue, so fixing delivery delays matters commercially.

## Dashboard
Three pages: Sales Overview, Delivery and Reviews, Customer Segments.

![Sales overview]
![Delivery and reviews]
![Customer segments]
## Limitations
- The analysis is observational. Late delivery is associated with low reviews, but this does not prove it is the cause (late orders may also have other problems).
- Silhouette score for k=4 is 0.33, so the segments overlap and should be read as patterns, not hard boundaries. k=2 scored higher (0.633) but is less useful for business decisions.
- Revenue is in Brazilian reais (BRL). Review score is averaged per order when an order has several reviews.
- Late % for small states is based on few orders and varies a lot.

## How to reproduce
1. Download the dataset from Kaggle ("Brazilian E-Commerce Public Dataset by Olist") and place the CSV files in the project folder. The data files are not included in this repository.
2. `pip install pandas matplotlib scipy scikit-learn`
3. Run in this order:
   - `python load_data.py` loads the CSVs into `olist.db`
   - `python run_queries.py` runs the SQL queries in `queries.sql`
   - `python eda.py` builds the master table and exploratory charts
   - `python stats_test.py` runs the statistical tests
   - `python segments.py` builds the customer segments
   - `python export_powerbi.py` exports the files used by the Power BI dashboard
