# Update backend/mandi_sync.py and backend/app.py

# 1. Update ensure_mandi_rates_current in backend/mandi_sync.py
mandi_sync_path = r"e:\Major\smart-agriculture\backend\mandi_sync.py"
with open(mandi_sync_path, "r", encoding="utf-8") as f:
    text = f.read()

target_ensure = '''def ensure_mandi_rates_current(conn=None):
    """
    Verifies that APMC Mandi rates and historical snapshots reflect the current calendar date.
    If the latest record is from a previous calendar day (e.g. today is newer, or opened tomorrow),
    automatically updates all records so that current day is today's date and historical comparisons match.
    """
    close_when_done = False
    if conn is None:
        conn = sqlite3.connect(DB_PATH)
        close_when_done = True
    conn.row_factory = sqlite3.Row

    today_str = datetime.datetime.now().strftime("%Y-%m-%d")

    row = conn.execute(
        """SELECT MAX(created_at) FROM agri_info 
           WHERE category IN ('Market Price', 'APMC / Mandi Rates') 
             AND title NOT LIKE '%(Hist%'"""
    ).fetchone()

    latest_ts = row[0] if (row and row[0]) else None

    # If no records or latest record is from a previous calendar date: update!
    if not latest_ts or latest_ts[:10] < today_str:
        seed_mandi_database(conn)
        if close_when_done:
            conn.close()
        return True

    if close_when_done:
        conn.close()
    return False'''

replace_ensure = '''def ensure_mandi_rates_current(conn=None):
    """
    Verifies that APMC Mandi rates and historical snapshots reflect the current calendar date.
    If any active record is from a previous calendar day (e.g. today is newer, or opened tomorrow),
    automatically updates all records so that current day is today's date and historical comparisons match.
    """
    close_when_done = False
    if conn is None:
        conn = sqlite3.connect(DB_PATH)
        close_when_done = True
    conn.row_factory = sqlite3.Row

    today_str = datetime.datetime.now().strftime("%Y-%m-%d")
    today_ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 1. Check if canonical database needs initial seeding or date rollover
    row = conn.execute(
        """SELECT MAX(created_at) FROM agri_info 
           WHERE category IN ('Market Price', 'APMC / Mandi Rates') 
             AND title NOT LIKE '%(Hist%'"""
    ).fetchone()

    latest_ts = row[0] if (row and row[0]) else None

    if not latest_ts or latest_ts[:10] < today_str:
        seed_mandi_database(conn)

    # 2. Advance ANY remaining active records (including user dynamic lookups) whose date is older than today
    periods = get_dynamic_historical_periods()
    active_older = conn.execute(
        """SELECT id, title, content FROM agri_info 
           WHERE category IN ('Market Price', 'APMC / Mandi Rates') 
             AND title NOT LIKE '%(Hist%'
             AND substr(created_at, 1, 10) < ?""",
        (today_str,)
    ).fetchall()

    for rec in active_older:
        conn.execute("UPDATE agri_info SET created_at = ? WHERE id = ?", (today_ts, rec["id"]))

    # 3. Advance corresponding historical records for dynamic items
    hist_older = conn.execute(
        """SELECT id, title FROM agri_info 
           WHERE category IN ('Market Price', 'APMC / Mandi Rates') 
             AND title LIKE '%(Hist%'
             AND substr(created_at, 1, 10) < ?""",
        (today_str,)
    ).fetchall()

    for h in hist_older:
        for label, p_ts, _ in periods:
            if label != "Today" and f"({label})" in h["title"]:
                conn.execute("UPDATE agri_info SET created_at = ? WHERE id = ?", (p_ts, h["id"]))
                break

    conn.commit()
    if close_when_done:
        conn.close()
    return True'''

if target_ensure in text:
    text = text.replace(target_ensure, replace_ensure, 1)
    with open(mandi_sync_path, "w", encoding="utf-8") as f:
        f.write(text)
    print("mandi_sync.py: ensure_mandi_rates_current updated to roll over all older records")
else:
    print("mandi_sync.py: target_ensure not found")


# 2. Update backend/app.py SQL queries to strictly check category IN ('Market Price', 'APMC / Mandi Rates')
app_path = r"e:\Major\smart-agriculture\backend\app.py"
with open(app_path, "r", encoding="utf-8") as f:
    app_text = f.read()

old_sql1 = "AND (category IN ('Market Price', 'APMC / Mandi Rates') OR title LIKE '%Mandi%' OR title LIKE '%Rate%' OR title LIKE '%Price%')"
new_sql1 = "AND category IN ('Market Price', 'APMC / Mandi Rates')"

old_sql2 = "WHERE category IN ('Market Price', 'APMC / Mandi Rates')\n              OR title LIKE '%Mandi%' OR title LIKE '%Rate%' OR title LIKE '%Price%'"
new_sql2 = "WHERE category IN ('Market Price', 'APMC / Mandi Rates')"

if old_sql1 in app_text:
    app_text = app_text.replace(old_sql1, new_sql1)
    print("app.py: old_sql1 replaced")

if old_sql2 in app_text:
    app_text = app_text.replace(old_sql2, new_sql2)
    print("app.py: old_sql2 replaced")

with open(app_path, "w", encoding="utf-8") as f:
    f.write(app_text)

print("Patch applied successfully")
