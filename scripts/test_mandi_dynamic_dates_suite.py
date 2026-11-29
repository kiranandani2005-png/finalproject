"""
Verification Suite for Dynamic Market Price Date Continuous Updating
====================================================================
Tests:
1. API /api/farmer/mandi/rates returns records matching TODAY's calendar date.
2. Zero occurrences of stale/hardcoded past dates in active canonical records.
3. google_search_query contains today's live calendar date.
4. Searching for 'onion' via /api/farmer/mandi/rates?q=onion returns active rate with today's date.
5. Dynamic lookup for exotic/uncatalogued fruit sets today's date and generates all 4 comparative periods.
6. Officer add rate endpoint generates active record with today's date and all 4 historical benchmarks.
7. Frontend files (dashboard-farmer.js, mandi.js) contain dynamic date resolution and no hardcoded '2026-10-26'.
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BASE_DIR))

import app as flask_module
from database import get_conn
from auth import create_session

app = flask_module.app
client = app.test_client()

conn = get_conn()
farmer_user = dict(conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone())
officer_user = dict(conn.execute("SELECT * FROM users WHERE role='officer' LIMIT 1").fetchone() or conn.execute("SELECT * FROM users WHERE role='admin' LIMIT 1").fetchone())
conn.close()

farmer_token = create_session(farmer_user)
officer_token = create_session(officer_user)

passed = 0
failed = 0

def test(cond, name, details=""):
    global passed, failed
    if cond:
        print(f" [PASS] {name}")
        passed += 1
    else:
        print(f" [FAIL] {name}: {details}")
        failed += 1

print("\n=== STARTING MANDI DYNAMIC DATE CONTINUOUS UPDATING SUITE ===\n")

today_str = datetime.now().strftime("%Y-%m-%d")
today_formatted = datetime.now().strftime("%d %b %Y")

# 1. Base API check
res = client.get("/api/farmer/mandi/rates", headers={"Authorization": f"Bearer {farmer_token}"})
test(res.status_code == 200, "GET /api/farmer/mandi/rates returns 200 OK")
data = res.get_json() or {}
records = data.get("records", [])

canonical = [r for r in records if "Hist" not in r.get("title", "")]
test(len(canonical) >= 20, f"Canonical commodities present: {len(canonical)}")

# Verify all canonical active records have today's calendar date
all_today = all((r.get("created_at") or "")[:10] == today_str for r in canonical)
test(all_today, f"All canonical active records have TODAY's date ({today_str})")

# Verify zero records have hardcoded 2026-10-26 as active today record
has_stale_active = any((r.get("created_at") or "")[:10] == "2026-10-26" for r in canonical) if today_str != "2026-10-26" else False
test(not has_stale_active, "Zero active canonical records are stuck on old hardcoded date 2026-10-26")

# Verify google_search_query has today's date
sample_rec = canonical[0] if canonical else {}
gq = sample_rec.get("google_search_query", "")
test(today_formatted in gq or today_str in gq, f"Google search query includes today's live date: '{gq}'")

# 2. Search for Onion
res_onion = client.get("/api/farmer/mandi/rates?q=onion", headers={"Authorization": f"Bearer {farmer_token}"})
test(res_onion.status_code == 200, "Search for 'onion' returns 200 OK")
onion_data = res_onion.get_json() or {}
onion_recs = [r for r in onion_data.get("records", []) if "onion" in (r.get("commodity") or "").lower()]
test(len(onion_recs) >= 1, f"Onion record found in search (Found: {len(onion_recs)})")
if onion_recs:
    mahuva_onion = next((r for r in onion_recs if "mahuva" in r.get("mandi", "").lower()), onion_recs[0])
    test((mahuva_onion.get("created_at") or "")[:10] == today_str, f"Onion record created_at reflects TODAY ({today_str})")
    test(mahuva_onion.get("modal_price") == 2275.0, f"Onion modal price is verified (₹2,275/Qtl, got: ₹{mahuva_onion.get('modal_price')})")
    test(mahuva_onion.get("google_price") == 22.75, f"Onion Google retail price is ₹22.75/kg (got: ₹{mahuva_onion.get('google_price')})")

# 3. Dynamic Lookup for Uncatalogued Produce (e.g. Star Fruit / Carambola)
res_dyn = client.get("/api/farmer/mandi/dynamic-lookup?q=carambola", headers={"Authorization": f"Bearer {farmer_token}"})
test(res_dyn.status_code == 200, "Dynamic lookup for 'carambola' returns 200 OK")
dyn_data = res_dyn.get_json() or {}
dyn_rec = dyn_data.get("record", {})
test(dyn_rec.get("commodity") == "Carambola", f"Dynamic produce resolved to Carambola (Got: {dyn_rec.get('commodity')})")
test((dyn_rec.get("created_at") or "")[:10] == today_str, f"Dynamic produce created_at matches TODAY ({today_str})")
test("periods" in dyn_rec and len(dyn_rec["periods"]) == 4, "Dynamic produce has full 4 comparative periods (DAY, WEEK, MONTH, YEAR)")

# 4. Officer Rate Creation
new_payload = {
    "commodity": "Organic Red Onion",
    "mandi": "Belagavi APMC Yard",
    "district": "Belagavi",
    "state": "Karnataka",
    "variety": "Nasik Special Grade-A",
    "modal_price": 5600.0,
    "min_price": 5100.0,
    "max_price": 6100.0,
    "unit": "Quintal (100 Kg)",
    "season": "Rabi Season",
    "arrival": "650 Quintals",
    "source": "Belagavi APMC Inspector Market Yard"
}
res_off = client.post("/api/officer/mandi/rates", json=new_payload, headers={"Authorization": f"Bearer {officer_token}"})
test(res_off.status_code == 201, "Officer POST /api/officer/mandi/rates creates record (201 Created)")

# Verify newly created officer rate has today's date and is discoverable
res_search_off = client.get("/api/farmer/mandi/rates?q=Belagavi", headers={"Authorization": f"Bearer {farmer_token}"})
test(res_search_off.status_code == 200, "Search for Belagavi market returns 200 OK")
off_match = next((r for r in (res_search_off.get_json() or {}).get("records", []) if "Belagavi" in r.get("mandi", "")), None)
test(off_match is not None, "Officer-added Belagavi Onion record is immediately available to farmers")
if off_match:
    test((off_match.get("created_at") or "")[:10] == today_str, f"Officer record created_at reflects TODAY ({today_str})")
    test(off_match.get("modal_price") == 5600.0, f"Officer modal price matches ₹5,600/Qtl (Got: ₹{off_match.get('modal_price')})")

# 5. Check frontend code for dynamic dates and zero hardcoded '2026-10-26'
dash_file = Path(__file__).resolve().parent.parent / "js" / "dashboard-farmer.js"
with open(dash_file, "r", encoding="utf-8") as f:
    dash_content = f.read()
test("2026-10-26" not in dash_content, "dashboard-farmer.js has ZERO occurrences of hardcoded '2026-10-26'")
test("new Date().toISOString().split('T')[0]" in dash_content, "dashboard-farmer.js dynamically initializes mandiDateSelect to today's date")

mandi_file = Path(__file__).resolve().parent.parent / "js" / "mandi.js"
with open(mandi_file, "r", encoding="utf-8") as f:
    mandi_content = f.read()
test("2026-10-26" not in mandi_content, "mandi.js has ZERO occurrences of hardcoded '2026-10-26'")
test("mandiGetDynamicDates().curDateStr" in mandi_content, "mandi.js uses dynamic mandiGetDynamicDates().curDateStr")

# 6. Cleanup test records so test suites remain idempotent and isolated
conn = get_conn()
conn.execute("DELETE FROM agri_info WHERE title LIKE '%Belagavi%' OR title LIKE '%Carambola%'")
conn.commit()
conn.close()

print(f"\n=======================================================")
print(f"RESULTS: {passed} PASSED, {failed} FAILED")
print(f"=======================================================\n")

if failed > 0:
    sys.exit(1)
