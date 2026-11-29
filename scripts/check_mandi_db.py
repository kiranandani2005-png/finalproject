import sqlite3
import os

db_path = r"e:\Major\smart-agriculture\backend\smart_agri.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row

print("=== agri_info Category Breakdown ===")
cur = conn.execute("SELECT category, COUNT(id) as cnt FROM agri_info GROUP BY category")
for r in cur.fetchall():
    print(f"  {r['category']}: {r['cnt']}")

print("\n=== Market Price Date Breakdown ===")
cur = conn.execute("SELECT substr(created_at, 1, 10) as dt, COUNT(id) as cnt FROM agri_info WHERE category IN ('Market Price', 'APMC / Mandi Rates') GROUP BY substr(created_at, 1, 10) ORDER BY dt DESC")
for r in cur.fetchall():
    print(f"  {r['dt']}: {r['cnt']}")

print("\n=== Market Price Sample Titles ===")
cur = conn.execute("SELECT id, title, created_at FROM agri_info WHERE category IN ('Market Price', 'APMC / Mandi Rates') ORDER BY id DESC LIMIT 10")
for r in cur.fetchall():
    print(f"  [{r['id']}] {r['created_at']} - {r['title']}")

conn.close()
