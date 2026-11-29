import sys
from pathlib import Path

BASE_DIR = Path(r"e:\Major\smart-agriculture\backend")
sys.path.insert(0, str(BASE_DIR))

from database import get_conn
from mandi_sync import seed_mandi_database

conn = get_conn()
conn.execute("DELETE FROM agri_info WHERE title LIKE '%Belagavi%' OR title LIKE '%Carambola%'")
conn.commit()
conn.close()

seed_mandi_database()
print("Clean seeding complete.")
