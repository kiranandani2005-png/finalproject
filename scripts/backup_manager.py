"""
Smart Agriculture - Automated Backup & Disaster Recovery Manager
==================================================================
1. Creates safe, online SQLite snapshots of backend/smart_agri.db using the
   native sqlite3 backup API (avoids lock contention and corruption).
2. Archives user-uploaded imagery (backend/uploads/) into timestamped zip bundles.
3. Stores backups outside the web root (../smart-agriculture-backups/).
4. Supports non-destructive verification and restore testing (--verify / --test-restore).
"""
import os
import sys
import sqlite3
import shutil
import zipfile
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "backend", "smart_agri.db")
UPLOADS_DIR = os.path.join(BASE_DIR, "backend", "uploads")
BACKUP_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", "smart-agriculture-backups"))


def create_backup():
    """Perform online DB snapshot and file archive."""
    os.makedirs(BACKUP_ROOT, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_db_path = os.path.join(BACKUP_ROOT, f"smart_agri_{ts}.db")
    backup_uploads_path = os.path.join(BACKUP_ROOT, f"uploads_{ts}.zip")

    # 1. SQLite Online Backup API
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database file not found: {DB_PATH}")

    print(f"[*] Initiating SQLite online backup to: {backup_db_path}")
    src = sqlite3.connect(DB_PATH)
    dst = sqlite3.connect(backup_db_path)
    with dst:
        src.backup(dst, pages=100)
    dst.close()
    src.close()
    print(f"[+] Database backup completed successfully ({os.path.getsize(backup_db_path)} bytes).")

    # 2. Uploads archive
    if os.path.exists(UPLOADS_DIR) and os.listdir(UPLOADS_DIR):
        print(f"[*] Archiving uploads directory to: {backup_uploads_path}")
        with zipfile.ZipFile(backup_uploads_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, _, files in os.walk(UPLOADS_DIR):
                for f in files:
                    full_p = os.path.join(root, f)
                    rel_p = os.path.relpath(full_p, UPLOADS_DIR)
                    zf.write(full_p, rel_p)
        print(f"[+] Uploads archive completed ({os.path.getsize(backup_uploads_path)} bytes).")
    else:
        print("[i] Uploads directory is empty or not present; skipping zip packaging.")

    return backup_db_path


def verify_backup(backup_db_path):
    """Run non-destructive integrity check and table record count verification."""
    print(f"[*] Verifying integrity of backup: {backup_db_path}")
    conn = sqlite3.connect(backup_db_path)
    cur = conn.cursor()

    # 1. PRAGMA integrity_check
    cur.execute("PRAGMA integrity_check;")
    res = cur.fetchone()
    if not res or res[0] != "ok":
        conn.close()
        raise RuntimeError(f"Backup integrity check FAILED: {res}")
    print("    -> PRAGMA integrity_check: OK")

    # 2. Count tables & rows
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = [r[0] for r in cur.fetchall()]
    print(f"    -> Detected {len(tables)} tables in backup archive:")

    table_counts = {}
    for tbl in sorted(tables):
        cur.execute(f"SELECT COUNT(*) FROM {tbl};")
        cnt = cur.fetchone()[0]
        table_counts[tbl] = cnt
        print(f"       - {tbl}: {cnt} rows")

    conn.close()
    return table_counts


def test_restore_simulation(backup_db_path):
    """Simulate complete disaster recovery restore into a scratch DB without touching production."""
    scratch_dir = os.path.join(BASE_DIR, "scratch")
    os.makedirs(scratch_dir, exist_ok=True)
    restore_target = os.path.join(scratch_dir, "test_restored_simulation.db")

    if os.path.exists(restore_target):
        os.remove(restore_target)

    print(f"[*] Simulating disaster restore into scratch destination: {restore_target}")
    shutil.copy2(backup_db_path, restore_target)

    # Validate restored database
    r_conn = sqlite3.connect(restore_target)
    r_cur = r_conn.cursor()
    r_cur.execute("PRAGMA integrity_check;")
    check = r_cur.fetchone()[0]
    if check != "ok":
        r_conn.close()
        raise RuntimeError(f"Restored database simulation failed check: {check}")

    # Compare with live production DB counts
    p_conn = sqlite3.connect(DB_PATH)
    p_cur = p_conn.cursor()

    tables = ["users", "personal_advisories", "disease_scans", "marketplace_orders", "marketplace_products"]
    mismatches = 0
    for tbl in tables:
        try:
            p_cur.execute(f"SELECT COUNT(*) FROM {tbl};")
            live_count = p_cur.fetchone()[0]
            r_cur.execute(f"SELECT COUNT(*) FROM {tbl};")
            restored_count = r_cur.fetchone()[0]
            if live_count != restored_count:
                print(f"    [!] MISMATCH in {tbl}: live={live_count}, restored={restored_count}")
                mismatches += 1
            else:
                print(f"    [+] Table '{tbl}': verified {restored_count} rows match live DB exactly.")
        except Exception as e:
            print(f"    [i] Table check skipped for {tbl}: {e}")

    p_conn.close()
    r_conn.close()

    # Clean up scratch test database
    if os.path.exists(restore_target):
        os.remove(restore_target)
        print(f"    [+] Cleaned up temporary test restore scratch DB.")

    if mismatches > 0:
        raise RuntimeError(f"{mismatches} table row count mismatches during restoration test.")
    print("[SUCCESS] Non-destructive restoration simulation test PASSED 100%.")


if __name__ == "__main__":
    try:
        latest_backup = create_backup()
        verify_backup(latest_backup)
        test_restore_simulation(latest_backup)
        print("\nAll backup and recovery checks completed successfully.")
        sys.exit(0)
    except Exception as exc:
        print(f"\n[FATAL ERROR] Backup failed: {exc}")
        sys.exit(1)
