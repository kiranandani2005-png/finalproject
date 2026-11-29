import sys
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
    "location_name": "Badami, Bagalkot",
    "soil_type": "Red Sandy Loam",
    "water_supply": "Borewell / Drip Irrigation",
    "season": "Kharif (Monsoon)",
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
print(f"Total recommended crops for Badami, Bagalkot: {len(crops)}")
for i, c in enumerate(crops[:8], 1):
    c_name = c.get("crop_name") or c.get("name")
    print(f" {i}. {c_name} | Score: {c.get('suitability_score')}")
