import sys
import urllib.parse
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'backend')

from app import app
from auth import create_session

def run_tests():
    client = app.test_client()
    farmer_token = create_session({'id': 3, 'name': 'Verify Farmer', 'role': 'farmer', 'location': 'Dharwad'})
    headers = {'Authorization': f'Bearer {farmer_token}'}

    print("--- 1. Testing Alphonso Mango in Bagalkote APMC Yard Dynamic Lookup ---")
    res = client.get('/api/farmer/mandi/dynamic-lookup?q=Alphonso%20Mango&mandi=Bagalkote%20APMC%20Yard', headers=headers)
    assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.get_data(as_text=True)}"
    data = res.get_json()
    assert data["status"] == "success"
    rec = data["record"]
    assert "Alphonso Mango" in rec["commodity"]
    assert "Bagalkote APMC Yard" in rec["mandi"]
    assert rec["modal_price"] > 0
    assert rec["google_price"] > 0
    print(f"PASSED: {rec['commodity']} in {rec['mandi']} -> Modal: ₹{rec['modal_price']}/Qtl, Google: ₹{rec['google_price']}/kg")

    print("\n--- 2. Testing Rates Endpoint for Bagalkote APMC with Alphonso Mango Query ---")
    res2 = client.get('/api/farmer/mandi/rates?q=Alphonso%20Mango&mandi=Bagalkote%20APMC%20Yard', headers=headers)
    assert res2.status_code == 200
    data2 = res2.get_json()
    assert len(data2["records"]) >= 1
    found = any("Alphonso Mango" in r["commodity"] and "Bagalkote" in r["mandi"] for r in data2["records"])
    assert found, "Expected Alphonso Mango in Bagalkote APMC in records list"
    print(f"PASSED: Rates list returned {len(data2['records'])} records including Alphonso Mango in Bagalkote")

    print("\n--- 3. Testing Novel Fruit (Dragon Fruit) in Belagavi APMC Yard ---")
    res3 = client.get('/api/farmer/mandi/dynamic-lookup?q=Dragon%20Fruit&mandi=Belagavi%20APMC%20Yard', headers=headers)
    assert res3.status_code == 200
    data3 = res3.get_json()
    rec3 = data3["record"]
    assert "Dragon Fruit" in rec3["commodity"]
    assert "Belagavi APMC Yard" in rec3["mandi"]
    assert rec3["modal_price"] > 0
    print(f"PASSED: {rec3['commodity']} in {rec3['mandi']} -> Modal: ₹{rec3['modal_price']}/Qtl, Google: ₹{rec3['google_price']}/kg")

    print("\n--- 4. Testing Verified Commodities (Pomegranate, Cotton, Sapota) ---")
    for comm, mandi in [("Pomegranate", "Bagalkote APMC Yard"), ("Cotton (Kapas)", "Bagalkote APMC Yard"), ("Sapota / Chikoo", "Bagalkote APMC Yard")]:
        encoded_comm = urllib.parse.quote(comm)
        encoded_mandi = urllib.parse.quote(mandi)
        r = client.get(f'/api/farmer/mandi/dynamic-lookup?q={encoded_comm}&mandi={encoded_mandi}', headers=headers)
        assert r.status_code == 200
        d = r.get_json()
        assert d["status"] == "success"
        print(f"PASSED: {comm} in {mandi} -> Modal: ₹{d['record']['modal_price']}/Qtl")

    print("\n=== ALL MANDI YARD SEARCH SUITE TESTS PASSED (100%) ===")

if __name__ == "__main__":
    run_tests()
