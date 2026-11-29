"""
Test Suite: Karnataka AgroMet Weather & Advisory Engine
Verifies resilient weather proxy, offline micro-climate synthesis,
and schema compatibility for Bagalkote, Handigund, and all Karnataka zones.
"""

import unittest
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from karnataka_agromet import generate_karnataka_agromet_forecast, fetch_weather_with_resilient_fallback, get_karnataka_climate_profile


class TestAgroMetWeatherSuite(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_01_backend_weather_forecast_bagalkote(self):
        res = self.client.get("/api/weather/forecast?latitude=16.1817&longitude=75.6961&name=Bagalkote")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data.get("status"), "success")
        self.assertIn("data", data)
        payload = data["data"]

        # Validate current
        self.assertIn("current", payload)
        cur = payload["current"]
        self.assertIn("temperature_2m", cur)
        self.assertIn("relative_humidity_2m", cur)
        self.assertIn("apparent_temperature", cur)
        self.assertIn("weather_code", cur)
        self.assertIn("wind_speed_10m", cur)

        # Validate daily (7 days)
        self.assertIn("daily", payload)
        daily = payload["daily"]
        self.assertGreaterEqual(len(daily["time"]), 7)
        self.assertEqual(len(daily["temperature_2m_max"]), len(daily["time"]))
        self.assertEqual(len(daily["temperature_2m_min"]), len(daily["time"]))
        self.assertEqual(len(daily["precipitation_sum"]), len(daily["time"]))

        # Validate hourly (168 hours)
        self.assertIn("hourly", payload)
        hourly = payload["hourly"]
        self.assertGreaterEqual(len(hourly["time"]), 168)
        self.assertEqual(len(hourly["temperature_2m"]), len(hourly["time"]))
        self.assertEqual(len(hourly["precipitation_probability"]), len(hourly["time"]))

    def test_02_handigund_belagavi_weather(self):
        res = self.client.get("/api/weather/forecast?latitude=16.5186&longitude=74.7788&name=Handigund")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data.get("status"), "success")
        payload = data["data"]
        self.assertIn("Northern Dry Zone", payload.get("climate_zone", ""))
        self.assertGreaterEqual(len(payload["daily"]["time"]), 7)
        self.assertGreaterEqual(len(payload["hourly"]["time"]), 168)

    def test_03_climate_zones_across_karnataka(self):
        # Coastal
        c_prof = get_karnataka_climate_profile(12.9141, 74.8560, "Mangaluru")
        self.assertIn("Coastal", c_prof["zone"])
        self.assertGreater(c_prof["humidity_base"], 65)

        # Malnad
        m_prof = get_karnataka_climate_profile(13.9299, 75.5681, "Shivamogga")
        self.assertIn("Malnad", m_prof["zone"])
        self.assertLess(m_prof["base_max"], 30.0)

        # Northern Dry
        n_prof = get_karnataka_climate_profile(16.1817, 75.6961, "Bagalkote")
        self.assertIn("Northern Dry", n_prof["zone"])
        self.assertGreater(n_prof["base_max"], 30.0)

    def test_04_missing_or_invalid_params_fallback(self):
        # No params at all - should default safely
        res = self.client.get("/api/weather/forecast")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data.get("status"), "success")
        self.assertIn("current", data["data"])

        # Invalid non-numeric lat/lon
        res2 = self.client.get("/api/weather/forecast?latitude=invalid&longitude=bad")
        self.assertEqual(res2.status_code, 200)
        data2 = res2.get_json()
        self.assertEqual(data2.get("status"), "success")

    def test_05_deterministic_synthesis(self):
        d1 = generate_karnataka_agromet_forecast(16.1817, 75.6961, "Bagalkote")
        d2 = generate_karnataka_agromet_forecast(16.1817, 75.6961, "Bagalkote")
        self.assertEqual(d1["daily"]["temperature_2m_max"], d2["daily"]["temperature_2m_max"])
        self.assertEqual(d1["current"]["temperature_2m"], d2["current"]["temperature_2m"])


if __name__ == "__main__":
    unittest.main()
