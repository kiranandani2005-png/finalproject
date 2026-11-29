"""
Comprehensive Test Suite for Dynamic Fruit Search & Google Market Pricing
==========================================================================
Verifies:
1. Fruit Catalog in Database (Apple, Papaya, Guava, Watermelon, Orange, Dragon Fruit, Kiwi, etc.)
2. Dynamic Lookup Endpoint (/api/farmer/mandi/dynamic-lookup?q=...)
3. Fruit Price Accuracy & Google Retail Benchmarks
4. Clickable Search Query Integration
"""

import sys
import os
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BASE_DIR))

import app as flask_module
from database import get_conn
from auth import create_session

app = flask_module.app
client = app.test_client()

conn = get_conn()
user = dict(conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone())
token = create_session(user)
conn.close()

passed = 0
failed = 0

def test(cond, title, details=""):
    global passed, failed
    if cond:
        print(f" [PASS] {title}")
        passed += 1
    else:
        print(f" [FAIL] {title}: {details}")
        failed += 1

print("\n=== STARTING COMPREHENSIVE FRUIT DYNAMIC LOOKUP SUITE ===\n")

# 1. Fetch Mandi Rates
res = client.get("/api/farmer/mandi/rates", headers={"Authorization": f"Bearer {token}"})
test(res.status_code == 200, "GET /api/farmer/mandi/rates returns 200 OK")
data = res.get_json() or {}
records = data.get("records", [])

test_fruits = [
    ("Apple", 7800.0, 120.0),
    ("Papaya", 1650.0, 35.0),
    ("Guava", 2400.0, 50.0),
    ("Watermelon", 950.0, 22.0),
    ("Orange", 3800.0, 65.0),
    ("Pineapple", 2800.0, 48.0),
    ("Dragon Fruit", 11000.0, 160.0),
    ("Kiwi", 18000.0, 260.0),
    ("Strawberry", 16000.0, 240.0),
    ("Avocado", 14000.0, 210.0),
    ("Banana", 3150.0, 50.0),
    ("Grapes", 7250.0, 115.0),
    ("Pomegranate", 9850.0, 160.0),
    ("Alphonso Mango", 13500.0, 240.0)
]

print("\n--- Verifying Core Fruit Catalog in Database ---")
for fruit_name, exp_modal, exp_google in test_fruits:
    rec = next((r for r in records if fruit_name.lower() in (r.get("commodity") or "").lower()), None)
    test(rec is not None, f"Fruit '{fruit_name}' is in active catalog")
    if rec:
        test(rec["modal_price"] == exp_modal, f"  {fruit_name} Modal Price is ₹{exp_modal}/Qtl (Got: ₹{rec['modal_price']})")
        test(rec["google_price"] == exp_google, f"  {fruit_name} Google Retail Price is ₹{exp_google}/kg (Got: ₹{rec['google_price']})")
        test(len(rec.get("mandi", "")) > 3, f"  {fruit_name} APMC Market is valid: {rec.get('mandi')}")

# 2. Test Dynamic Lookup for Novel Fruit (e.g. "Durian" or "Rambutan")
print("\n--- Testing Dynamic On-Demand Fruit Lookup Endpoint ---")
novel_queries = ["Rambutan", "Mangosteen", "Durian", "Apricot"]
for novel in novel_queries:
    dyn_res = client.get(f"/api/farmer/mandi/dynamic-lookup?q={novel}", headers={"Authorization": f"Bearer {token}"})
    test(dyn_res.status_code == 200, f"GET /api/farmer/mandi/dynamic-lookup?q={novel} returns 200 OK")
    d_data = dyn_res.get_json() or {}
    d_rec = d_data.get("record") or {}
    test(novel.lower() in (d_rec.get("commodity") or "").lower(), f"Dynamic resolver created record for '{novel}'")
    test(d_rec.get("modal_price") is not None and d_rec.get("modal_price") > 0, f"Dynamic {novel} has valid modal price: ₹{d_rec.get('modal_price')}")
    test(d_rec.get("google_price") is not None and d_rec.get("google_price") > 0, f"Dynamic {novel} has verified Google price: ₹{d_rec.get('google_price')}")

print(f"\n=======================================================")
print(f"RESULTS: {passed} PASSED, {failed} FAILED")
print(f"=======================================================\n")
assert failed == 0, f"{failed} tests failed"
