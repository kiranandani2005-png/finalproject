import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BASE_DIR))

from crop_recommendation_engine import run_crop_recommendation_engine

def run_tests():
    print("--- 1. Handigund with Canal Command (Kharif) ---")
    res1 = run_crop_recommendation_engine(
        soil_type="Deep Black Soil",
        season="Kharif (Monsoon)",
        water_supply="Canal / River Command",
        location_name="Handigund, Raibag, Belagavi",
        duration_pref="any",
        resolved_geo=None,
        environmental_data=None,
        soil_ph=7.4
    )
    print("Granularity:", res1["location"]["data_granularity"])
    print("Village stats available:", res1["location"]["village_stats_available"])
    print("Notice:", res1["location"]["granularity_notice"])
    for c in res1["recommended_crops"][:5]:
        ev = c["local_cultivation_evidence"]
        print(f" * {c['crop_name']} ({c['crop_key']}): Score {c['suitability_score']}, Conf {c['confidence_pct']}% | Area: {ev['area_display']} | {ev['status_tag']}")

    print("\n--- 2. Handigund Rainfed (Kharif) ---")
    res2 = run_crop_recommendation_engine(
        soil_type="Deep Black Soil",
        season="Kharif (Monsoon)",
        water_supply="Rainfed / Rain-water",
        location_name="Handigund, Raibag, Belagavi",
        duration_pref="any",
        resolved_geo=None,
        environmental_data=None,
        soil_ph=7.4
    )
    r2_keys = [c["crop_key"] for c in res2["recommended_crops"]]
    print("Rainfed top crop keys:", r2_keys)
    assert "sugarcane" not in r2_keys, "Sugarcane MUST NOT be recommended under rainfed!"
    assert "turmeric" not in r2_keys, "Turmeric MUST NOT be recommended under rainfed!"
    for c in res2["recommended_crops"][:4]:
        print(f" * {c['crop_name']}: Score {c['suitability_score']} | Water: {c['water_requirement']}")

    print("\n--- 3. Handigund Early-Maturing (<90 days) ---")
    res3 = run_crop_recommendation_engine(
        soil_type="Deep Black Soil",
        season="Kharif (Monsoon)",
        water_supply="Canal / River Command",
        location_name="Handigund, Raibag, Belagavi",
        duration_pref="early",
        resolved_geo=None,
        environmental_data=None,
        soil_ph=7.4
    )
    top_early = res3["recommended_crops"][0]
    print(f" * Top Early: {top_early['crop_name']} ({top_early['crop_duration']}) - Score {top_early['suitability_score']}")
    assert top_early["is_early_maturing"] is True

    print("\n--- 4. Kaladgi, Bagalkot (Annual / Irrigated) ---")
    res4 = run_crop_recommendation_engine(
        soil_type="Medium Black Soil",
        season="Year-Round / Perennial",
        water_supply="Borewell / Irrigated",
        location_name="Kaladgi, Bagalkot, Bagalkote",
        duration_pref="any",
        resolved_geo=None,
        environmental_data=None,
        soil_ph=7.6
    )
    print("Granularity:", res4["location"]["data_granularity"])
    print("Village stats available:", res4["location"]["village_stats_available"])
    for c in res4["recommended_crops"][:5]:
        ev = c["local_cultivation_evidence"]
        print(f" * {c['crop_name']} ({c['crop_key']}): Score {c['suitability_score']}, Conf {c['confidence_pct']}% | Area: {ev['area_display']} | {ev['status_tag']}")

    print("\n--- 5. Obscure Village with Honest Fallback Notice ---")
    res5 = run_crop_recommendation_engine(
        soil_type="Medium Black Soil",
        season="Kharif (Monsoon)",
        water_supply="Borewell / Irrigated",
        location_name="Channamma Nagar, Belagavi",
        duration_pref="any",
        resolved_geo=None,
        environmental_data=None,
        soil_ph=None
    )
    print("Granularity:", res5["location"]["data_granularity"])
    print("Village stats available:", res5["location"]["village_stats_available"])
    print("Notice:", res5["location"]["granularity_notice"])
    assert res5["location"]["village_stats_available"] is False
    assert "unavailable" in res5["location"]["granularity_notice"].lower()

    print("\nALL VERIFICATION CHECKS PASSED PERFECTLY!")

if __name__ == "__main__":
    run_tests()
