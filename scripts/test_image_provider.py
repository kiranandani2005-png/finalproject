import sys
import os

# Add backend to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from image_provider import resolve_product_image, match_curated_agri_photo

def run_tests():
    print("=== TESTING AGRICULTURAL PRODUCT IMAGE PROVIDER ===")
    
    test_cases = [
        # 1. Potassium Fertilizer
        ({"title": "Potassium Fertilizer (MOP 0:0:60) 50kg", "category": "Fertilizers", "brand": "IPL"}, "potash.jpg"),
        ({"title": "Muriate of Potash (MOP)", "category": "Fertilizers", "brand": "KRIBHCO"}, "potash.jpg"),
        ({"title": "SOP Sulfate of Potash", "category": "Fertilizers", "brand": "Mahadhan"}, "potash.jpg"),

        # 2. Sulfur Fertilizer
        ({"title": "Elemental Sulfur Fertilizer 90% WDG", "category": "Fertilizers", "brand": "Bensulf"}, "sulfur_fertilizer.jpg"),
        ({"title": "Agricultural Sulphur Granules", "category": "Fertilizers", "brand": "Coromandel"}, "sulfur_fertilizer.jpg"),
        ({"title": "Single Super Phosphate (SSP 16% Granular)", "category": "Fertilizers", "brand": "Coromandel Gromor"}, "ssp.jpg"),

        # 3. Neem-Based Products
        ({"title": "Pure Cold-Pressed Neem Cake 50 kg Bag", "category": "Organic Fertilizers", "brand": "NeemGold"}, "neem_cake.jpg"),
        ({"title": "Neem-based Organic Fertilizer", "category": "Organic Fertilizers", "brand": "BioAgri"}, "neem_cake.jpg"),
        ({"title": "Neem Oil 10000 PPM Bio-Pesticide", "category": "Bio-pesticides", "brand": "AgroNeem"}, "neem_oil.jpg"),
        ({"title": "Neem Coated Urea (45 kg Bag)", "category": "Fertilizers", "brand": "IFFCO"}, "urea.jpg"),

        # 4. Sprayers
        ({"title": "16L 12V Battery-Operated Knapsack Sprayer", "category": "Farm Tools", "brand": "KisanKraft"}, "knapsack_sprayer.jpg"),
        ({"title": "Agricultural Pressure Sprayer 16L", "category": "Farm Tools", "brand": "AgriTech"}, "knapsack_sprayer.jpg"),

        # 5. Tractors & Agricultural Machinery
        ({"title": "45 HP 4WD Agricultural Tractor", "category": "Machinery", "brand": "Mahindra"}, "tractor.jpg"),
        ({"title": "Compact Utility Farm Tractor", "category": "Machinery", "brand": "Swaraj"}, "tractor.jpg"),
        ({"title": "7 HP Petrol Power Tiller / Cultivator", "category": "Machinery", "brand": "VST Shakti"}, "power_tiller.jpg"),
        ({"title": "Heavy Duty Rotary Cono Weeder for Paddy", "category": "Farm Tools", "brand": "AgriTech"}, "cono_weeder.jpg"),

        # 6. Negative / Unrelated (Must return None gracefully without false match)
        ({"title": "Random Office Chair", "category": "Furniture", "brand": "Generic"}, None),
        ({"title": "Smartphone Case", "category": "Electronics", "brand": "ABC"}, None),
    ]

    passed = 0
    failed = 0

    for item, expected_needle in test_cases:
        res = resolve_product_image(item, persist=False)
        if expected_needle is None:
            if res is None:
                print(f" [PASS] '{item['title']}' -> Graceful None (Clean Placeholder)")
                passed += 1
            else:
                print(f" [FAIL] '{item['title']}' expected None but got '{res}'")
                failed += 1
        else:
            if res and expected_needle in res:
                print(f" [PASS] '{item['title']}' -> {res}")
                passed += 1
            else:
                print(f" [FAIL] '{item['title']}' expected '{expected_needle}' but got '{res}'")
                failed += 1

    print(f"\nRESULTS: {passed} PASSED, {failed} FAILED")
    assert failed == 0, f"{failed} test cases failed"

if __name__ == "__main__":
    run_tests()
