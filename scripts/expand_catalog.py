import os
import sys

catalog_path = "backend/karnataka_crops_catalog.py"
with open(catalog_path, "r", encoding="utf-8") as f:
    code = f.read()

new_crops = {
    'garlic': {
        'name': 'Garlic (Lahsun / Bellulli)',
        'icon': '🧄',
        'optimal_soils': ['sandy loam', 'clay loam', 'alluvial', 'red loam'],
        'tolerant_soils': ['black', 'medium black'],
        'water_regime': 'assured_only',
        'optimal_ph': (6.0, 7.5),
        'duration_days': 120,
        'duration_category': 'medium',
        'duration_display': '120-130 days (Medium Duration)',
        'season': ['rabi', 'kharif'],
        'optimal_seasons': ['Rabi (Winter)', 'Kharif (Monsoon)'],
        'sowing_window': 'October 15 – November 15 (Rabi); June 15 – July 15 (Kharif)',
        'harvest_window': 'February – March (Rabi); October – November (Kharif)',
        'why_suitable': 'Suited for well-drained loamy soils with cool dry winter for bulb swelling.',
        'rainfall_suitability': '600–800 mm or controlled micro-irrigation',
        'temperature_suitability': '15°C–28°C during vegetative & bulb formation',
        'image_url': '/images/crops/garlic.jpg',
        'source_institute': 'ICAR-DOGR & UHS Bagalkot',
        'zones': ['zone_1', 'zone_2', 'zone_3', 'zone_8']
    },
    'french_beans': {
        'name': 'French Beans (Hulagayi / Beans)',
        'icon': '🌱',
        'optimal_soils': ['red sandy loam', 'red loam', 'clay loam', 'alluvial'],
        'tolerant_soils': ['medium black', 'laterite'],
        'water_regime': 'assured_only',
        'optimal_ph': (5.8, 7.0),
        'duration_days': 65,
        'duration_category': 'short',
        'duration_display': '60-70 days (Early-Maturing Catch Crop)',
        'season': ['kharif', 'rabi', 'summer'],
        'optimal_seasons': ['Kharif (Monsoon)', 'Rabi (Winter)', 'Summer / Zaid (Pre-Monsoon)'],
        'sowing_window': 'July 01 – August 15 (Kharif); October 15 – November 30 (Rabi)',
        'harvest_window': 'September – October (Kharif); December – January (Rabi)',
        'why_suitable': 'High-value short-duration catch crop (<70 days) popular across Karnataka vegetable belts.',
        'rainfall_suitability': '600–900 mm or light furrow/drip irrigation',
        'temperature_suitability': '18°C–30°C optimal pod setting',
        'image_url': '/images/crops/french_beans.jpg',
        'source_institute': 'ICAR-IIHR Bengaluru & UAS Bangalore',
        'zones': ['zone_4', 'zone_5', 'zone_6', 'zone_7', 'zone_8']
    },
    'green_peas': {
        'name': 'Green Peas (Batani)',
        'icon': '🟢',
        'optimal_soils': ['loam', 'sandy loam', 'clay loam', 'alluvial'],
        'tolerant_soils': ['red loam', 'medium black'],
        'water_regime': 'assured_only',
        'optimal_ph': (6.0, 7.5),
        'duration_days': 75,
        'duration_category': 'short',
        'duration_display': '70-80 days (Early-Maturing Catch Crop)',
        'season': ['rabi'],
        'optimal_seasons': ['Rabi (Winter)'],
        'sowing_window': 'October 15 – November 20 (Rabi)',
        'harvest_window': 'December 20 – January 30 (Rabi)',
        'why_suitable': 'Winter vegetable legume offering high market value and nitrogen fixation.',
        'rainfall_suitability': '500–700 mm; sensitive to waterlogging',
        'temperature_suitability': '12°C–22°C cool season legume',
        'image_url': '/images/crops/green_peas.jpg',
        'source_institute': 'ICAR-IIVR & UAS Dharwad',
        'zones': ['zone_3', 'zone_4', 'zone_8']
    },
    'pineapple': {
        'name': 'Pineapple (Ananas)',
        'icon': '🍍',
        'optimal_soils': ['laterite', 'red sandy loam', 'sandy loam'],
        'tolerant_soils': ['coastal alluvium', 'red loam'],
        'water_regime': 'rainfed_tolerant',
        'optimal_ph': (4.5, 6.0),
        'duration_days': 450,
        'duration_category': 'long',
        'duration_display': '15-18 months (Perennial Fruit Crop)',
        'season': ['year_round', 'kharif'],
        'optimal_seasons': ['Year-Round / Perennial', 'Kharif (Monsoon)'],
        'sowing_window': 'June – August (Monsoon Planting)',
        'harvest_window': '15–18 months after planting (Year-Round flowering)',
        'why_suitable': 'Thrives in Coastal & Malnad high rainfall belts of Uttara Kannada, Udupi & Dakshina Kannada.',
        'rainfall_suitability': '1500–3000 mm heavy monsoon rainfall',
        'temperature_suitability': '22°C–32°C warm humid tropical',
        'image_url': '/images/crops/pineapple.jpg',
        'source_institute': 'ICAR-CPCRI & UAHS Shivamogga',
        'zones': ['zone_9', 'zone_10']
    },
    'curry_leaves': {
        'name': 'Curry Leaves (Karibevu)',
        'icon': '🌿',
        'optimal_soils': ['red sandy loam', 'red loam', 'alluvial'],
        'tolerant_soils': ['black', 'medium black', 'laterite'],
        'water_regime': 'rainfed_tolerant',
        'optimal_ph': (6.0, 7.5),
        'duration_days': 365,
        'duration_category': 'long',
        'duration_display': 'Perennial Commercial Shrub',
        'season': ['year_round', 'kharif'],
        'optimal_seasons': ['Year-Round / Perennial', 'Kharif (Monsoon)'],
        'sowing_window': 'June – July or onset of monsoon',
        'harvest_window': 'Year-Round periodic harvests every 60–75 days',
        'why_suitable': 'Perennial aromatic cash crop cultivated extensively in Dharwad, Haveri, and Belagavi belts.',
        'rainfall_suitability': '600–1000 mm or supplemental irrigation',
        'temperature_suitability': '20°C–36°C tropical sunshine',
        'image_url': '/images/crops/curry_leaves.jpg',
        'source_institute': 'UAS Dharwad & UHS Bagalkot',
        'zones': ['zone_3', 'zone_8', 'zone_4']
    },
    'cumin': {
        'name': 'Cumin (Jeera)',
        'icon': '🌱',
        'optimal_soils': ['sandy loam', 'loam', 'medium black'],
        'tolerant_soils': ['alluvial', 'clay loam'],
        'water_regime': 'assured_only',
        'optimal_ph': (6.5, 7.8),
        'duration_days': 100,
        'duration_category': 'medium',
        'duration_display': '90-110 days (Medium Duration)',
        'season': ['rabi'],
        'optimal_seasons': ['Rabi (Winter)'],
        'sowing_window': 'November 01 – November 25 (Rabi)',
        'harvest_window': 'February – March',
        'why_suitable': 'Dry semi-arid winter spice requiring moderate temperature and clear weather during flowering.',
        'rainfall_suitability': '300–450 mm winter crop',
        'temperature_suitability': '15°C–25°C cool dry season',
        'image_url': '/images/crops/cumin.jpg',
        'source_institute': 'ICAR-NRCSS & UHS Bagalkot',
        'zones': ['zone_2', 'zone_3']
    }
}

import importlib.util
spec = importlib.util.spec_from_file_location('cat', catalog_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

crops = dict(mod.KARNATAKA_ADDITIONAL_CROPS)
crops.update(new_crops)

metrics = dict(mod.ALL_CROP_METRICS)
for k, v in new_crops.items():
    metrics[k] = {
        'image_url': v['image_url'],
        'rainfall_suitability': v['rainfall_suitability'],
        'temperature_suitability': v['temperature_suitability'],
        'default_category': 'commonly_cultivated'
    }

import pprint
crops_code = pprint.pformat(crops, width=120, sort_dicts=False)
metrics_code = pprint.pformat(metrics, width=120, sort_dicts=False)

# Re-write catalog
header_end = code.find("KARNATAKA_ADDITIONAL_CROPS =")
new_file_content = code[:header_end] + "KARNATAKA_ADDITIONAL_CROPS = " + crops_code + "\n\nALL_CROP_METRICS = " + metrics_code + "\n"

with open(catalog_path, "w", encoding="utf-8") as f:
    f.write(new_file_content)

print(f"Updated {catalog_path} with {len(crops)} additional crops!")
