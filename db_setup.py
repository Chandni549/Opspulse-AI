import sqlite3

conn = sqlite3.connect("opspulse.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    payment_status TEXT,
    order_status TEXT,
    amount INTEGER
)
""")

cur.execute("INSERT OR REPLACE INTO orders VALUES ('1045', 'SUCCESS', 'FAILED', 1200)")
cur.execute("INSERT OR REPLACE INTO orders VALUES ('1046', 'SUCCESS', 'DELIVERED', 450)")

conn.commit()
conn.close()
print("opspulse.db ready!")