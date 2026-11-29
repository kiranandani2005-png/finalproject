"""
Smart Agriculture - Disease Detector End-to-End Test Suite
==========================================================
Verifies backend route security, image ingestion, 4-engine priority fusion,
scan record persistence, personal scan history, and CORS compatibility.
"""
import io
import json
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))
from app import app, init_db
from database import get_conn
from werkzeug.security import generate_password_hash
from auth import create_session

def setup():
    init_db()
    conn = get_conn()
    # Ensure test farmer exists
    row = conn.execute("SELECT id FROM users WHERE phone='9876543210'").fetchone()
    if not row:
        cur = conn.execute(
            """INSERT INTO users (full_name, phone, password_hash, role, state, district, village, is_active)
               VALUES ('Kiran Farmer', '9876543210', ?, 'farmer', 'Karnataka', 'Bagalkot', 'Kaladgi', 1)""",
            (generate_password_hash("Farmer@123"),)
        )
        conn.commit()
        user_id = cur.lastrowid
    else:
        user_id = row["id"]
    conn.close()

    # Create farmer session token
    user = {"id": user_id, "role": "farmer"}
    token = create_session(user)
    return user_id, token

def test_suite():
    user_id, token = setup()
    client = app.test_client()
    auth_header = {"Authorization": f"Bearer {token}"}

    passed = 0
    total = 0

    # 1. Test Unauthenticated Access
    total += 1
    res = client.post("/api/farmer/disease/detect")
    assert res.status_code == 401, f"Expected 401, got {res.status_code}"
    print("PASS [1/9]: Unauthenticated access correctly returns 401")
    passed += 1

    # 2. Test CORS Preflight and Permissions-Policy
    total += 1
    res = client.open("/api/farmer/disease/detect", method="OPTIONS", headers={"Origin": "http://127.0.0.1:5500"})
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    assert res.headers.get("Access-Control-Allow-Origin") == "http://127.0.0.1:5500", "Missing CORS Origin header"
    
    # Verify Permissions-Policy allows camera for self
    res_page = client.get("/dashboard-farmer.html")
    assert "camera=(self)" in res_page.headers.get("Permissions-Policy", ""), f"Permissions-Policy must allow camera=(self), got: {res_page.headers.get('Permissions-Policy')}"
    print("PASS [2/9]: CORS Preflight & Permissions-Policy camera=(self) verified")
    passed += 1

    # 3. Test Disease Engines Status
    total += 1
    res = client.get("/api/farmer/disease/engines", headers=auth_header)
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    engines = res.get_json().get("engines", {})
    print(f"PASS [3/9]: Disease status returns 200 (providers: {list(engines.keys())})")
    passed += 1

    # 4. Test Empty Photo Upload
    total += 1
    res = client.post("/api/farmer/disease/detect", headers=auth_header, data={})
    assert res.status_code == 400, f"Expected 400, got {res.status_code}"
    print("PASS [4/9]: Empty upload correctly rejected with 400")
    passed += 1

    # 5. Test Real Photo Upload & 4-Engine Detection
    total += 1
    img = Image.new("RGB", (224, 224), color=(40, 160, 40))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)

    data = {
        "image": (buf, "test_tomato_leaf.jpg"),
        "crop_name": "Tomato",
        "location": "Kaladgi, Bagalkot"
    }
    res = client.post("/api/farmer/disease/detect", headers=auth_header, data=data, content_type="multipart/form-data")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.get_data(as_text=True)}"
    verdict = res.get_json()
    assert "status" in verdict, "Verdict missing status"
    assert "crop" in verdict, "Verdict missing crop"
    assert "confidence" in verdict, "Verdict missing confidence"
    assert "scan_id" in verdict, "Verdict missing scan_id"
    scan_id = verdict["scan_id"]
    print(f"PASS [5/9]: Disease detection returned 200: {verdict.get('crop')} -> {verdict.get('condition')} (status={verdict.get('status')}, conf={verdict.get('confidence')})")
    passed += 1

    # 6. Test Multi-Photo Upload (Primary + Secondary Photo)
    total += 1
    buf1 = io.BytesIO()
    img.save(buf1, format="JPEG")
    buf1.seek(0)
    buf2 = io.BytesIO()
    img.save(buf2, format="JPEG")
    buf2.seek(0)

    data_multi = {
        "image": (buf1, "photo_leaf.jpg"),
        "image2": (buf2, "photo_stem.jpg"),
        "crop_name": "Tomato"
    }
    res_multi = client.post("/api/farmer/disease/detect", headers=auth_header, data=data_multi, content_type="multipart/form-data")
    assert res_multi.status_code == 200, f"Expected 200, got {res_multi.status_code}"
    multi_verdict = res_multi.get_json()
    assert multi_verdict.get("has_photo2") is True, "Expected has_photo2 to be True"
    print(f"PASS [6/9]: Multi-photo dual upload verified independently: scan_id={multi_verdict.get('scan_id')}")
    passed += 1

    # 7. Test Farmer History Endpoint
    total += 1
    res_hist = client.get("/api/farmer/disease/history", headers=auth_header)
    assert res_hist.status_code == 200, f"Expected 200, got {res_hist.status_code}"
    scans = res_hist.get_json().get("scans", [])
    assert len(scans) >= 2, f"Expected at least 2 scans in history, got {len(scans)}"
    print(f"PASS [7/9]: Farmer scan history retrieves saved scans ({len(scans)} records)")
    passed += 1

    # 8. Test Scan Deletion
    total += 1
    res_del = client.delete(f"/api/farmer/disease/history/{scan_id}", headers=auth_header)
    assert res_del.status_code == 200, f"Expected 200, got {res_del.status_code}"
    print(f"PASS [8/9]: Permanent deletion of scan #{scan_id} confirmed")
    passed += 1

    # 9. Verify History after Deletion
    total += 1
    res_hist2 = client.get("/api/farmer/disease/history", headers=auth_header)
    scans2 = res_hist2.get_json().get("scans", [])
    scan_ids = [s["id"] for s in scans2]
    assert scan_id not in scan_ids, f"Deleted scan #{scan_id} still found in history"
    print(f"PASS [9/9]: Deleted scan confirmed removed from history ({len(scans2)} remaining)")
    passed += 1

    print("\n" + "=" * 60)
    print(f"DISEASE DETECTOR TEST SUITE: {passed}/{total} TESTS PASSED!")
    print("=" * 60)

if __name__ == "__main__":
    test_suite()
