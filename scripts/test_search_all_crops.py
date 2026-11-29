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

test_queries = [
    ("manago", "Mango"),
    ("mango", "Mango"),
    ("apple", "Apple"),
    ("appple", "Apple"),
    ("wheat", "Wheat"),
    ("maize", "Maize"),
    ("turmeric", "Turmeric"),
    ("onion", "Onion"),
    ("garlic", "Garlic"),
    ("mustard", "Mustard")
]

print("=== TESTING SEARCH AND DYNAMIC RESOLUTION FOR ALL CROPS ===")
for q, expected in test_queries:
    res = client.get(f"/api/farmer/fertilizer/guide?q={q}", headers=headers)
    assert res.status_code == 200, f"Search failed for {q}: {res.status_code}"
    data = res.get_json()
    assert data["matched"] >= 1, f"Zero matches for query '{q}'"
    first_crop = data["crops"][0]
    assert expected.lower() in first_crop["name"].lower() or expected.lower() in first_crop["key"].lower(), f"Expected {expected} in {first_crop['name']}"
    
    # Check that image exists on disk and is a real photo
    img_rel = first_crop["image_url"].lstrip("/")
    img_path = os.path.join("smart-agriculture", img_rel)
    assert os.path.exists(img_path), f"Image does not exist on disk: {img_path}"
    assert os.path.getsize(img_path) > 10000, f"Image file too small or empty: {img_path}"
    print(f"[PASS] Query '{q}' -> Matched '{first_crop['name']}' | Real Photo: {first_crop['image_url']} ({os.path.getsize(img_path)} bytes)")

print("\n=== TESTING DETAILS PAGE & TIMELINE GENERATION FOR DYNAMIC CROPS ===")
# Test Mango details page
res_mango = client.get("/api/farmer/fertilizer/guide/mango", headers=headers)
assert res_mango.status_code == 200, f"Mango guide failed: {res_mango.status_code}"
mango_guide = res_mango.get_json()
assert len(mango_guide["varieties"]) >= 3, f"Fewer than 3 varieties for mango: {len(mango_guide['varieties'])}"
print(f"[PASS] Mango Guide Details: {len(mango_guide['varieties'])} verified varieties ({', '.join([v['name'] for v in mango_guide['varieties']])})")

# Test Mango timeline generation
mango_payload = {
    "crop_key": "mango",
    "variety_id": "alphonso",
    "state": "Karnataka",
    "district": "Dharwad",
    "soil_type": "Red Sandy Loam",
    "planting_date": "2026-07-15",
    "irrigation_source": "Borewell",
    "irrigation_method": "Drip / Micro-Irrigation",
    "area": 2.0,
    "area_unit": "acre"
}
res_tl_mango = client.post("/api/farmer/fertilizer/timeline", headers=headers, json=mango_payload)
assert res_tl_mango.status_code == 200, f"Mango timeline failed: {res_tl_mango.status_code}"
tl_mango_data = res_tl_mango.get_json()
assert len(tl_mango_data["growth_stages"]) >= 4, f"Mango stages count mismatch: {len(tl_mango_data['growth_stages'])}"
print(f"[PASS] Mango Timeline: {len(tl_mango_data['growth_stages'])} dated stages, Harvest window: {tl_mango_data['harvest_window']['start_formatted']} to {tl_mango_data['harvest_window']['end_formatted']}")

# Test PDF report download for Mango
res_pdf_mango = client.post("/api/farmer/fertilizer/report/pdf", headers=headers, json=mango_payload)
assert res_pdf_mango.status_code == 200
assert res_pdf_mango.data.startswith(b"%PDF")
print(f"[PASS] Mango PDF Report: {len(res_pdf_mango.data)} bytes generated successfully.")

print("\n=======================================================")
print("ALL SEARCH & DYNAMIC CROP TESTS PASSED WITH REAL IMAGES!")
print("=======================================================")
