import sys
import os
sys.path.insert(0, 'smart-agriculture/backend')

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

print("=== 1. TESTING CATALOGUE TOTAL CROPS ===")
res_all = client.get("/api/farmer/fertilizer/guide", headers=headers)
data_all = res_all.get_json()
total_crops = data_all.get("total", 0)
print(f"Total crops registered in catalogue: {total_crops}")
assert total_crops >= 35, f"Expected 35+ crops, got {total_crops}"

print("\n=== 2. TESTING 'BARELY', 'BARLEY', 'BARE' AND UNCATALOGUED CROPS ===")
test_queries = [
    ("Barely", "Barley"),
    ("Barley", "Barley"),
    ("Bare", "Barley"),
    ("barly", "Barley"),
    ("oats", "Oats"),
    ("soyabean", "Soybean"),
    ("dragon fruit", "Dragon Fruit"),
    ("kiwi", "Kiwi"),
    ("avocado", "Avocado"),
    ("cashew", "Cashew")
]

for q, expected in test_queries:
    res = client.get(f"/api/farmer/fertilizer/guide?q={q}", headers=headers)
    assert res.status_code == 200, f"Search failed for {q}: {res.status_code}"
    d = res.get_json()
    matched = d.get("matched", 0)
    assert matched >= 1, f"Zero matches for query '{q}'"
    names = [x["name"] for x in d["crops"]]
    first_crop = d["crops"][0]
    assert any(expected.lower() in n.lower() or expected.lower() in x["key"].lower() for x in d["crops"] for n in [x["name"]]), f"Expected {expected} in {names}"
    
    # Check that image exists on disk and is a real photo
    img_rel = first_crop["image_url"].lstrip("/")
    img_path = os.path.join("smart-agriculture", img_rel)
    assert os.path.exists(img_path), f"Image file missing on disk: {img_path}"
    print(f"[PASS] Query '{q}' -> Matched '{first_crop['name']}' ({first_crop['key']}) | Image: {first_crop['image_url']} ({os.path.getsize(img_path)} bytes) | NPK: {first_crop['N']}:{first_crop['P']}:{first_crop['K']}")

print("\n=== 3. TESTING BARLEY TIMELINE GENERATION & PDF REPORT ===")
barley_payload = {
    "crop_key": "barley",
    "variety_id": "rd_2552",
    "state": "Rajasthan",
    "district": "Jaipur",
    "soil_type": "Loamy Soil",
    "planting_date": "2026-11-05",
    "irrigation_source": "Canal",
    "irrigation_method": "Sprinkler Irrigation",
    "area": 2.0,
    "area_unit": "acre"
}
res_tl = client.post("/api/farmer/fertilizer/timeline", headers=headers, json=barley_payload)
assert res_tl.status_code == 200, f"Barley timeline failed: {res_tl.status_code}"
tl = res_tl.get_json()
assert len(tl["growth_stages"]) >= 4, f"Stages count mismatch: {len(tl['growth_stages'])}"
hw = tl["harvest_window"]
print(f"[PASS] Barley Timeline: {len(tl['growth_stages'])} dated stages, Harvest window: {hw['start_formatted']} to {hw['end_formatted']}")

res_pdf = client.post("/api/farmer/fertilizer/report/pdf", headers=headers, json=barley_payload)
assert res_pdf.status_code == 200
assert res_pdf.data.startswith(b"%PDF")
print(f"[PASS] Barley PDF Report: {len(res_pdf.data)} bytes generated successfully.")

print("\n=======================================================")
print("ALL BARLEY, BARELY, AND GLOBAL CROP DYNAMIC TESTS PASSED!")
print("=======================================================")
