import sys
sys.stdout.reconfigure(encoding='utf-8')
import sqlite3

conn = sqlite3.connect('smart-agriculture/backend/smart_agri.db')
conn.row_factory = sqlite3.Row

rows = conn.execute("""
    SELECT id, title, content FROM agri_info 
    WHERE category IN ('Market Price', 'APMC / Mandi Rates')
      AND title NOT LIKE '%(Hist%'
      AND (LOWER(title) LIKE '%mango%' OR LOWER(title) LIKE '%alphonso%')
""").fetchall()

print(f"Matching records for mango/alphonso: {len(rows)}")
for r in rows:
    print(r['id'], r['title'])

# Also check Bagalkote records
rows_bagalkote = conn.execute("""
    SELECT id, title FROM agri_info 
    WHERE category IN ('Market Price', 'APMC / Mandi Rates')
      AND title NOT LIKE '%(Hist%'
      AND LOWER(title) LIKE '%bagalkot%'
""").fetchall()
print(f"\nMatching records for Bagalkote: {len(rows_bagalkote)}")
for r in rows_bagalkote[:15]:
    print(r['id'], r['title'])

conn.close()
