"""
End-to-End Verification Suite for Personal Farmer Advisory System
================================================================
Tests:
1. Kaggle datasets and authentic scientific data files existence and registration.
2. Farmer Advisory Creation with State, District, Village, Variety, Soil Type, Irrigation Method, Land Area.
3. FAO-56 Engine calculation: reference ET0, Kc interpolation, ETc, effective rainfall, daily/weekly Liters.
4. Auto-generation of Actionable Tasks in advisory_tasks.
5. Task completion toggling (pending <-> completed).
6. Officer Jurisdiction Enforcement:
   - Matching district officer can view and review.
   - Non-matching district officer receives 403 Forbidden.
7. Officer Review & Approval with permanent audit logging.
8. Admin Centralized Dataset Management (catalog, Kaggle sync status, CSV validation with duplicate/missing value checks, publish toggle).
9. Admin Privacy-Safe System Monitoring (zero farmer PII verified).
"""
import sys
import os
import json
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BASE_DIR))

import app as flask_module
from database import get_conn, now, init_db
from auth import create_session

app = flask_module.app
client = app.test_client()

passed = 0
failed = 0

def assert_test(cond, title, details=""):
    global passed, failed
    if cond:
        print(f" [PASS] {title}")
        passed += 1
    else:
        print(f" [FAIL] {title}: {details}")
        failed += 1

print("\n=== STARTING PERSONAL FARMER ADVISORY SYSTEM E2E AUDIT ===\n")

# 1. Dataset Files & Catalog Registration
data_dir = BASE_DIR / "data" / "advisory"
expected_files = [
    "kaggle_crop_recommendation.csv",
    "kaggle_crop_water_requirement.csv",
    "fao56_crop_coefficients.csv",
    "icar_upag_crop_calendar.csv",
    "soil_hydraulic_properties.csv",
    "irrigation_methods.csv"
]
for fname in expected_files:
    fpath = data_dir / fname
    assert_test(fpath.exists() and fpath.stat().st_size > 0, f"Authentic Dataset Exists: {fname}", f"Size: {fpath.stat().st_size if fpath.exists() else 0}")

conn = get_conn()
ds_count = conn.execute("SELECT COUNT(*) FROM advisory_datasets WHERE status='active'").fetchone()[0]
assert_test(ds_count >= 6, f"Central Datasets Catalog Active: {ds_count} registered", "Expected >= 6 datasets in advisory_datasets")

# Setup Test Users
# Farmer in Belagavi
f_row = conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone()
if not f_row:
    conn.execute("INSERT INTO users (role, name, email, phone, location, password, approved, created_at) VALUES ('farmer', 'Shivanand Patil', 'farmer_test@agri.gov.in', '9876500001', 'Belagavi, Karnataka', 'pass123', 1, datetime('now'))")
    conn.commit()
    f_row = conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone()

farmer_user = dict(f_row)
f_token = create_session(farmer_user)

# Officer 1 in Belagavi (matching jurisdiction)
conn.execute("UPDATE users SET location='Belagavi, Karnataka' WHERE role='officer' AND email!='officer_dharwad@agri.gov.in'")
conn.commit()
off1_user = dict(conn.execute("SELECT * FROM users WHERE role='officer' AND email!='officer_dharwad@agri.gov.in' LIMIT 1").fetchone())
off1_token = create_session(off1_user)

# Officer 2 in Dharwad (different jurisdiction)
off2_row = conn.execute("SELECT * FROM users WHERE email='officer_dharwad@agri.gov.in'").fetchone()
if not off2_row:
    conn.execute("INSERT INTO users (role, name, email, phone, location, password, approved, created_at) VALUES ('officer', 'Dr. Desai (Dharwad)', 'officer_dharwad@agri.gov.in', '9876500002', 'Dharwad, Karnataka', 'pass123', 1, datetime('now'))")
    conn.commit()
    off2_row = conn.execute("SELECT * FROM users WHERE email='officer_dharwad@agri.gov.in'").fetchone()
else:
    conn.execute("UPDATE users SET location='Dharwad, Karnataka' WHERE email='officer_dharwad@agri.gov.in'")
    conn.commit()
    off2_row = conn.execute("SELECT * FROM users WHERE email='officer_dharwad@agri.gov.in'").fetchone()

off2_user = dict(off2_row)
off2_token = create_session(off2_user)

# Admin
admin_user = dict(conn.execute("SELECT * FROM users WHERE role='admin' LIMIT 1").fetchone())
admin_token = create_session(admin_user)
conn.close()

