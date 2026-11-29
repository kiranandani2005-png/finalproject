import sys, os, json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app import app
from database import get_conn
from auth import create_session

client = app.test_client()

# Fetch an existing farmer token or login
conn = get_conn()
row = conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone()
conn.close()

if not row:
    print("No farmer user found in DB")
    sys.exit(1)

user_dict = dict(row)
token = create_session(user_dict)
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

print(f"Testing with Farmer User ID: {user_dict['id']}, Name: {user_dict['name']}")

# 1. Test Guide List
res1 = client.get("/api/farmer/fertilizer/guide", headers=headers)
assert res1.status_code == 200, f"Guide list failed: {res1.status_code}"
data1 = res1.get_json()
assert data1["total"] >= 14, f"Total crops less than 14: {data1['total']}"
print(f"[PASS] Fertilizer Guide List: {data1['matched']} crops returned.")

# Test search by variety name (e.g. '0238' for Sugarcane Co 0238, or 'Basmati')
res1_search = client.get("/api/farmer/fertilizer/guide?q=0238", headers=headers)
data1_s = res1_search.get_json()
assert any(c["key"] == "sugarcane" for c in data1_s["crops"]), "Search by variety '0238' did not find sugarcane"
print(f"[PASS] Dynamic Search for variety '0238' matched: {[c['name'] for c in data1_s['crops']]}")

# 2. Test Crop Guide Details for Sugarcane, Maize, Rice, Cotton, Groundnut
for crop_key in ["sugarcane", "maize", "paddy", "cotton", "groundnut"]:
    res_crop = client.get(f"/api/farmer/fertilizer/guide/{crop_key}", headers=headers)
    assert res_crop.status_code == 200, f"Guide crop {crop_key} failed: {res_crop.status_code}"
    c_data = res_crop.get_json()
    assert len(c_data.get("varieties", [])) >= 3, f"Crop {crop_key} has fewer than 3 varieties"
    print(f"[PASS] {crop_key.title()} Guide: {len(c_data['varieties'])} ICAR varieties verified. ({', '.join([v['name'] for v in c_data['varieties']])})")

# 3. Test Timeline Generation for Sugarcane (Co 86032)
payload_sc = {
    "crop_key": "sugarcane",
    "variety_id": "co_86032",
    "state": "Karnataka",
    "district": "Mandya",
    "soil_type": "Black Soil (Regur / Vertisol)",
    "planting_date": "2026-11-01",
    "irrigation_source": "Canal",
    "irrigation_method": "Drip / Micro-Irrigation",
    "area": 2.5,
    "area_unit": "acre"
}
res_tl = client.post("/api/farmer/fertilizer/timeline", headers=headers, json=payload_sc)
assert res_tl.status_code == 200, f"Timeline POST failed: {res_tl.status_code}"

# Verify GET method is also supported seamlessly
res_tl_get = client.get("/api/farmer/fertilizer/timeline", headers=headers, query_string=payload_sc)
assert res_tl_get.status_code == 200, f"Timeline GET failed: {res_tl_get.status_code}"
print("[PASS] Timeline Endpoint: verified BOTH POST and GET methods (no 405 error).")
tl_data = res_tl.get_json()
assert len(tl_data["growth_stages"]) == 4, f"Sugarcane stages count wrong: {len(tl_data['growth_stages'])}"
assert "DRIP" in tl_data["growth_stages"][0]["irrigation"], "Drip not in irrigation description"
assert "Black Soil" in tl_data["soil_adaptation"]["title"], "Soil adaptation title mismatch"
assert "bags_50kg" in tl_data["npk_summary"]["fertilizer_products"][0], "Missing fertilizer bags"
print(f"[PASS] Sugarcane Timeline: {len(tl_data['growth_stages'])} dated stages, harvest window: {tl_data['harvest_window']['start_formatted']} to {tl_data['harvest_window']['end_formatted']}")

# 4. Test Timeline Generation for Groundnut (TMV 2)
payload_gn = {
    "crop_key": "groundnut",
    "variety_id": "tmv_2",
    "state": "Tamil Nadu",
    "district": "Tindivanam",
    "soil_type": "Red Sandy Loam",
    "planting_date": "2026-11-15",
    "irrigation_source": "Borewell",
    "irrigation_method": "Sprinkler Irrigation",
    "area": 1.5,
    "area_unit": "acre"
}
res_tl_gn = client.post("/api/farmer/fertilizer/timeline", headers=headers, json=payload_gn)
assert res_tl_gn.status_code == 200, f"Groundnut timeline failed: {res_tl_gn.status_code}"
tl_gn_data = res_tl_gn.get_json()
assert len(tl_gn_data["growth_stages"]) == 5, "Groundnut stages mismatch"
# Pegging stage checks
pegging = tl_gn_data["growth_stages"][2]
assert "GYPSUM" in pegging["nutrient"], "Missing Gypsum in Groundnut pegging stage"
assert "DO NOT disturb soil" in pegging["weed"], "Missing weed warning in pegging stage"
print(f"[PASS] Groundnut Timeline: {len(tl_gn_data['growth_stages'])} dated stages, Gypsum verified, Pegging weed restriction verified.")

# 5. Test PDF Report Download
res_pdf = client.post("/api/farmer/fertilizer/report/pdf", headers=headers, json=payload_sc)
assert res_pdf.status_code == 200, f"PDF generation POST failed: {res_pdf.status_code}"
assert res_pdf.mimetype == "application/pdf", f"Invalid mimetype: {res_pdf.mimetype}"
pdf_bytes = res_pdf.data
assert len(pdf_bytes) > 2000, f"PDF too small: {len(pdf_bytes)} bytes"
assert pdf_bytes.startswith(b"%PDF"), "Response is not a valid PDF binary"

