import os
import sys
import json
import sqlite3

# Ensure backend can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))
from app import app
from database import get_conn, init_db
from auth import create_session

init_db()

client = app.test_client()

print("=" * 60)
print("RUNNING COMPREHENSIVE COMPLIANCE & PRIVACY AUDIT TEST SUITE")
print("=" * 60)

# 1. Test Static Legal Routes
legal_routes = [
    "/privacy-policy",
    "/terms-conditions",
    "/cookie-policy",
    "/refund-policy",
    "/contact-legal"
]

for route in legal_routes:
    res = client.get(route)
    assert res.status_code == 200, f"Route {route} failed with {res.status_code}"
    html = res.data.decode("utf-8")
    assert "Smart Agriculture" in html, f"Route {route} missing branding"
    print(f"[PASS] Static route {route} loaded successfully (200 OK)")

# 2. Test Asset Serving
assets = [
    "/css/legal.css",
    "/css/cookie-consent.css",
    "/js/cookie-consent.js"
]
for asset in assets:
    res = client.get(asset)
    assert res.status_code == 200, f"Asset {asset} failed with {res.status_code}"
    print(f"[PASS] Compliance asset {asset} loaded successfully (200 OK)")

# 3. Test Portal Routes
portals = [
    ("/farmer-login", "Farmer Login"),
    ("/officer-login", "Officer Login"),
    ("/admin-login", "Admin Login")
]
for route, title in portals:
    res = client.get(route)
    assert res.status_code == 200, f"Portal {route} failed with {res.status_code}"
    assert title in res.data.decode("utf-8"), f"Portal {route} missing title {title}"
    print(f"[PASS] Dedicated portal {route} ({title}) verified (200 OK)")

# Root redirect
root_res = client.get("/")
assert root_res.status_code in (301, 302, 308) and "farmer-login" in root_res.headers.get("Location", ""), "Root redirect failed"
print("[PASS] Root URL '/' properly redirects to '/farmer-login'")

# 4. Test Cookie Consent Logging API
consent_payload = {
    "consent_type": "cookie_policy",
    "consent_version": "2.0-dpdp",
    "action": "opt_in_categories",
    "categories": ["essential", "functional"]
}
res = client.post("/api/privacy/consent-log", json=consent_payload)
assert res.status_code in (200, 201), f"Consent log failed: {res.status_code}"
c_data = res.get_json()
assert c_data.get("logged") is True
print(f"[PASS] Cookie consent audit logging endpoint /api/privacy/consent-log verified")

# 5. Test Registration DPDP Affirmative Consent Check
reg_no_terms = {
    "role": "farmer",
    "name": "Audit Test Farmer",
    "email": "audit_noterms@example.com",
    "phone": "9998887771",
    "password": "Password123!",
    "location": "Sasalatti, Jamkhandi"
}
res = client.post("/api/register", json=reg_no_terms)
assert res.status_code == 400, f"Registration without terms should fail 400, got {res.status_code}"
print("[PASS] Registration without affirmative terms consent correctly rejected (400 Bad Request)")

reg_with_terms = {
    "role": "farmer",
    "name": "Audit Test Farmer",
    "email": "audit_terms_ok@example.com",
    "phone": "9998887772",
    "password": "Password123!",
    "location": "Sasalatti, Jamkhandi",
    "terms": True
}
res = client.post("/api/register", json=reg_with_terms)
# Could be 201 or 409 if exists
assert res.status_code in (201, 409), f"Registration with terms returned {res.status_code}"
print("[PASS] Registration with affirmative terms accepted and logged into consent audit register")

# 6. Test Data Principal Rights (Export & Request)
# Setup or retrieve a test user
conn = get_conn()
test_user = conn.execute("SELECT * FROM users WHERE email='audit_terms_ok@example.com'").fetchone()
if not test_user:
    test_user = conn.execute("SELECT * FROM users LIMIT 1").fetchone()
conn.close()

