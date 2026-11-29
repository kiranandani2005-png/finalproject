"""Smoke-test Advisory v2 endpoints with a temp DB (no network writes)."""
import json
import os
import sqlite3
import sys
import tempfile
from datetime import datetime, timedelta

from flask import Flask

backend = "e:/Major/smart-agriculture/backend"
sys.path.insert(0, backend)
os.chdir(backend)

import database as db

tmp = tempfile.mkdtemp()
db.DB_PATH = os.path.join(tmp, "v2.db")
db.init_db()
conn = db.get_conn()
cols = [r[1] for r in conn.execute("PRAGMA table_info(personal_advisories)").fetchall()]
tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
conn.close()
required_columns = (
       "advisory_type", "crop_start_date", "soil_type", "water_supply", "plant_variety",
       "land_area", "land_area_unit", "irrigation_method", "reported_crop_stage",
       "water_availability", "farmer_question", "workflow_status", "advisory_report_json",
)
print("columns_ok:", all(k in cols for k in required_columns))
print("images_table:", "advisory_soil_images" in tables)
print("followups_table:", "advisory_followups" in tables)

os.environ["SKIP_AUTH"] = "1"
import advisory as adv

print("options:", adv.ADVISORY_TYPES, len(adv.SOIL_TYPE_OPTIONS), len(adv.WATER_SUPPLY_OPTIONS))
print("days_since:", adv._days_since_start("2026-09-01", "2026-09-22 10:00:00"))
print("days_none:", adv._days_since_start(None, "2026-09-22 10:00:00"))
sample = {"hourly": {"precipitation": [0] * 20 + [2, 3]}, "daily": {"precipitation_sum": [0], "temperature_2m_max": [37]}}
print("rules_alerts:", len(adv._evaluate_report_rules(sample, "borewell irrigation").get("alerts", [])))
row = {"id": 1, "crop_name": "Paddy", "advisory_type": "growing_crop",
       "crop_start_date": "2026-09-01", "soil_type": "Black Soil (Regur)",
       "water_supply": "Borewell", "generated_at": "2026-09-22 10:00:00",
       "created_at": "2026-09-22 10:00:00"}
detail = adv._build_advisory_detail(row, sample, {"status": "unavailable"}, [])
print("report_keys:", sorted(detail.keys()))
print("request_keys:", sorted(detail["request"].keys()))

adv._geocode_india = lambda _location: {
    "latitude": 16.18, "longitude": 74.82, "location_detail": "Test Taluk, Test District, Karnataka",
}
adv._fetch_weather = lambda lat, lon, attempts=3: {
    "status": "available", "provider": "Open-Meteo",
    "retrieved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "requested_latitude": lat, "requested_longitude": lon,
    "current": {"temperature_2m": 26, "relative_humidity_2m": 70, "rain": 0},
    "daily": {"time": [], "precipitation_sum": [], "temperature_2m_max": []},
}
adv._fetch_satellite_snapshot = lambda _lat, _lon: {
    "status": "unavailable", "provider": "mosdac", "message": "No observation in workflow test.",
}

from auth import create_session

app = Flask(__name__)
app.register_blueprint(adv.advisory_bp)
client = app.test_client()


def session_for(role, name, email):
    conn = db.get_conn()
    user_id = conn.execute(
         "INSERT INTO users (role,name,email,password,approved,created_at) VALUES (?,?,?,?,1,?)",
         (role, name, email, "test", db.now()),
    ).lastrowid
    conn.commit()
    user = dict(conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone())
    conn.close()
    return create_session(user)


farmer_token = session_for("farmer", "Workflow Farmer", "workflow-farmer@test.local")
other_farmer_token = session_for("farmer", "Other Farmer", "workflow-other@test.local")
officer_token = session_for("officer", "Workflow Officer", "workflow-officer@test.local")
admin_token = session_for("admin", "Workflow Admin", "workflow-admin@test.local")


def request(method, path, token, payload=None):
    return client.open(path, method=method, json=payload,
                          headers={"Authorization": "Bearer " + token})