res_pdf_get = client.get("/api/farmer/fertilizer/report/pdf", headers=headers, query_string=payload_sc)
assert res_pdf_get.status_code == 200, f"PDF generation GET failed: {res_pdf_get.status_code}"
assert res_pdf_get.data.startswith(b"%PDF"), "GET Response is not a valid PDF binary"
print(f"[PASS] PDF Download Endpoint: Valid PDF binary generated ({len(pdf_bytes)} bytes) for both POST and GET.")

# 6. Test Existing Soil-Test Deficit Calculator
calc_payload = {
    "crop_key": "maize",
    "N": 40.0,
    "P": 25.0,
    "K": 20.0,
    "area": 2.0,
    "area_unit": "acre"
}
res_calc = client.post("/api/farmer/fertilizer/analysis", headers=headers, json=calc_payload)
assert res_calc.status_code == 200, f"Analysis failed: {res_calc.status_code}"
calc_data = res_calc.get_json()
assert calc_data["analysis"]["available"] is True, "Analysis not available"
assert len(calc_data["analysis"]["products"]) > 0, "No product recommendations"
print(f"[PASS] Soil-Test Calculator: Deficit analysis and product conversions intact.")

# 7. Test Real Crop Photograph Assets Existence on Disk
guide_all = client.get("/api/farmer/fertilizer/guide", headers=headers).get_json()
checked_images = 0
for crop in guide_all.get("crops", []):
    img_rel = crop.get("image_url", "").lstrip("/")
    img_full = os.path.join(REPO_ROOT, img_rel)
    assert os.path.exists(img_full), f"Real image missing on disk for {crop['name']}: {img_full}"
    checked_images += 1
print(f"[PASS] Real Crop Photographs: Verified {checked_images} real photos exist on disk.")

# 8. Test Turmeric (Haldi) Specific Cultivation & Cutoff Rules
res_turmeric = client.get("/api/farmer/fertilizer/guide?q=turmeric", headers=headers)
assert res_turmeric.status_code == 200
turmeric_data = res_turmeric.get_json()
assert turmeric_data["matched"] >= 1, "Turmeric search returned 0 results"
turmeric_crop = [c for c in turmeric_data["crops"] if c["key"] == "turmeric"][0]
assert "June" in turmeric_crop["recommended_sowing"], f"Expected June sowing, got: {turmeric_crop['recommended_sowing']}"
assert "Jan" in turmeric_crop["recommended_sowing"] or "Feb" in turmeric_crop["recommended_sowing"], f"Expected Jan/Feb cutoff in: {turmeric_crop['recommended_sowing']}"

# Fetch turmeric varieties
res_turmeric_guide = client.get("/api/farmer/fertilizer/guide/turmeric", headers=headers)
assert res_turmeric_guide.status_code == 200
turmeric_guide_data = res_turmeric_guide.get_json()
v_names = [v["name"] for v in turmeric_guide_data["varieties"]]
assert any("Pratibha" in n for n in v_names), f"Missing IISR Pratibha in {v_names}"
assert any("Kedaram" in n for n in v_names), f"Missing IISR Kedaram in {v_names}"

# Generate Turmeric Timeline with June planting date
payload_turmeric = {
    "crop_key": "turmeric",
    "variety_id": "iisr_pratibha",
    "state": "Karnataka",
    "district": "Chamarajanagar",
    "soil_type": "Red Sandy Loam",
    "planting_date": "2026-06-15",
    "irrigation_source": "Borewell",
    "irrigation_method": "Drip / Micro-Irrigation",
    "area": 1.0,
    "area_unit": "acre"
}
res_tl_turmeric = client.post("/api/farmer/fertilizer/timeline", headers=headers, json=payload_turmeric)
assert res_tl_turmeric.status_code == 200, f"Turmeric timeline failed: {res_tl_turmeric.status_code}"
tl_turmeric = res_tl_turmeric.get_json()
hw = tl_turmeric["harvest_window"]
assert "Jan" in hw["start_formatted"] or "Feb" in hw["start_formatted"], f"Harvest start not Jan/Feb: {hw}"
assert "Jan" in hw["end_formatted"] or "Feb" in hw["end_formatted"], f"Harvest end not Jan/Feb: {hw}"
final_stage = tl_turmeric["growth_stages"][-1]
assert "CUTOFF" in final_stage["irrigation"], f"Final stage missing cutoff instruction: {final_stage['irrigation']}"
print(f"[PASS] Turmeric Cultivation & Cutoff Rules: June sowing -> Jan/Feb harvest ({hw['start_formatted']} to {hw['end_formatted']}), zero irrigation cutoff verified.")

# 9. Test Dynamic Search for Uncatalogued Crop (Garlic / Mustard)
res_garlic = client.get("/api/farmer/fertilizer/guide?q=garlic", headers=headers)
assert res_garlic.status_code == 200
garlic_data = res_garlic.get_json()
assert garlic_data["matched"] >= 1, "Dynamic garlic lookup returned 0 crops"
garlic_crop = [c for c in garlic_data["crops"] if "garlic" in c["key"]][0]
assert os.path.exists(os.path.join("smart-agriculture", garlic_crop["image_url"].lstrip("/"))), f"Garlic image missing: {garlic_crop['image_url']}"
print(f"[PASS] Dynamic Crop Search: Successfully resolved '{garlic_crop['name']}' with verified photo and agronomic profile.")

print("\n=======================================================")
print("ALL 9/9 END-TO-END FERTILIZER & TIMELINE TESTS PASSED!")
print("=======================================================")