if test_user:
    token = create_session(test_user)
    headers = {"Authorization": f"Bearer {token}"}

    # Test Data Portability Export (DPDP Sec 11)
    res = client.get("/api/user/privacy/export", headers=headers)
    assert res.status_code == 200, f"Export failed: {res.status_code}"
    export_json = res.get_json()
    assert "export_metadata" in export_json, "Export missing metadata"
    assert "account_profile" in export_json, "Export missing profile"
    assert export_json["account_profile"]["email"] == test_user["email"]
    print(f"[PASS] DPDP Act Sec 11 Personal Data Export / Portability verified for user {test_user['email']}")

    # Test DPDP Request (Sec 12)
    dpdp_payload = {
        "request_type": "data_correction",
        "details": "Audit test correction: update land record reference"
    }
    res = client.post("/api/user/privacy/request", json=dpdp_payload, headers=headers)
    assert res.status_code == 201, f"DPDP request failed: {res.status_code}"
    dpdp_res = res.get_json()
    ticket_num = dpdp_res["ticket_number"]
    assert ticket_num.startswith("DPDP-"), f"Unexpected ticket prefix: {ticket_num}"
    print(f"[PASS] DPDP Act Sec 12 Request logged with reference: {ticket_num}")

    # Track DPDP ticket
    res = client.get(f"/api/grievance/track/{ticket_num}")
    assert res.status_code == 200, f"Ticket tracking failed: {res.status_code}"
    track_data = res.get_json()
    assert track_data["ticket"]["ticket_number"] == ticket_num
    print(f"[PASS] Public DPDP ticket lookup verified for {ticket_num}")

# 7. Test Grievance Redressal Submission & Tracking (IT Rules 2021 & Consumer Protection)
grv_payload = {
    "name": "Shri Basavaraj Patil",
    "email": "basavaraj@patil-agri.in",
    "phone": "9845012345",
    "category": "Consumer & Refund Issue",
    "subject": "Delay in delivery of bio-fertilizer consignment",
    "details": "Consignment #ORD-2026-TEST was scheduled for delivery on Monday, need expedited tracking."
}
res = client.post("/api/grievance/submit", json=grv_payload)
assert res.status_code in (200, 201), f"Grievance submit failed: {res.status_code}"
grv_res = res.get_json()
grv_ticket = grv_res["ticket_number"]
assert grv_ticket.startswith("GRV-"), f"Unexpected grievance ticket prefix: {grv_ticket}"
print(f"[PASS] Formal Grievance logged with reference: {grv_ticket}")

res = client.get(f"/api/grievance/track/{grv_ticket}")
assert res.status_code == 200, f"Grievance tracking failed: {res.status_code}"
track_grv = res.get_json()
assert track_grv["ticket"]["ticket_number"] == grv_ticket
assert track_grv["ticket"]["status"] == "acknowledged"
print(f"[PASS] Grievance tracking lookup verified for {grv_ticket}")

# 8. Test Marketplace Pre-Dispatch Order Cancellation API
if test_user:
    # Create a dummy test order if none exists
    conn = get_conn()
    conn.execute("""
        INSERT OR REPLACE INTO marketplace_orders
        (farmer_id, order_number, farmer_name, farmer_phone, delivery_address, pincode, subtotal, total_amount, payment_method, payment_status, order_status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
    """, (test_user["id"], "ORD-AUDIT-TEST-001", test_user["name"], test_user["phone"] or "9998887772", "Bagalkot Road, Karnataka", "587311", 1250.0, 1250.0, "cod", "pending", "Order Placed"))
    conn.commit()
    order_id = conn.execute("SELECT id FROM marketplace_orders WHERE order_number='ORD-AUDIT-TEST-001'").fetchone()[0]
    conn.close()

    cancel_res = client.post(f"/api/farmer/marketplace/orders/{order_id}/cancel",
                             json={"reason": "Audit verification of pre-dispatch cancellation right"},
                             headers=headers)
    assert cancel_res.status_code == 200, f"Order cancel failed: {cancel_res.status_code}: {cancel_res.data.decode()}"
    c_out = cancel_res.get_json()
    assert "successfully" in c_out.get("message", "").lower()
    print(f"[PASS] Marketplace pre-dispatch order cancellation verified for order #{order_id}")

print("=" * 60)
print("ALL AUDIT AND COMPLIANCE TESTS PASSED SUCCESSFULLY!")
print("=" * 60)
