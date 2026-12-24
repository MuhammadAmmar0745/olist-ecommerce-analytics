import sqlite3
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_rows", 100)

conn = sqlite3.connect("olist.db")

with open("queries.sql", encoding="utf-8") as f:
    queries = f.read().split(";")

for q in queries:
    q = q.strip()
    if not q:
        continue
    print("\n" + q.splitlines()[0])
    print(pd.read_sql_query(q, conn).to_string(index=False))

conn.close()