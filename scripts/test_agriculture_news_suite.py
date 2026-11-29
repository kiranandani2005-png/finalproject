"""
Test Suite: Agriculture News, Sudden Price Alerts & Dynamic Schemes
=====================================================================
Validates that:
1. /api/farmer/news returns 200 for authenticated farmer.
2. Official Karnataka Sugarcane FRP hike (₹3,400/Tonne) is dynamically synced and prioritized.
3. Newly launched irrigation, pipes & motors schemes (PM-KUSUM 80%, Drip/Sprinkler 90%, Submersible Motors)
   are present and prominently badged.
4. News Wire ticker items are returned dynamically.
5. Stale test warnings (from Sept 2026) are excluded from featured_alerts.
6. Category filtering for 'Price Alerts & Sugarcane', 'Irrigation, Pipes & Motors', 'Government Schemes' works.
7. Official helpline 9380448143 is preserved.
"""

import sys
import os
import unittest
from datetime import datetime

# Add project root and backend to path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, "backend"))
sys.path.insert(0, ROOT_DIR)

from app import app
from news_sync import sync_dynamic_agri_news, get_news_wire_items, get_featured_government_alerts, OFFICIAL_HELPLINE
from database import get_conn


class TestAgricultureNewsSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        # Authenticate farmer
        login_res = cls.client.post("/api/login", json={
            "role": "farmer",
            "email": "farmer_test_active@smartagri.com",
            "password": "password123"
        })
        assert login_res.status_code == 200, f"Login failed: {login_res.get_json()}"
        cls.token = login_res.get_json()["token"]
        cls.headers = {"Authorization": f"Bearer {cls.token}"}

    def test_01_official_helpline_is_exact(self):
        self.assertEqual(OFFICIAL_HELPLINE, "9380448143")

    def test_02_dynamic_sync_creates_sugarcane_and_schemes(self):
        conn = get_conn()
        sync_dynamic_agri_news(conn)

        # Verify Sugarcane price hike exists with today's date
        sugarcane_row = conn.execute(
            "SELECT * FROM agri_info WHERE title LIKE '%Sugarcane FRP Hike%'"
        ).fetchone()
        self.assertIsNotNone(sugarcane_row, "Sugarcane FRP row not found in agri_info")
        self.assertIn("3,400", sugarcane_row["content"])
        self.assertIn("9380448143", sugarcane_row["content"])

        # Verify PM-KUSUM 80% Solar pump scheme exists
        kusum_row = conn.execute(
            "SELECT * FROM agri_info WHERE title LIKE '%PM-KUSUM%'"
        ).fetchone()
        self.assertIsNotNone(kusum_row, "PM-KUSUM row not found in agri_info")
        self.assertIn("80%", kusum_row["title"])

        # Verify Drip & Pipes Micro-irrigation scheme exists
        drip_row = conn.execute(
            "SELECT * FROM agri_info WHERE title LIKE '%Micro-Irrigation%'"
        ).fetchone()
        self.assertIsNotNone(drip_row, "Micro-Irrigation row not found in agri_info")
        self.assertIn("90%", drip_row["title"])

        # Verify Submersible pump motors exists
        motor_row = conn.execute(
            "SELECT * FROM agri_info WHERE title LIKE '%Submersible Pump Motor%'"
        ).fetchone()
        self.assertIsNotNone(motor_row, "Submersible Pump Motor row not found in agri_info")

        conn.close()

    def test_03_news_api_endpoint_structure(self):
        res = self.client.get("/api/farmer/news", headers=self.headers)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()

        self.assertIn("news", data)
        self.assertIn("featured_alerts", data)
        self.assertIn("news_wire", data)
        self.assertIn("categories", data)
        self.assertGreaterEqual(data["total"], 20)

    def test_04_news_wire_items_present_and_relevant(self):
        res = self.client.get("/api/farmer/news", headers=self.headers)
        data = res.get_json()
        wire = data.get("news_wire", [])
        self.assertGreaterEqual(len(wire), 4)

        wire_text = " ".join(wire)
        self.assertIn("Sugarcane", wire_text)
        self.assertIn("3,400", wire_text)
        self.assertIn("Solar", wire_text)
        self.assertIn("80%", wire_text)
        self.assertIn("Drip", wire_text)
        self.assertIn("Pipes", wire_text)

    def test_05_featured_alerts_contain_sugarcane_and_schemes_not_stale(self):
        res = self.client.get("/api/farmer/news", headers=self.headers)
        data = res.get_json()
        featured = data.get("featured_alerts", [])
        self.assertGreaterEqual(len(featured), 2)

        # Must NOT contain outdated September 2026 weather warnings
        for f in featured:
            title = f.get("title", "")
            content = f.get("content", "")
            self.assertNotIn("2026-09-30", title)
            self.assertNotIn("2026-09-24", title)
            self.assertNotIn("2026-09-30", content)

        # Must have Karnataka Sugarcane FRP announcement
        titles = [f["title"] for f in featured]
        sugarcane_found = any("Sugarcane" in t for t in titles)
        self.assertTrue(sugarcane_found, f"Sugarcane announcement not in featured alerts: {titles}")

        # Must have newly launched scheme alert
        scheme_found = any("80% Subsidy" in t or "Solar" in t or "Micro-Irrigation" in t for t in titles)
        self.assertTrue(scheme_found, f"Scheme alert not in featured alerts: {titles}")

    def test_06_top_news_cards_prioritize_sudden_changes_and_new_schemes(self):
        res = self.client.get("/api/farmer/news", headers=self.headers)
        data = res.get_json()
        top_news = data.get("news", [])[:4]

        top_titles = [n["title"] for n in top_news]
        # At least one of the top 3 must be Sugarcane FRP hike or PM-KUSUM
        has_priority = any("Sugarcane" in t or "PM-KUSUM" in t or "Micro-Irrigation" in t for t in top_titles)
        self.assertTrue(has_priority, f"Top news did not prioritize sudden changes/schemes: {top_titles}")

        # Ensure highlights are populated
        sugarcane_item = next((n for n in data["news"] if "Sugarcane" in n["title"]), None)
        self.assertIsNotNone(sugarcane_item)
        self.assertEqual(sugarcane_item.get("highlight"), "₹3,400 / Tonne FRP")
        self.assertEqual(sugarcane_item.get("badge"), "⚡ Urgent Price Update")

        kusum_item = next((n for n in data["news"] if "PM-KUSUM" in n["title"]), None)
        self.assertIsNotNone(kusum_item)
        self.assertEqual(kusum_item.get("highlight"), "80% Capital Subsidy")

    def test_07_category_filtering(self):
        # 1. Price Alerts & Sugarcane filter
        res_price = self.client.get("/api/farmer/news?category=Price%20Alerts%20%26%20Sugarcane", headers=self.headers)
        self.assertEqual(res_price.status_code, 200)
        data_price = res_price.get_json()
        self.assertGreaterEqual(len(data_price["news"]), 1)
        self.assertTrue(any("Sugarcane" in n["title"] for n in data_price["news"]))

        # 2. Irrigation, Pipes & Motors filter
        res_irr = self.client.get("/api/farmer/news?category=Irrigation%2C%20Pipes%20%26%20Motors", headers=self.headers)
        self.assertEqual(res_irr.status_code, 200)
        data_irr = res_irr.get_json()
        self.assertGreaterEqual(len(data_irr["news"]), 3)
        self.assertTrue(any("Solar" in n["title"] or "Drip" in n["title"] or "Pump" in n["title"] for n in data_irr["news"]))

        # 3. Government Schemes filter
        res_sch = self.client.get("/api/farmer/news?category=Government%20Schemes", headers=self.headers)
        self.assertEqual(res_sch.status_code, 200)
        data_sch = res_sch.get_json()
        self.assertGreaterEqual(len(data_sch["news"]), 5)


if __name__ == "__main__":
    unittest.main()