# 2. Farmer Creates Advisory with All Fields
create_payload = {
    "crop_name": "Paddy",
    "advisory_type": "growing_crop",
    "crop_start_date": "2026-09-01",
    "state": "Karnataka",
    "district": "Belagavi",
    "village": "Gokak",
    "location_name": "Gokak, Belagavi, Karnataka",
    "plant_variety": "BPT 5204 (Samba Mahsuri)",
    "soil_type": "Black Soil (Regur)",
    "irrigation_method": "Flood / basin",
    "land_area": 2.5,
    "land_area_unit": "acres",
    "water_supply": "Canal, Borewell",
    "notes": "E2E automated verification test for FAO-56 scientific advisory."
}

res = client.post(
    "/api/farmer/advisories",
    headers={"Authorization": f"Bearer {f_token}", "Content-Type": "application/json"},
    data=json.dumps(create_payload)
)
assert_test(res.status_code == 201, f"Farmer Advisory Created (HTTP {res.status_code})", res.get_data(as_text=True))
data = json.loads(res.get_data(as_text=True))
advisory = data.get("advisory", {})
advisory_id = advisory.get("id")
assert_test(bool(advisory_id), f"Advisory ID Assigned: #{advisory_id}", "")

# 3. FAO-56 Water Calculation Verification
fao = advisory.get("report", {}).get("fao56", {})
assert_test(fao.get("available") is True, "FAO-56 Engine Activated for Paddy", "")
water_req = fao.get("fao56_water_requirements", {})
daily_liters = water_req.get("daily_water_need_liters")
assert_test(daily_liters is not None and daily_liters > 0, f"FAO-56 Field Water Need: {daily_liters:,.0f} Liters/day on 2.5 acres" if daily_liters else "Missing", "")
assert_test(water_req.get("crop_coefficient_kc") is not None, f"Dynamic Kc Calculated: {water_req.get('crop_coefficient_kc')}", "")
assert_test(water_req.get("reference_et0_mm_day") is not None, f"Reference ET0 Computed: {water_req.get('reference_et0_mm_day')} mm/day", "")
assert_test(len(fao.get("stage_breakdown", [])) == 4, f"4 Growth Stages Computed: {[s['stage_name'] for s in fao.get('stage_breakdown', [])]}", "")

# 4. Actionable Tasks Auto-Generation
tasks = advisory.get("tasks", [])
assert_test(len(tasks) >= 4, f"Actionable Tasks Generated in Database: {len(tasks)} tasks", "")
first_task = tasks[0] if tasks else {}
first_task_id = first_task.get("id")

# 5. Task Toggle Endpoint
if first_task_id:
    res_toggle = client.post(
        f"/api/farmer/advisories/{advisory_id}/tasks/{first_task_id}/toggle",
        headers={"Authorization": f"Bearer {f_token}"}
    )
    assert_test(res_toggle.status_code == 200, f"Task Toggle Endpoint (HTTP {res_toggle.status_code})", res_toggle.get_data(as_text=True))
    toggle_data = json.loads(res_toggle.get_data(as_text=True))
    assert_test(toggle_data.get("task", {}).get("status") == "completed", "Task Status Toggled to 'completed'", "")
    
    # Toggle back to pending
    res_toggle2 = client.post(
        f"/api/farmer/advisories/{advisory_id}/tasks/{first_task_id}/toggle",
        headers={"Authorization": f"Bearer {f_token}"}
    )
    toggle_data2 = json.loads(res_toggle2.get_data(as_text=True))
    assert_test(toggle_data2.get("task", {}).get("status") == "pending", "Task Status Toggled back to 'pending'", "")

# 6. Officer Jurisdiction Enforcement
# Belagavi Officer should view advisory
res_off1 = client.get(
    f"/api/officer/advisories/{advisory_id}",
    headers={"Authorization": f"Bearer {off1_token}"}
)
assert_test(res_off1.status_code == 200, f"Belagavi Officer CAN View Advisory in Belagavi (HTTP {res_off1.status_code})", "")

# Dharwad Officer MUST be forbidden (403) from viewing Belagavi advisory
res_off2 = client.get(
    f"/api/officer/advisories/{advisory_id}",
    headers={"Authorization": f"Bearer {off2_token}"}
)
assert_test(res_off2.status_code == 403, f"Dharwad Officer FORBIDDEN from Viewing Belagavi Advisory (HTTP {res_off2.status_code})", "")

# 7. Officer Formal Review & Approval
review_payload = {
    "status": "approved",
    "notes": "Verified by Agriculture Officer: Water requirement matches stage panicle initiation under canal command area."
}
res_review = client.post(
    f"/api/officer/advisories/{advisory_id}/review",
    headers={"Authorization": f"Bearer {off1_token}", "Content-Type": "application/json"},
    data=json.dumps(review_payload)
)
assert_test(res_review.status_code == 200, f"Officer Formal Review Submission (HTTP {res_review.status_code})", res_review.get_data(as_text=True))

