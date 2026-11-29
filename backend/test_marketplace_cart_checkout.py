import unittest
import uuid
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
from app import app
from database import get_conn, now


class TestMarketplaceCartCheckout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn = get_conn()
        cls.farmer_token = "test_f_cart_" + str(uuid.uuid4())
        conn.execute("INSERT INTO sessions (token, user_id, role, created_at, expires_at) VALUES (?, ?, ?, ?, ?)",
                     (cls.farmer_token, 3, "farmer", now(), "2099-01-01 00:00:00"))

        cls.officer_token = "test_o_cart_" + str(uuid.uuid4())
        conn.execute("INSERT INTO sessions (token, user_id, role, created_at, expires_at) VALUES (?, ?, ?, ?, ?)",
                     (cls.officer_token, 2, "officer", now(), "2099-01-01 00:00:00"))

        # Clear any old cart items for test farmer 3
        conn.execute("DELETE FROM marketplace_cart_items WHERE farmer_id=3")
        conn.commit()

        # Find valid listing ID for testing
        row = conn.execute("SELECT id, title, price_min, price_max FROM marketplace_listings WHERE status='published' LIMIT 1").fetchone()
        cls.test_listing_id = row["id"]
        cls.test_listing_title = row["title"]
        conn.close()

        cls.client = app.test_client()

    def test_1_cart_lifecycle(self):
        # 1. Cart initially empty
        res = self.client.get("/api/farmer/marketplace/cart",
                              headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["count"], 0)
        self.assertEqual(len(data["items"]), 0)
        print("✓ Empty cart verified")

        # 2. Add item to cart
        res = self.client.post("/api/farmer/marketplace/cart",
                               headers={"Authorization": f"Bearer {self.farmer_token}"},
                               json={"listing_id": self.test_listing_id, "quantity": 2, "mode": "add"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["cart_count"], 2)
        print(f"✓ Added item to cart: count = {data['cart_count']}")

        # 3. Add more of the same item
        res = self.client.post("/api/farmer/marketplace/cart",
                               headers={"Authorization": f"Bearer {self.farmer_token}"},
                               json={"listing_id": self.test_listing_id, "quantity": 3, "mode": "add"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["cart_count"], 5)
        print(f"✓ Increased quantity in cart: count = {data['cart_count']}")

        # 4. Fetch cart and verify calculations
        res = self.client.get("/api/farmer/marketplace/cart",
                              headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["count"], 5)
        self.assertGreater(data["subtotal"], 0)
        self.assertGreater(data["grand_total"], 0)
        self.assertTrue(data["all_in_stock"])
        print(f"✓ Cart calculation verified: Subtotal=₹{data['subtotal']}, Total=₹{data['grand_total']}")

        # 5. Set quantity
        res = self.client.post("/api/farmer/marketplace/cart",
                               headers={"Authorization": f"Bearer {self.farmer_token}"},
                               json={"listing_id": self.test_listing_id, "quantity": 3, "mode": "set"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["cart_count"], 3)
        print("✓ Cart quantity updated via set mode")

    def test_2_checkout_validation(self):
        # Validate checkout from cart
        res = self.client.post("/api/farmer/marketplace/checkout/validate",
                               headers={"Authorization": f"Bearer {self.farmer_token}"},
                               json={"source": "cart"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["validated"])
        self.assertEqual(data["item_count"], 3)
        self.assertTrue(data["cod_supported"])
        self.assertIn("farmer_profile", data)
        print(f"✓ Checkout validation passed: {data['item_count']} items, Total=₹{data['grand_total']}")

        # Validate direct item checkout (e.g., clicking 'Buy Fertilizer')
        res_direct = self.client.post("/api/farmer/marketplace/checkout/validate",
                                      headers={"Authorization": f"Bearer {self.farmer_token}"},
                                      json={"source": "direct", "direct_item": {"listing_id": self.test_listing_id, "quantity": 1}})
        self.assertEqual(res_direct.status_code, 200)
        data_d = res_direct.get_json()
        self.assertEqual(data_d["item_count"], 1)
        self.assertEqual(data_d["source"], "direct")
        print(f"✓ Direct item checkout validation passed: Total=₹{data_d['grand_total']}")

        # Validate direct item checkout with root listing_id
        res_direct_root = self.client.post("/api/farmer/marketplace/checkout/validate",
                                           headers={"Authorization": f"Bearer {self.farmer_token}"},
                                           json={"listing_id": self.test_listing_id, "quantity": 2})
        self.assertEqual(res_direct_root.status_code, 200)
        self.assertEqual(res_direct_root.get_json()["item_count"], 2)
        print("✓ Root listing_id checkout validation passed")

        # Validate direct item checkout with root product_id
        res_direct_prod = self.client.post("/api/farmer/marketplace/checkout/validate",
                                           headers={"Authorization": f"Bearer {self.farmer_token}"},
                                           json={"product_id": self.test_listing_id, "quantity": 1})
        self.assertEqual(res_direct_prod.status_code, 200)
        print("✓ Root product_id checkout validation passed")

        # Validate direct item checkout with direct_item.id
        res_direct_id = self.client.post("/api/farmer/marketplace/checkout/validate",
                                         headers={"Authorization": f"Bearer {self.farmer_token}"},
                                         json={"source": "direct", "direct_item": {"id": self.test_listing_id, "quantity": 1}})
        self.assertEqual(res_direct_id.status_code, 200)
        print("✓ direct_item with id property validation passed")

        # Validate non-existent listing ID returns 404
        res_invalid = self.client.post("/api/farmer/marketplace/checkout/validate",
                                       headers={"Authorization": f"Bearer {self.farmer_token}"},
                                       json={"listing_id": 999999})
        self.assertEqual(res_invalid.status_code, 404)
        print("✓ Non-existent product ID handled gracefully with 404")

    def test_3_place_cod_order_and_history(self):
        # Place COD order from cart
        order_payload = {
            "source": "cart",
            "payment_method": "cod",
            "farmer_name": "Ramesh Patil",
            "farmer_phone": "9876543210",
            "delivery_address": "Plot 42, Handigund Farmgate, Raibag",
            "taluk": "Raibag",
            "district": "Belagavi",
            "state": "Karnataka",
            "pincode": "591317",
            "delivery_pref": "delivery",
            "notes": "Deliver near village cooperative milk society"
        }
        res = self.client.post("/api/farmer/marketplace/orders",
                               headers={"Authorization": f"Bearer {self.farmer_token}"},
                               json=order_payload)
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertIn("order", data)
        order = data["order"]
        order_id = order["id"]
        order_num = order["order_number"]
        self.assertTrue(order_num.startswith("ORD-"))
        self.assertEqual(order["payment_method"], "cod")
        self.assertEqual(order["order_status"], "Order Placed")
        print(f"✓ COD Order placed successfully: #{order_num} (ID: {order_id})")

        # Cart should now be empty
        res_cart = self.client.get("/api/farmer/marketplace/cart",
                                   headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res_cart.get_json()["count"], 0)
        print("✓ Farmer cart cleared after order placement")

        # Farmer order history should contain this order
        res_orders = self.client.get("/api/farmer/marketplace/orders",
                                     headers={"Authorization": f"Bearer {self.farmer_token}"})
        self.assertEqual(res_orders.status_code, 200)
        history = res_orders.get_json()["orders"]
        self.assertGreaterEqual(len(history), 1)
        found = any(o["order_number"] == order_num for o in history)
        self.assertTrue(found)
        print(f"✓ Order verified in farmer order history: {len(history)} total orders")

        # Officer views order list
        res_officer = self.client.get("/api/officer/marketplace/orders",
                                      headers={"Authorization": f"Bearer {self.officer_token}"})
        self.assertEqual(res_officer.status_code, 200)
        staff_orders = res_officer.get_json()["orders"]
        self.assertTrue(any(o["id"] == order_id for o in staff_orders))
        print("✓ Order visible in officer staff portal")

        # Officer updates status to 'Preparing' then 'Shipped'
        res_up = self.client.put(f"/api/officer/marketplace/orders/{order_id}/status",
                                 headers={"Authorization": f"Bearer {self.officer_token}"},
                                 json={"status": "Preparing"})
        self.assertEqual(res_up.status_code, 200)
        self.assertEqual(res_up.get_json()["new_status"], "Preparing")

        res_up2 = self.client.put(f"/api/officer/marketplace/orders/{order_id}/status",
                                  headers={"Authorization": f"Bearer {self.officer_token}"},
                                  json={"status": "Shipped"})
        self.assertEqual(res_up2.status_code, 200)
        self.assertEqual(res_up2.get_json()["new_status"], "Shipped")
        print("✓ Officer updated order status: Preparing -> Shipped")

    def test_4_online_payment_handling(self):
        # Direct order with online payment when Razorpay keys are not configured
        res = self.client.post("/api/farmer/marketplace/orders",
                               headers={"Authorization": f"Bearer {self.farmer_token}"},
                               json={
                                   "source": "direct",
                                   "direct_item": {"listing_id": self.test_listing_id, "quantity": 1},
                                   "payment_method": "online",
                                   "farmer_name": "Ramesh Patil",
                                   "farmer_phone": "9876543210",
                                   "delivery_address": "Handigund",
                                   "pincode": "591317"
                               })
        # If keys are missing, returns 400 with honest unavailable message
        # If keys are configured, returns 201 with razorpay_order_id
        if res.status_code == 400:
            err = res.get_json()["error"]
            self.assertIn("unconfigured", err.lower())
            print(f"✓ Honest unconfigured response returned for missing online payment keys: '{err[:60]}...'")
        else:
            self.assertEqual(res.status_code, 201)
            print("✓ Razorpay online payment order initiated")


if __name__ == "__main__":
    unittest.main()
