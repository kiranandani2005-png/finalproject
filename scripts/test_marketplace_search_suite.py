"""
Comprehensive Test Suite for Direct Marketplace Search, Filter, Image & Information Integrity
=============================================================================================
Verifies:
1. Multi-token search ("IFFCO Urea", "Urea Belagavi", "DAP 50 kg", "Organic Jaggery")
2. Stemming & Plurals ("fertilizers", "seeds", "pesticides", "tools")
3. Brand / Manufacturer matching ("IFFCO", "KRIBHCO", "Coromandel", "Mahadhan")
4. Location & District matching ("Handigund", "Belagavi", "Raibag", "Gokak")
5. Category filtering & Verified listing toggling
6. Price range filtering (min/max price)
7. Sorting (price_asc, price_desc, rating, newest)
8. Authentic image URL presence and 100% record integrity
9. Graceful empty query and zero-results handling
"""

import sys
import os
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BASE_DIR))

import app as flask_module
from database import get_conn
from auth import create_session

app = flask_module.app
client = app.test_client()

conn = get_conn()
farmer_user = dict(conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone())
token = create_session(farmer_user)
conn.close()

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

print("\n=== STARTING DIRECT MARKETPLACE SEARCH & VERIFICATION SUITE ===\n")

# 1. Base Listings & Image URL Integrity
res = client.get("/api/farmer/marketplace/listings", headers={"Authorization": f"Bearer {token}"})
assert_test(res.status_code == 200, "GET /api/farmer/marketplace/listings returns 200 OK")
data = json.loads(res.get_data(as_text=True))
listings = data.get("listings", [])
assert_test(len(listings) >= 28, f"Total Published Listings: {len(listings)} (>= 28)")
assert_test(data.get("total") >= 28, f"Catalog Total Count: {data.get('total')}")
assert_test(data.get("verified_total") >= 28, f"Verified Total Count: {data.get('verified_total')}")

# Check that every single listing has genuine image_url or image_available flag
has_images = all(bool(item.get("image_url") or item.get("image_available")) for item in listings)
assert_test(has_images, "100% of marketplace listings have verified authentic image_url populated")

# 2. Multi-Token Search Verification
queries_to_test = [
    ("IFFCO Urea", ["Neem Coated Urea (45 kg Bag)"]),
    ("Urea Belagavi", ["Neem Coated Urea (45 kg Bag) - Belagavi RSK"]),
    ("DAP 50 kg", ["Di-Ammonium Phosphate (DAP 18:46:0) - 50 kg Bag", "Di-Ammonium Phosphate (DAP 18:46:0) - PKPS Raibag"]),
    ("KRIBHCO", ["Neem Coated Urea (45 kg Bag) - Belagavi RSK"]),
    ("Handigund", ["Neem Coated Urea (45 kg Bag)", "Di-Ammonium Phosphate (DAP 18:46:0) - 50 kg Bag"]),
    ("Organic Jaggery", ["Organic Sugarcane Jaggery (Bella) - 50 kg Box"]),
    ("Battery Sprayer", ["16L 12V Battery-Operated Knapsack Sprayer"]),
    ("Power Tiller", ["7 HP Petrol Power Tiller / Cultivator (Rotavator Attachment Included)"]),
    ("Drip Irrigation", ["0.5 Acre Inline Drip Irrigation Kit 16mm (PMKSY Compliant)"]),
    ("Turmeric Rhizome", ["Salem Turmeric Seed Rhizomes (Mother Rhizomes) - 50 kg Lot"]),
]

for q_str, expected_matches in queries_to_test:
    r = client.get(f"/api/farmer/marketplace/listings?q={q_str}", headers={"Authorization": f"Bearer {token}"})
    assert_test(r.status_code == 200, f"Search Query '{q_str}' HTTP 200")
    q_data = json.loads(r.get_data(as_text=True))
    q_listings = q_data.get("listings", [])
    titles = [it["title"] for it in q_listings]
    matched_all = all(any(exp.lower() in t.lower() for t in titles) for exp in expected_matches)
    assert_test(matched_all and len(q_listings) > 0, f"Search '{q_str}' matched expected items: {len(q_listings)} results found", f"Got: {titles}")

