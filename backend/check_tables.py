import sqlite3
conn = sqlite3.connect('smart_agri.db')
conn.row_factory = sqlite3.Row
tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print('Tables:', tables)
for tname in ['marketplace_listings', 'forum_posts', 'forum_replies', 'forum_reports', 'agri_info', 'advisory_alerts']:
    try:
        row = conn.execute(f'SELECT COUNT(*) c FROM {tname}').fetchone()
        print(f'  {tname}: {row["c"]} rows')
    except Exception as e:
        print(f'  {tname}: NOT FOUND - {e}')
conn.close()
print('Database check complete.')
