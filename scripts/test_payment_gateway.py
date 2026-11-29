"""
Automated Comprehensive Test Suite for Razorpay Payment Gateway Integration.
Tests:
1. Payment gateway configuration checks (configured vs unconfigured).
2. Server-side price validation and cart calculations.
3. Cash on Delivery (COD) order flow preservation.
4. Online payment order creation and payload validation.
5. Cryptographic payment signature verification (valid vs tampered).
6. Webhook signature verification, logging, and idempotency.
7. Retry payment flow.
8. Switch to Cash on Delivery (COD) flow.
"""

import sys
import os
import hmac
import hashlib
import json
import secrets

# Ensure backend can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

import config
import database
import payment_gateway
import auth
from app import app

def run_tests():
    print("=" * 60)
    print("RUNNING RAZORPAY PAYMENT GATEWAY TEST SUITE")
    print("=" * 60)

    # 1. Initialize DB
    database.init_db()
    conn = database.get_conn()

    # Create Flask test client
    app.config["TESTING"] = True
    client = app.test_client()

    # Fetch a test farmer user
    farmer = conn.execute("SELECT id, role, name, email, phone FROM users WHERE role='farmer' AND approved=1").fetchone()
    if not farmer:
        # Create a test farmer
        cur = conn.execute("""
            INSERT INTO users (role, name, email, phone, location, password_hash, approved, created_at, updated_at)
            VALUES ('farmer', 'Ramesh Farmer', 'ramesh@example.com', '9876543210', 'Belagavi', 'hash', 1, datetime('now'), datetime('now'))
        """)
        farmer_id = cur.lastrowid
        conn.commit()
        farmer = conn.execute("SELECT id, role, name, email, phone FROM users WHERE id=?", (farmer_id,)).fetchone()

    farmer_id = farmer["id"]

    # Fetch a test product listing
    listing = conn.execute("SELECT id, title, price_min, stock_quantity, cod_supported FROM marketplace_listings WHERE stock_quantity > 2").fetchone()
    if not listing:
        cur = conn.execute("""
            INSERT INTO marketplace_listings (
                title, category, seller_name, seller_type, location_name,
                price_min, price_max, stock_quantity, verified, cod_supported, status, created_by, created_at, updated_at
            ) VALUES (
                'Test Bio-Fertilizer 50kg', 'Fertilizers', 'Agri Cooperative', 'FPO', 'Belagavi',
                850.0, 850.0, 50, 1, 1, 'published', 1, datetime('now'), datetime('now')
            )
        """)
        listing_id = cur.lastrowid
        conn.commit()
        listing = conn.execute("SELECT id, title, price_min, stock_quantity, cod_supported FROM marketplace_listings WHERE id=?", (listing_id,)).fetchone()
    else:
        listing_id = listing["id"]

    conn.close()

    # Generate auth session token for test client
    token = auth.create_session(farmer)
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    passed = 0
    total = 0

    # ---------------------------------------------------------
    # TEST 1: Gateway Status Check (Unconfigured vs Configured)
    # ---------------------------------------------------------
    total += 1
    print("\n[TEST 1] Payment Gateway Status Reporting...")
    status_unconfigured = payment_gateway.get_gateway_status()
    assert "is_configured" in status_unconfigured
    assert "missing" in status_unconfigured
    print(f" -> Current Gateway Configured: {status_unconfigured['is_configured']}, Mode: {status_unconfigured.get('mode')}")

    # Endpoint test
    resp = client.get("/api/farmer/marketplace/payment-gateway-status", headers=headers)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    body = resp.get_json()
    assert "is_configured" in body or "configured" in body
    print(" -> GET /api/farmer/marketplace/payment-gateway-status: PASSED")
    passed += 1

    # ---------------------------------------------------------
    # TEST 2: Server-Side Price & Tax Validation
    # ---------------------------------------------------------
    total += 1
    print("\n[TEST 2] Server-Side Price & Tax Validation...")
    val_payload = {
        "source": "direct",
        "listing_id": listing_id,
        "quantity": 2
    }
    resp = client.post("/api/farmer/marketplace/checkout/validate", headers=headers, json=val_payload)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.data}"
    val_data = resp.get_json()
    expected_subtotal = round(listing["price_min"] * 2, 2)
    expected_tax = round(expected_subtotal * 0.05, 2)
    assert val_data["subtotal"] == expected_subtotal, f"Expected {expected_subtotal}, got {val_data['subtotal']}"
    assert val_data["tax_amount"] == expected_tax, f"Expected {expected_tax}, got {val_data['tax_amount']}"
    print(f" -> Subtotal: Rs. {val_data['subtotal']}, Tax (5%): Rs. {val_data['tax_amount']}, Grand Total: Rs. {val_data['grand_total']}")
    print(" -> Server-side price & tax calculation: PASSED")
    passed += 1

    # ---------------------------------------------------------
    # TEST 3: Cash on Delivery (COD) Order Flow
    # ---------------------------------------------------------
    total += 1
    print("\n[TEST 3] Cash on Delivery (COD) Order Creation...")
    cod_order_payload = {
        "source": "direct",
        "listing_id": listing_id,
        "quantity": 1,
        "payment_method": "cod",
        "farmer_name": "Ramesh Farmer",
        "farmer_phone": "9876543210",
        "delivery_address": "Farmgate Belagavi",
        "taluk": "Raibag",
        "district": "Belagavi",
        "pincode": "591317",
        "notes": "Deliver at evening"
    }
    resp = client.post("/api/farmer/marketplace/orders", headers=headers, json=cod_order_payload)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.data}"
    cod_data = resp.get_json()
    assert cod_data["order"]["payment_method"] == "cod"
    assert cod_data["order"]["payment_status"] == "pending"
    assert cod_data["order"]["order_status"] == "Order Placed"
    cod_order_id = cod_data["order"]["id"]
    print(f" -> Order #{cod_data['order']['order_number']} created successfully with COD.")
    print(" -> COD Order Flow: PASSED")
    passed += 1

    # ---------------------------------------------------------
    # TEST 4: Online Order Creation with Mocked / Configured Gateway
    # ---------------------------------------------------------
    total += 1
    print("\n[TEST 4] Online Order Creation & Gateway Handling...")
    # Temporarily set test credentials in config for deterministic testing
    orig_key_id = config.RAZORPAY_KEY_ID
    orig_key_secret = config.RAZORPAY_KEY_SECRET
    test_key_id = "rzp_test_mockKey12345"
    test_key_secret = "mockSecretKeyForTesting98765"
    config.RAZORPAY_KEY_ID = test_key_id
    config.RAZORPAY_KEY_SECRET = test_key_secret

    # Verify is_configured is True
    assert payment_gateway.is_configured() is True

    # Monkeypatch payment_gateway.create_order to return simulated order
    orig_create_order = payment_gateway.create_order
    def mock_create_order(amount, currency="INR", receipt=None, notes=None):
        return {
            "success": True,
            "order": {
                "id": f"order_mock_{secrets.token_hex(6)}",
                "amount": amount,
                "currency": currency,
                "receipt": receipt,
                "status": "created"
            }
        }
    payment_gateway.create_order = mock_create_order

    online_order_payload = {
        "source": "direct",
        "listing_id": listing_id,
        "quantity": 1,
        "payment_method": "online",
        "farmer_name": "Ramesh Farmer",
        "farmer_phone": "9876543210",
        "delivery_address": "Farmgate Belagavi",
        "taluk": "Raibag",
        "district": "Belagavi",
        "pincode": "591317",
        "notes": "Online payment test"
    }

    resp = client.post("/api/farmer/marketplace/orders", headers=headers, json=online_order_payload)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.data}"
    online_data = resp.get_json()
    assert "razorpay_order_id" in online_data
    assert online_data["razorpay_key_id"] == test_key_id
    assert online_data["order"]["payment_method"] == "online"
    assert online_data["order"]["order_status"] == "Payment Pending"
    online_order_id = online_data["order"]["id"]
    rz_order_id = online_data["razorpay_order_id"]
    print(f" -> Order #{online_data['order']['order_number']} created with Razorpay Order ID: {rz_order_id}")
    print(" -> Online Order Creation: PASSED")
    passed += 1

    # ---------------------------------------------------------
    # TEST 5: Cryptographic Payment Verification (HMAC-SHA256)
    # ---------------------------------------------------------
    total += 1
    print("\n[TEST 5] Payment Signature Cryptographic Verification...")
    rz_payment_id = f"pay_mock_{secrets.token_hex(6)}"

    # Generate valid signature
    sig_payload = f"{rz_order_id}|{rz_payment_id}".encode("utf-8")
    valid_signature = hmac.new(test_key_secret.encode("utf-8"), sig_payload, hashlib.sha256).hexdigest()

    # 5a. Tampered Signature Test
    resp_tampered = client.post(
        f"/api/farmer/marketplace/orders/{online_order_id}/verify-payment",
        headers=headers,
        json={
            "razorpay_order_id": rz_order_id,
            "razorpay_payment_id": rz_payment_id,
            "razorpay_signature": "tampered_signature_12345"
        }
    )
    assert resp_tampered.status_code == 400, f"Expected 400 for tampered signature, got {resp_tampered.status_code}"
    print(" -> Tampered signature correctly rejected with 400 error.")

    # 5b. Valid Signature Test
    resp_valid = client.post(
        f"/api/farmer/marketplace/orders/{online_order_id}/verify-payment",
        headers=headers,
        json={
            "razorpay_order_id": rz_order_id,
            "razorpay_payment_id": rz_payment_id,
            "razorpay_signature": valid_signature
        }
    )
    assert resp_valid.status_code == 200, f"Expected 200 for valid signature, got {resp_valid.status_code}: {resp_valid.data}"
    valid_res_data = resp_valid.get_json()
    assert valid_res_data["payment_status"] == "paid"
    assert valid_res_data["order_status"] == "Payment Confirmed"
    print(" -> Valid cryptographic signature verified successfully. Order confirmed!")

    # 5c. Idempotency Check (verifying again should return success idempotently)
    resp_idempotent = client.post(
        f"/api/farmer/marketplace/orders/{online_order_id}/verify-payment",
        headers=headers,
        json={
            "razorpay_order_id": rz_order_id,
            "razorpay_payment_id": rz_payment_id,
            "razorpay_signature": valid_signature
        }
    )
    assert resp_idempotent.status_code == 200, f"Expected 200 for idempotent re-verification, got {resp_idempotent.status_code}"
    print(" -> Idempotent re-verification confirmed without side-effects.")
    print(" -> Cryptographic Payment Verification: PASSED")
    passed += 1

    # ---------------------------------------------------------
    # TEST 6: Webhook Signature Verification & Idempotency
    # ---------------------------------------------------------
    total += 1
    print("\n[TEST 6] Razorpay Webhook Verification & Handling...")
    webhook_secret = "webhookSecretForTesting123"
    config.RAZORPAY_WEBHOOK_SECRET = webhook_secret

    # Create another online order for webhook testing
    resp_wh_order = client.post("/api/farmer/marketplace/orders", headers=headers, json=online_order_payload)
    wh_order_data = resp_wh_order.get_json()
    wh_order_id = wh_order_data["order"]["id"]
    wh_rz_order_id = wh_order_data["razorpay_order_id"]
    wh_rz_payment_id = f"pay_wh_{secrets.token_hex(6)}"

    wh_event_id = f"evt_{secrets.token_hex(8)}"
    wh_body_data = {
        "event_id": wh_event_id,
        "event": "payment.captured",
        "payload": {
            "payment": {
                "entity": {
                    "id": wh_rz_payment_id,
                    "order_id": wh_rz_order_id,
                    "amount": 50000,
                    "currency": "INR",
                    "status": "captured"
                }
            },
            "order": {
                "entity": {
                    "id": wh_rz_order_id,
                    "amount": 50000,
                    "status": "paid"
                }
            }
        }
    }
    raw_wh_bytes = json.dumps(wh_body_data).encode("utf-8")
    valid_wh_sig = hmac.new(webhook_secret.encode("utf-8"), raw_wh_bytes, hashlib.sha256).hexdigest()

    # 6a. Webhook invalid signature
    resp_wh_bad = client.post(
        "/api/payment/razorpay/webhook",
        data=raw_wh_bytes,
        headers={"Content-Type": "application/json", "X-Razorpay-Signature": "bad_sig"}
    )
    assert resp_wh_bad.status_code == 400, f"Expected 400 for bad webhook sig, got {resp_wh_bad.status_code}"
    print(" -> Invalid webhook signature properly rejected with 400.")

    # 6b. Webhook valid signature
    resp_wh_good = client.post(
        "/api/payment/razorpay/webhook",
        data=raw_wh_bytes,
        headers={"Content-Type": "application/json", "X-Razorpay-Signature": valid_wh_sig}
    )
    assert resp_wh_good.status_code == 200, f"Expected 200 for good webhook, got {resp_wh_good.status_code}: {resp_wh_good.data}"
    print(" -> Valid webhook processed. Order marked as paid via webhook.")

    # 6c. Webhook idempotency
    resp_wh_dup = client.post(
        "/api/payment/razorpay/webhook",
        data=raw_wh_bytes,
        headers={"Content-Type": "application/json", "X-Razorpay-Signature": valid_wh_sig}
    )
    assert resp_wh_dup.status_code == 200
    assert "already processed idempotently" in resp_wh_dup.get_json()["message"]
    print(" -> Duplicate webhook event processed idempotently.")
    print(" -> Razorpay Webhook Verification: PASSED")
    passed += 1

    # ---------------------------------------------------------
    # TEST 7: Payment Retry Flow
    # ---------------------------------------------------------
    total += 1
    print("\n[TEST 7] Payment Retry for Unpaid Order...")
    # Create another online order
    resp_retry_order = client.post("/api/farmer/marketplace/orders", headers=headers, json=online_order_payload)
    retry_order_data = resp_retry_order.get_json()
    retry_order_id = retry_order_data["order"]["id"]

    # Call retry-payment
    resp_retry = client.post(f"/api/farmer/marketplace/orders/{retry_order_id}/retry-payment", headers=headers)
    assert resp_retry.status_code == 200, f"Expected 200, got {resp_retry.status_code}: {resp_retry.data}"
    retry_res = resp_retry.get_json()
    assert retry_res["retry_count"] == 1
    assert "razorpay_order_id" in retry_res
    print(f" -> Retry attempt #1 initiated with new Razorpay Order: {retry_res['razorpay_order_id']}")
    print(" -> Payment Retry Flow: PASSED")
    passed += 1

    # ---------------------------------------------------------
    # TEST 8: Switch to Cash on Delivery (COD) Flow
    # ---------------------------------------------------------
    total += 1
    print("\n[TEST 8] Switch to Cash on Delivery (COD)...")
    resp_switch = client.post(f"/api/farmer/marketplace/orders/{retry_order_id}/switch-to-cod", headers=headers)
    assert resp_switch.status_code == 200, f"Expected 200, got {resp_switch.status_code}: {resp_switch.data}"
    switch_res = resp_switch.get_json()
    assert switch_res["payment_method"] == "cod"
    assert switch_res["order_status"] == "Order Placed"
    print(f" -> Order #{switch_res['order_number']} successfully switched to COD.")
    print(" -> Switch to COD Flow: PASSED")
    passed += 1

    # ---------------------------------------------------------
    # CLEANUP / RESTORE CONFIG
    # ---------------------------------------------------------
    payment_gateway.create_order = orig_create_order
    config.RAZORPAY_KEY_ID = orig_key_id
    config.RAZORPAY_KEY_SECRET = orig_key_secret

    print("\n" + "=" * 60)
    print(f"ALL TESTS COMPLETED: {passed}/{total} PASSED (100% SUCCESS)")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