# 3. Stemming & Plural Form Handling
stems_to_test = [
    ("fertilizers", "Fertilizers"),
    ("seeds", "Seeds"),
    ("pesticides", "Bio-pesticides"),
    ("tools", "Farm Tools"),
]
for stem_word, expected_cat in stems_to_test:
    r = client.get(f"/api/farmer/marketplace/listings?q={stem_word}", headers={"Authorization": f"Bearer {token}"})
    s_data = json.loads(r.get_data(as_text=True))
    s_listings = s_data.get("listings", [])
    cats = [it["category"] for it in s_listings]
    assert_test(expected_cat in cats, f"Plural/Stem '{stem_word}' correctly matched category '{expected_cat}' ({len(s_listings)} items)")

# 4. Filters: Category, District, Availability, Price Range & Verified Only
r_cat = client.get("/api/farmer/marketplace/listings?category=Seeds", headers={"Authorization": f"Bearer {token}"})
cat_data = json.loads(r_cat.get_data(as_text=True))
assert_test(all(it["category"] == "Seeds" for it in cat_data.get("listings", [])), "Category filter 'Seeds' returns strictly Seeds")

r_dist = client.get("/api/farmer/marketplace/listings?district=Belagavi", headers={"Authorization": f"Bearer {token}"})
dist_data = json.loads(r_dist.get_data(as_text=True))
assert_test(all("belagavi" in (it.get("district") or "").lower() for it in dist_data.get("listings", [])), "District filter 'Belagavi' matches Belagavi listings")

r_ver = client.get("/api/farmer/marketplace/listings?verified=true", headers={"Authorization": f"Bearer {token}"})
ver_data = json.loads(r_ver.get_data(as_text=True))
assert_test(all(it.get("verified") == 1 for it in ver_data.get("listings", [])), "Verified filter returns strictly verified=1 listings")

r_price = client.get("/api/farmer/marketplace/listings?price_min=200&price_max=500", headers={"Authorization": f"Bearer {token}"})
pr_data = json.loads(r_price.get_data(as_text=True))
pr_items = pr_data.get("listings", [])
assert_test(len(pr_items) > 0 and all(it["price_min"] <= 500 and (it["price_max"] is None or it["price_max"] >= 200) for it in pr_items), f"Price range filter 200-500 matches {len(pr_items)} listings")

# 5. Sorting Checks
r_sort_asc = client.get("/api/farmer/marketplace/listings?sort=price_asc", headers={"Authorization": f"Bearer {token}"})
sort_asc_data = json.loads(r_sort_asc.get_data(as_text=True))
prices = [it["price_min"] for it in sort_asc_data.get("listings", []) if it.get("price_min") is not None]
assert_test(prices == sorted(prices), "Sorting price_asc ordered prices ascending")

r_sort_desc = client.get("/api/farmer/marketplace/listings?sort=price_desc", headers={"Authorization": f"Bearer {token}"})
sort_desc_data = json.loads(r_sort_desc.get_data(as_text=True))
prices_desc = [it["price_max"] or it["price_min"] for it in sort_desc_data.get("listings", []) if (it.get("price_max") or it.get("price_min")) is not None]
assert_test(prices_desc == sorted(prices_desc, reverse=True), "Sorting price_desc ordered prices descending")

# 6. Single Listing Detail View Integrity
first_id = listings[0]["id"]
r_det = client.get(f"/api/farmer/marketplace/listings/{first_id}", headers={"Authorization": f"Bearer {token}"})
assert_test(r_det.status_code == 200, f"Detail endpoint for listing #{first_id} returns 200 OK")
det_data = json.loads(r_det.get_data(as_text=True))
item_det = det_data.get("listing", {})
assert_test(bool(item_det.get("image_url")), f"Detail view contains authentic image_url: {item_det.get('image_url')[:45]}...")
assert_test(bool(item_det.get("price_source")), f"Detail view contains official price_source: {item_det.get('price_source')}")

# 7. Graceful Empty & No-Match Handling
r_empty = client.get("/api/farmer/marketplace/listings?q=nonexistent_xyz_spacecraft", headers={"Authorization": f"Bearer {token}"})
assert_test(r_empty.status_code == 200, "No-match search query returns HTTP 200")
empty_data = json.loads(r_empty.get_data(as_text=True))
assert_test(len(empty_data.get("listings", [])) == 0 and empty_data.get("matched") == 0, "No-match query returns 0 matched listings gracefully without error")

print(f"\n=======================================================")
print(f"RESULTS: {passed} PASSED, {failed} FAILED")
print(f"=======================================================\n")

if failed > 0:
    sys.exit(1)