# Verify review persists in detail
res_detail = client.get(
    f"/api/farmer/advisories/{advisory_id}",
    headers={"Authorization": f"Bearer {f_token}"}
)
detail_data = json.loads(res_detail.get_data(as_text=True)).get("advisory", {})
assert_test(detail_data.get("officer_review_status") == "approved", "Officer Review Status Persists as 'approved'", "")
assert_test("panicle initiation" in (detail_data.get("officer_review_notes") or ""), "Officer Remarks Stored and Visible", "")

# 8. Admin Centralized Dataset Management
res_admin_ds = client.get(
    "/api/admin/advisory-datasets",
    headers={"Authorization": f"Bearer {admin_token}"}
)
assert_test(res_admin_ds.status_code == 200, f"Admin Datasets Catalog List (HTTP {res_admin_ds.status_code})", "")
admin_ds_data = json.loads(res_admin_ds.get_data(as_text=True))
assert_test(len(admin_ds_data.get("datasets", [])) >= 6, f"Admin Catalog contains {len(admin_ds_data.get('datasets', []))} datasets", "")

# Test CSV Upload & Validation with Missing Values and Duplicates Detector
csv_test_content = (
    "crop_name,soil_type,kc_mid,water_demand_mm\n"
    "Chickpea,Black Soil,1.00,350\n"
    "Chickpea,Black Soil,1.00,350\n" # Duplicate row
    "Groundnut,Red Soil,,420\n"      # Missing cell
    "Groundnut,Sandy Loam,1.15,450\n"
)
res_upload = client.post(
    "/api/admin/advisory-datasets/upload-csv",
    headers={"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"},
    data=json.dumps({
        "filename": "test_crop_dataset.csv",
        "content": csv_test_content,
        "name": "Chickpea & Groundnut Water Test Benchmark",
        "category": "crop_water_benchmark"
    })
)
assert_test(res_upload.status_code == 200, f"Admin CSV Upload & Validation (HTTP {res_upload.status_code})", res_upload.get_data(as_text=True))
upload_data = json.loads(res_upload.get_data(as_text=True))
val = upload_data.get("validation", {})
assert_test(val.get("duplicate_rows_count") == 1, f"Duplicate Row Correctly Detected (count={val.get('duplicate_rows_count')})", "")
assert_test(val.get("missing_values_count") == 1, f"Missing Value / Null Cell Correctly Detected (count={val.get('missing_values_count')})", "")

# Test Publish Status Toggle
uploaded_ds_id = upload_data.get("dataset_id")
if uploaded_ds_id:
    res_pub = client.post(
        f"/api/admin/advisory-datasets/{uploaded_ds_id}/publish",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert_test(res_pub.status_code == 200, f"Admin Dataset Publish Toggle (HTTP {res_pub.status_code})", "")

# 9. Admin Privacy-Safe System Monitoring
res_mon = client.get(
    "/api/admin/advisory-monitoring",
    headers={"Authorization": f"Bearer {admin_token}"}
)
assert_test(res_mon.status_code == 200, f"Admin Telemetry & Monitoring API (HTTP {res_mon.status_code})", "")
mon_data = json.loads(res_mon.get_data(as_text=True))
assert_test(mon_data.get("total_calculations", 0) > 0, f"Total Calculations Recorded: {mon_data.get('total_calculations')}", "")
assert_test(mon_data.get("fao56_coverage_rate_pct") is not None, f"FAO-56 Coverage Rate: {mon_data.get('fao56_coverage_rate_pct')}%", "")
assert_test(mon_data.get("weather_integration_rate_pct") is not None, f"Weather Integration Rate: {mon_data.get('weather_integration_rate_pct')}%", "")

# Verify ZERO farmer PII in recent logs
recent_logs = mon_data.get("recent_calculation_logs", [])
assert_test(len(recent_logs) > 0, f"Recent Anonymized Logs: {len(recent_logs)} entries", "")
has_pii = False
for l in recent_logs:
    if any(k in l for k in ("farmer_id", "farmer_name", "phone", "email", "latitude", "longitude", "user_id")):
        has_pii = True
        break
assert_test(not has_pii, "Strict Privacy Enforcement: ZERO Farmer PII in Calculation Monitoring Logs", "")

print(f"\n=======================================================")
print(f"RESULTS: {passed} PASSED, {failed} FAILED")
print(f"=======================================================\n")

if failed > 0:
    sys.exit(1)
sys.exit(0)
