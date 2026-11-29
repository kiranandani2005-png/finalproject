import sqlite3, os, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('smart-agriculture/backend/smart_agri.db')
rows = conn.execute("""
    SELECT id, title, content
    FROM agri_info
    WHERE category IN ('Market Price', 'APMC / Mandi Rates')
      AND (lower(title) LIKE '%onion%' OR lower(content) LIKE '%onion%')
""").fetchall()

print(f"Onion records found: {len(rows)}")
for r in rows:
    print(r[0], r[1])
    print(' ', r[2][:120].replace(chr(10), ' '))
