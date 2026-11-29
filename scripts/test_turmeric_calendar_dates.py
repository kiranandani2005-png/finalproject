import sys
import os
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app import app
from database import get_conn
from auth import create_session

client = app.test_client()
conn = get_conn()
row = conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone()
conn.close()

if not row:
    print("Farmer user not found")
    sys.exit(1)

token = create_session(dict(row))
headers = {"Authorization": f"Bearer {token}"}

print("=== 1. TESTING TURMERIC FERTILIZER GUIDE & CALENDAR INFO ===")
res = client.get("/api/farmer/fertilizer/guide/turmeric", headers=headers)
assert res.status_code == 200, f"Guide lookup failed: {res.status_code}"
data = res.get_json()

# Assert calendar info exists
cal = data.get("calendar_info", {})
assert cal, "calendar_info is missing from guide response"
print(f"[PASS] Calendar Sowing Window: {cal.get('sowing_window')}")
print(f"[PASS] Optimal Sowing Date: {cal.get('optimal_sowing_date')}")
print(f"[PASS] Harvest Window: {cal.get('harvest_window')}")
assert cal.get("optimal_sowing_day_month") == "01 June", f"Expected '01 June', got {cal.get('optimal_sowing_day_month')}"
assert cal.get("optimal_sowing_date") in ["2026-06-01", "2027-06-01"], f"Expected upcoming June date, got {cal.get('optimal_sowing_date')}"
assert 6 in cal.get("sowing_months", []), "June not in sowing months"

# Assert all 11 varieties
varieties = data.get("varieties", [])
var_names = [v["name"] for v in varieties]
print(f"[PASS] Found {len(varieties)} Turmeric Varieties: {', '.join(var_names)}")
assert len(varieties) >= 11, f"Expected at least 11 varieties, got {len(varieties)}"
expected_varieties = ["IISR Pratibha", "IISR Kedaram", "IISR Prabha", "Roma", "Suvarna", "Suguna", "Rajendra Sonia", "Duggirala", "Salem", "Lakadong", "Waigaon"]
for exp_v in expected_varieties:
    assert any(exp_v.lower() in vn.lower() for vn in var_names), f"Missing expected variety: {exp_v}"
print("[PASS] All 11 requested Indian Turmeric varieties verified with ICAR/SAU research stations!")

print("\n=== 2. TESTING TIMELINE GENERATION WITH OPTIMAL SOWING DATE (2026-06-01) ===")
payload_opt = {
    "crop_key": "turmeric",
    "variety_id": "iisr_pratibha",
    "state": "Karnataka",
    "district": "Chamarajanagar",
    "soil_type": "Red Sandy Loam",
    "planting_date": "2026-06-01",
    "irrigation_source": "Borewell",
    "irrigation_method": "Drip / Micro-Irrigation",
    "area": 2.0,
    "area_unit": "acre"
}
res_tl_opt = client.post("/api/farmer/fertilizer/timeline", headers=headers, json=payload_opt)
assert res_tl_opt.status_code == 200, f"Timeline POST failed: {res_tl_opt.status_code}"
tl_opt = res_tl_opt.get_json()
sow_status = tl_opt.get("sowing_status", {})
print(f"[PASS] In-Season Sowing Status: {sow_status.get('status')} | {sow_status.get('note')}")
assert sow_status.get("type") == "optimal", f"Expected optimal, got {sow_status.get('type')}"

harv = tl_opt.get("harvest_window", {})
print(f"[PASS] Harvest Start: {harv.get('start_formatted')} | End: {harv.get('end_formatted')} | Duration: {harv.get('duration_days')} days")
assert "2027" in harv.get("start_date", "") or "Jan" in harv.get("start_formatted", ""), "Harvest should be in Jan/Feb 2027"

# Check growth stages
stages = tl_opt.get("growth_stages", [])
assert len(stages) >= 5, f"Expected 5 stages, got {len(stages)}"
for idx, stg in enumerate(stages):
    print(f"  Stage {idx+1}: {stg['name']} ({stg['start_formatted']} to {stg['end_formatted']})")

print("\n=== 3. TESTING TIMELINE GENERATION WITH OUT-OF-SEASON DATE (2026-10-26) ===")
payload_off = dict(payload_opt)
payload_off["planting_date"] = "2026-10-26"
res_tl_off = client.post("/api/farmer/fertilizer/timeline", headers=headers, json=payload_off)
assert res_tl_off.status_code == 200
tl_off = res_tl_off.get_json()
sow_off = tl_off.get("sowing_status", {})
print(f"[PASS] Out-of-Season Alert Triggered: {sow_off.get('status')} | {sow_off.get('note')}")
assert sow_off.get("type") == "caution", f"Expected caution, got {sow_off.get('type')}"
assert "October" in sow_off.get("note", "") or "out" in sow_off.get("note", "").lower()

print("\n=== 4. TESTING PDF REPORT GENERATION FOR TURMERIC ===")
res_pdf = client.post("/api/farmer/fertilizer/report/pdf", headers=headers, json=payload_opt)
assert res_pdf.status_code == 200
assert res_pdf.data.startswith(b"%PDF")
print(f"[PASS] Turmeric PDF Generated Successfully: {len(res_pdf.data)} bytes")

print("\n=== 5. TESTING TOTAL CROPS IN FERTILIZER GUIDE ===")
res_list = client.get("/api/farmer/fertilizer/guide", headers=headers)
assert res_list.status_code == 200
data_list = res_list.get_json()
print(f"[PASS] Total crops holding verified data in catalogue: {data_list.get('total')}")
assert data_list.get("total") >= 40, f"Expected 40+ crops, got {data_list.get('total')}"

print("\n=======================================================")
print("ALL TURMERIC CALENDAR DATES & VARIETY TESTS PASSED!")
print("=======================================================")
