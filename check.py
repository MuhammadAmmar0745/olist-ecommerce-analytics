import sqlite3

conn = sqlite3.connect("olist.db")
cursor = conn.execute("SELECT COUNT(*) FROM orders")
print("Total orders:", cursor.fetchone()[0])
conn.close()