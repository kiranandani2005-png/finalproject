import sys
import json
sys.path.insert(0, 'backend')
from app import app
from auth import create_session
from database import get_conn

client = app.test_client()
conn = get_conn()
user = dict(conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone())
conn.close()
token = create_session(user)

payload = {
    "location_name": "Kaladgi, Bagalkot",
    "soil_type": "Red Sandy Loam / Alluvial Loam",
    "water_supply": "Canal / Ghataprabha River Basin",
    "season": "Year-Round / Perennial",
    "duration_preference": "any"
}

res = client.post(
    "/api/farmer/cropmatch",
    headers={"Authorization": f"Bearer {token}"},
    json=payload
)
print("Status:", res.status_code)
data = res.get_json()
crops = data.get("recommended_crops", [])
print(f"Total recommended crops for Kaladgi: {len(crops)}")
if crops:
    print("Crop object keys:", list(crops[0].keys()))
for i, c in enumerate(crops[:6], 1):
    c_name = c.get("crop_name") or c.get("name") or c.get("title")
    print(f" {i}. {c_name} | Score: {c.get('suitability_score')} | Evidence: {c.get('evidence', {}).get('status_tag')} | Area: {c.get('evidence', {}).get('area_display')}")