headers = {"Authorization": "Bearer " + farmer_token}
created = request("POST", "/api/farmer/advisories", farmer_token, {
    "crop_name": "Tomato", "advisory_type": "growing_crop",
    "crop_start_date": (datetime.now().date() - timedelta(days=35)).isoformat(),
    "location_name": "Test Village", "location_detail": "Test Taluk, Test District, Karnataka",
    "latitude": 16.18, "longitude": 74.82, "plant_variety": "Local variety",
    "land_area": 1.5, "land_area_unit": "acres", "soil_type": "Red Soil",
    "water_supply": "Borewell", "irrigation_method": "Drip",
    "reported_crop_stage": "Flowering", "water_availability": "Limited",
    "farmer_question": "Leaves are turning yellow.", "notes": "Recent rain.",
})
advisory = created.get_json().get("advisory", {})
advisory_id = advisory.get("id")
print("create_context:", created.status_code == 201 and advisory.get("plant_variety") == "Local variety"
       and advisory.get("land_area") == 1.5 and advisory.get("reported_crop_stage") == "Flowering")
print("report_persisted:", bool(advisory.get("generated_advisory"))
       and advisory["report"]["recommendation_availability"]["nutrient_schedule"] == "unavailable")

followup = request("POST", f"/api/farmer/advisories/{advisory_id}/follow-ups", farmer_token,
                      {"message": "I checked the leaves and yellowing is still present."})
print("followup_saved:", followup.status_code == 201
       and "Tomato" in followup.get_json()["followup"]["system_response"])
print("followup_owner_enforced:", request("POST", f"/api/farmer/advisories/{advisory_id}/follow-ups",
       other_farmer_token, {"message": "Should not access"}).status_code == 404)

help_request = request("POST", f"/api/farmer/advisories/{advisory_id}/request-officer", farmer_token)
officer_detail = request("GET", f"/api/officer/advisories/{advisory_id}", officer_token).get_json()["advisory"]
print("officer_help_visible:", help_request.status_code == 200
       and officer_detail.get("workflow_status") == "officer_assistance_requested"
       and len(officer_detail.get("followups", [])) == 1)

guidance = request("POST", f"/api/officer/advisories/{advisory_id}/guidance", officer_token,
                      {"guidance_type": "Field review", "content": "Please share a clear image of affected leaves."})
farmer_detail = request("GET", f"/api/farmer/advisories/{advisory_id}", farmer_token).get_json()["advisory"]
print("officer_response_persisted:", guidance.status_code == 201
       and farmer_detail.get("workflow_status") == "officer_responded"
       and len(farmer_detail.get("guidance", [])) == 1)
admin_detail = request("GET", f"/api/admin/advisories/{advisory_id}", admin_token).get_json()["advisory"]
print("admin_visibility:", admin_detail.get("farmer_name") == "Workflow Farmer"
       and len(admin_detail.get("followups", [])) == 1)

new_crop = request("POST", "/api/farmer/advisories", farmer_token,
                      {"crop_name": "Maize", "advisory_type": "new_crop", "location_name": "Test Village",
                       "latitude": 16.18, "longitude": 74.82})
new_advisory = new_crop.get_json().get("advisory", {})
print("new_crop_has_no_invented_start:", new_crop.status_code == 201
       and new_advisory.get("crop_start_date") is None
       and new_advisory.get("report", {}).get("lifecycle", {}).get("current_stage") is None)
print("invalid_area_rejected:", request("POST", "/api/farmer/advisories", farmer_token,
       {"crop_name": "Maize", "location_name": "Test Village", "land_area": -1,
        "latitude": 16.18, "longitude": 74.82}).status_code == 400)
resolved = request("POST", f"/api/farmer/advisories/{advisory_id}/resolve", farmer_token)
print("farmer_resolve:", resolved.status_code == 200
       and request("GET", f"/api/farmer/advisories/{advisory_id}", farmer_token)
       .get_json()["advisory"].get("workflow_status") == "resolved")
print("V2_SMOKE_OK")

