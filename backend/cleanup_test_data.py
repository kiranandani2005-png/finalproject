"""Remove temporary verification accounts. Run: python cleanup_test_data.py"""
import sqlite3, os

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_agri.db")
conn = sqlite3.connect(DB)

test_titles = (
    "Tomato Rates - Ahmedabad Mandi", "Rain Alert - North Gujarat",
    "PM-KISAN 18th Installment", "Kharif: Groundnut advised",
    "Agri StartUp Conclave 2026", "INTERNAL: quota notes",
)
conn.executemany("DELETE FROM agri_info WHERE title = ?", [(t,) for t in test_titles])
conn.execute("DELETE FROM users WHERE email IN ('farmer@test.com','flowtest@example.com',"
             "'uicheck@example.com','finalcheck@example.com')")
conn.execute("DELETE FROM sessions WHERE user_id NOT IN (SELECT id FROM users)")
conn.commit()

print("Remaining accounts:")
for r in conn.execute("SELECT role, name, email FROM users"):
    print("   ", r)
print("agri_info rows:", conn.execute("SELECT COUNT(*) FROM agri_info").fetchone()[0])
conn.close()
print("Cleanup complete.")