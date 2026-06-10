import sqlite3

conn = sqlite3.connect("Database/fundamental_engine.db")

cursor = conn.cursor()

cursor.execute("""
DROP TABLE IF EXISTS trade_log
""")

conn.commit()

print("trade_log deleted")

conn.close()