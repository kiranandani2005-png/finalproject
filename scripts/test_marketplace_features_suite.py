import sys
import os
import io
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BASE_DIR))

import app as flask_module
from database import get_conn
from auth import create_session

app = flask_module.app

def test_marketplace_suite():
    client = app.test_client()

    conn = get_conn()
    officer = conn.execute("SELECT * FROM users WHERE role IN ('officer', 'admin') LIMIT 1").fetchone()
    if not officer:
        officer = conn.execute("SELECT * FROM users LIMIT 1").fetchone()
    officer_user = dict(officer)
    conn.close()

    token = create_session(officer_user)
    headers = {"Authorization": f"Bearer {token}"}

    print(f"Testing as user {officer_user['name']} (role: {officer_user['role']})")

    # 1. Test Filter: District filtering strictly isolates products
    res = client.get("/api/farmer/marketplace/listings?district=Belagavi", headers=headers)
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    data = res.get_json()
    assert len(data["listings"]) > 0, "Expected Belagavi listings"
    for item in data["listings"]:
        dist = (item.get("district") or "").lower()
        loc = (item.get("location_name") or "").lower()
        assert "belagavi" in dist or "belagavi" in loc or "handigund" in loc or "raibag" in loc, (
            f"Listing {item['id']} ({item['location_name']}, {item['district']}) should belong to Belagavi!"
        )
    print("PASS: District filter strictly returns location-relevant listings.")

    # 2. Test Filter: Specific Location filtering
    res = client.get("/api/farmer/marketplace/listings?location=Handigund", headers=headers)
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["listings"]) > 0
    for item in data["listings"]:
        loc = (item.get("location_name") or "").lower()
        assert "handigund" in loc, f"Expected Handigund in {loc}"
    print("PASS: Specific location filter strictly matches selected location.")

    # 3. Test Filter: Maximum Price filter
    res = client.get("/api/farmer/marketplace/listings?max_price=500", headers=headers)
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["listings"]) > 0
    for item in data["listings"]:
        pmin = item.get("price_min")
        if pmin is not None:
            assert float(pmin) <= 500, f"Listing price {pmin} exceeded max_price 500"
    print("PASS: Maximum price filter works correctly.")

    # 4. Test Filter: Provider filter
    all_res = client.get("/api/farmer/marketplace/listings", headers=headers)
    all_data = all_res.get_json()
    assert all_data.get("providers") and len(all_data["providers"]) > 0, "No providers found in marketplace"
    target_provider = all_data["providers"][0]["name"]
    res = client.get(f"/api/farmer/marketplace/listings?provider={target_provider}", headers=headers)
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["listings"]) > 0
    for item in data["listings"]:
        assert target_provider.lower() in (item.get("seller_name") or "").lower()
    print(f"PASS: Provider filter works correctly for '{target_provider}'.")

    # 5. Test Filter: Product Type (Category) filter
    res = client.get("/api/farmer/marketplace/listings?product_type=Seeds", headers=headers)
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["listings"]) > 0
    for item in data["listings"]:
        assert item.get("category") == "Seeds"
    print("PASS: Product Type / Category filter works correctly.")

    # 6. Test Filter: Availability filter
    res = client.get("/api/farmer/marketplace/listings?availability=available", headers=headers)
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["listings"]) > 0
    for item in data["listings"]:
        assert (item.get("availability") or "").lower() in ("available", "in_stock")
    print("PASS: Availability filter works correctly.")

    # 7. Test Officer Add Product with real image upload
    from PIL import Image as PILImage
    img_byte_arr = io.BytesIO()
    test_pil_img = PILImage.new('RGB', (100, 100), color=(34, 139, 34))
    test_pil_img.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    test_img = (img_byte_arr, "test_crop.png")
    form_data = {
        "title": "Certified High-Yield Soyabean Seeds (JS 335)",
        "category": "Seeds",
        "price": "3200",
        "price_unit": "Quintal",
        "quantity": "75",
        "unit": "Bags",
        "availability": "available",
        "state": "Karnataka",
        "district": "Belagavi",
        "location_name": "APMC Yard, Athani",
        "seller_name": "Athani Taluk Raitha Sahakari Sangha",
        "seller_contact": "+91 94812 55443",
        "seller_type": "cooperative_society",
        "price_type": "seller_price",
        "description": "High germination (85%+) certified JS 335 soyabean foundation seeds directly supplied by taluk cooperative society.",
        "image": test_img,
    }

    add_res = client.post(
        "/api/officer/marketplace/listings",
        headers=headers,
        data=form_data,
        content_type="multipart/form-data"
    )
    assert add_res.status_code in (200, 201), f"Add listing failed: {add_res.get_data(as_text=True)}"
    add_json = add_res.get_json()
    assert "id" in add_json, "Response missing id"
    assert add_json.get("image_uploaded") is True, f"Image upload expected to succeed: {add_json}"
    new_id = add_json["id"]
    print(f"PASS: Officer Add Product created listing ID: {new_id} with image successfully uploaded.")

    # 8. Test dynamic display: Verify new listing appears in marketplace listings query
    get_res = client.get(f"/api/farmer/marketplace/listings?q=Soyabean", headers=headers)
    assert get_res.status_code == 200
    get_json = get_res.get_json()
    matched = [it for it in get_json["listings"] if it["id"] == new_id]
    assert len(matched) == 1, "Newly created listing not found in marketplace query"
    created_item = matched[0]
    assert created_item["title"] == "Certified High-Yield Soyabean Seeds (JS 335)"
    assert created_item["seller_name"] == "Athani Taluk Raitha Sahakari Sangha"
    assert created_item["price_type"] == "seller_price"
    assert created_item["image_available"] is True
    print("PASS: Dynamic display of newly added product listing confirmed.")

    # 9. Clean up test listing from DB
    conn = get_conn()
    conn.execute("DELETE FROM marketplace_listings WHERE id=?", (new_id,))
    conn.commit()
    conn.close()
    print("PASS: Test cleanup complete.")
    print("\nALL 9 MARKETPLACE TEST CHECKS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    test_marketplace_suite()
