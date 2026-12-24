import sqlite3
import glob
import os
import pandas as pd

files = glob.glob("**/*.csv", recursive=True)
print("CSV files found:", len(files))

conn = sqlite3.connect("olist.db")

for path in files:
    name = os.path.basename(path).replace("olist_", "").replace("_dataset.csv", "").replace(".csv", "")
    df = pd.read_csv(path)
    df.to_sql(name, conn, if_exists="replace", index=False)
    print(name, ":", len(df), "rows")

conn.close()