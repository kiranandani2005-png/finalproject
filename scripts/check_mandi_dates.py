import sqlite3

conn = sqlite3.connect(r"e:\Major\smart-agriculture\backend\smart_agri.db")
conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT id, title, created_at, updated_at FROM agri_info WHERE category IN ('Market Price', 'APMC / Mandi Rates') LIMIT 15").fetchall()
for r in rows:
    print(r["id"], r["title"][:40], "created:", r["created_at"], "updated:", r["updated_at"])
