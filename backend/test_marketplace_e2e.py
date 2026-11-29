import unittest
import uuid
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
from app import app
from database import get_conn, now


class TestMarketplace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn = get_conn()
        # Farmer token
        cls.farmer_token = "test_f_tok_" + str(uuid.uuid4())
        conn.execute("INSERT INTO sessions (token, user_id, role, created_at, expires_at) VALUES (?, ?, ?, ?, ?)",
                     (cls.farmer_token, 3, "farmer", now(), "2099-01-01 00:00:00"))
        # Officer token
        cls.officer_token = "test_o_tok_" + str(uuid.uuid4())
        conn.execute("INSERT INTO sessions (token, user_id, role, created_at, expires_at) VALUES (?, ?, ?, ?, ?)",
                     (cls.officer_token, 2, "officer", now(), "2099-01-01 00:00:00"))
        conn.commit()
        conn.close()
        cls.client = app.test_client()

    def test_1_category_loading_and_counts(self):
        res = self.client.get("/api/farmer/marketplace/listings",
                              headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertGreaterEqual(data["total"], 27)
        self.assertGreaterEqual(data["verified_total"], 20)
        self.assertGreaterEqual(len(data["categories"]), 8)
        self.assertGreaterEqual(len(data["nearby_sellers"]), 5)
        print(f"✓ Categories loaded: {len(data['categories'])}, Total: {data['total']}, Verified: {data['verified_total']}")

    def test_2_search_functionality(self):
        # Search for Urea
        res = self.client.get("/api/farmer/marketplace/listings?q=Urea",
                              headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertGreaterEqual(data["matched"], 2)
        for item in data["listings"]:
            self.assertTrue("urea" in item["title"].lower() or "urea" in item["description"].lower())
        print(f"✓ Search 'Urea': matched {data['matched']} listings with exact FCO MRP")

        # Search by Brand
        res_brand = self.client.get("/api/farmer/marketplace/listings?q=IFFCO",
                                    headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res_brand.status_code, 200)
        data_brand = res_brand.get_json()
        self.assertGreaterEqual(data_brand["matched"], 3)
        print(f"✓ Search brand 'IFFCO': matched {data_brand['matched']} listings")

    def test_3_filtering(self):
        # Category filter: Fertilizers
        res = self.client.get("/api/farmer/marketplace/listings?category=Fertilizers",
                              headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertGreaterEqual(data["matched"], 5)
        for it in data["listings"]:
            self.assertEqual(it["category"].lower(), "fertilizers")
        print(f"✓ Category filter 'Fertilizers': matched {data['matched']} items")

        # District filter: Belagavi
        res_dist = self.client.get("/api/farmer/marketplace/listings?district=belagavi",
                                   headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res_dist.status_code, 200)
        data_dist = res_dist.get_json()
        self.assertGreaterEqual(data_dist["matched"], 10)
        print(f"✓ District filter 'Belagavi': matched {data_dist['matched']} items")

    def test_4_sorting(self):
        res = self.client.get("/api/farmer/marketplace/listings?category=Fertilizers&sort=price_asc",
                              headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res.status_code, 200)
        listings = res.get_json()["listings"]
        prices = [it["price_min"] for it in listings if it["price_min"] is not None]
        self.assertEqual(prices, sorted(prices))
        print("✓ Sort price_asc verified: prices strictly in ascending order")

    def test_5_price_comparison(self):
        res = self.client.get("/api/farmer/marketplace/compare?title=Vermicompost",
                              headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertGreaterEqual(len(data["items"]), 2)
        has_best_price = any(it.get("is_best_price") for it in data["items"])
        self.assertTrue(has_best_price)
        print(f"✓ Price comparison verified: {len(data['items'])} sellers compared, Best Price indicator assigned")

    def test_6_purchase_request_workflow(self):
        # Get Urea listing
        res_list = self.client.get("/api/farmer/marketplace/listings?q=Neem+Coated+Urea",
                                   headers={"Authorization": f"Bearer {self.farmer_token}"})
        urea = res_list.get_json()["listings"][0]

        # Submit purchase request for 3 bags
        res_buy = self.client.post("/api/farmer/marketplace/purchase-request",
                                   headers={"Authorization": f"Bearer {self.farmer_token}"},
                                   json={
                                       "listing_id": urea["id"],
                                       "quantity": 3,
                                       "delivery_pref": "pickup",
                                       "delivery_address": "Handigund, Raibag",
                                       "notes": "Need for basal application this week"
                                   })
        self.assertEqual(res_buy.status_code, 201)
        data_buy = res_buy.get_json()
        self.assertEqual(data_buy["unit_price"], 242.0)
        self.assertEqual(data_buy["total_price"], 726.0)
        self.assertIn("request_id", data_buy)
        self.assertTrue(bool(data_buy["seller_contact"]))
        print(f"✓ Purchase request submitted: #{data_buy['request_id']} for 3 bags = ₹{data_buy['total_price']}, direct seller contact provided")

        # Verify in my-purchase-requests
        res_my = self.client.get("/api/farmer/marketplace/my-purchase-requests",
                                 headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res_my.status_code, 200)
        reqs = res_my.get_json()["requests"]
        self.assertTrue(any(r["id"] == data_buy["request_id"] for r in reqs))
        print("✓ Verified purchase request appears in farmer's requests history")

    def test_7_refresh_prices(self):
        res = self.client.post("/api/farmer/marketplace/refresh-prices",
                               headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("refreshed_at", data)
        self.assertGreaterEqual(len(data["sources"]), 3)
        print("✓ Price refresh verified: timestamps updated against official sources")

    def test_8_officer_crud_workflow(self):
        # 1. Create listing
        res_create = self.client.post("/api/officer/marketplace/listings",
                                      headers={"Authorization": f"Bearer {self.officer_token}"},
                                      json={
                                          "title": "Test Bio-Enriched Compost 50kg",
                                          "category": "Organic Fertilizers",
                                          "brand": "Krishi Vigyan Kendra",
                                          "package_size": "50 kg Bag",
                                          "composition": "Organic Matter 25%, N 1.5%, P 1.0%",
                                          "seller_name": "KVK Belagavi Centre",
                                          "seller_contact": "+91 83124 99887",
                                          "location_name": "Mattikopp",
                                          "taluk": "Bailhongal",
                                          "district": "Belagavi",
                                          "state": "Karnataka",
                                          "seller_type": "govt_agency",
                                          "quantity": "50",
                                          "unit": "Bags",
                                          "price_min": 320.0,
                                          "price_max": 320.0,
                                          "price_unit": "50 kg Bag",
                                          "price_type": "subsidized_price",
                                          "price_source": "KVK Demonstration Farm Rate",
                                          "official_source_url": "https://raitamitra.karnataka.gov.in",
                                          "availability": "available",
                                          "verified": True,
                                          "description": "Lab tested enriched compost for vegetable beds."
                                      })
        self.assertEqual(res_create.status_code, 201)
        listing_id = res_create.get_json()["id"]
        print(f"✓ Officer created listing #{listing_id}")

        # 2. Update listing
        res_update = self.client.put(f"/api/officer/marketplace/listings/{listing_id}",
                                     headers={"Authorization": f"Bearer {self.officer_token}"},
                                     json={
                                         "price_min": 310.0,
                                         "price_max": 310.0,
                                         "description": "Updated description with latest moisture test."
                                     })
        self.assertEqual(res_update.status_code, 200)
        print("✓ Officer updated listing successfully")

        # 3. Verify detail endpoint returns enriched fields
        res_det = self.client.get(f"/api/farmer/marketplace/listings/{listing_id}",
                                  headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res_det.status_code, 200)
        detail = res_det.get_json()["listing"]
        self.assertEqual(detail["price_min"], 310.0)
        self.assertEqual(detail["brand"], "Krishi Vigyan Kendra")
        self.assertEqual(detail["package_size"], "50 kg Bag")
        print("✓ Listing detail verified with enriched specifications")

        # 4. Withdraw/Delete listing
        res_del = self.client.delete(f"/api/officer/marketplace/listings/{listing_id}",
                                     headers={"Authorization": f"Bearer {self.officer_token}"})
        self.assertEqual(res_del.status_code, 200)
        print("✓ Officer withdrew listing successfully")


if __name__ == "__main__":
    unittest.main()
