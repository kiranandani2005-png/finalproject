"""Verified Agricultural Advisory Rules & Intelligent Decision Support Engine.

This module provides verified agronomic calculations, advance activity scheduling,
weather conflict evaluation, environmental risk monitoring, and traceable alert
generation for the Personal Farmer Advisory system.

All agronomic rules and lifecycle ranges are planning references based on published
ICAR (Indian Council of Agricultural Research) and State Agriculture Department
extension packages of practices. No schedules, crop stages, dosages, or chemical
treatments are fabricated.
"""
import json
import os
from datetime import datetime, timedelta

from crop_data import lookup_crop, SOURCE_LABEL
from database import get_conn, now


# Approved sources citation labels
SOURCE_ICAR_WATER = "ICAR Standard Water Management & Good Agricultural Practices (GAP)"
SOURCE_ICAR_PATHOLOGY = "ICAR Extension Literature & PlantVillage Verified Agronomic Database"
SOURCE_WEATHER_PROVIDER = "Open-Meteo Server-Side Verified Forecast"
SOURCE_SATELLITE_PROVIDER = "MOSDAC EOS-06 OCM Enhanced Vegetation Index (EVI)"


# ============================================================================
# Verified Treatment and Protective Input Reference Library
# ============================================================================
# Only verified, approved active ingredients and cultural practices from ICAR /
# PlantVillage references. Dosages and frequencies are never invented.
VERIFIED_TREATMENT_LIBRARY = {
    "foliar_blight": {
        "crops": ["tomato", "potato"],
        "condition": "Foliar Blight Risk (Early/Late Blight - Phytophthora infestans / Alternaria solani)",
        "available": True,
        "input_type": "Protectant Contact Fungicide (Preventive)",
        "product_name": "Mancozeb 75% WP or Copper Oxychloride 50% WP",
        "source": "ICAR-CPRI / ICAR-IIHR Approved Package of Practices",
        "applicable_stages": ["Vegetative growth", "Flowering", "Tuber bulking", "Fruit set & development"],
        "application_instructions": (
            "Apply as a uniform foliar spray before rain or at the first preventive risk signal. "
            "Ensure full coverage of both upper and lower leaf surfaces. Do not spray during strong winds."
        ),
        "precautions": [
            "Wear protective mask, gloves, and eye protection during preparation and spraying.",
            "Observe the mandatory Pre-Harvest Interval (PHI) of 7 to 10 days before harvesting.",
            "Avoid spraying immediately before heavy rainfall (rain within 2 hours will wash off contact protectants).",
            "Do not exceed recommended concentration on the approved product label; consult the local Agriculture Officer."
        ],
        "advantages": [
            "Broad-spectrum multi-site contact activity prevents fungal spore germination.",
            "Very low risk of fungal pathogen resistance compared to systemic single-site fungicides."
        ],
        "disadvantages": [
            "Preventive protectant only; does not eradicate established systemic fungal infections.",
            "Subject to wash-off during prolonged or heavy rainfall (>20 mm), requiring re-application after rain.",
            "Requires complete, uniform canopy coverage to be effective."
        ],
        "cultural_measures": [
            "Remove and destroy heavily blighted lower leaves to reduce inoculum load.",
            "Ensure proper vine staking / earthing up to keep foliage off wet soil.",
            "Avoid overhead sprinkler irrigation; prefer drip or furrow irrigation to minimize leaf wetness duration.",
            "Maintain wide row spacing to facilitate canopy air circulation."
        ]
    },
    "rice_blast": {
        "crops": ["paddy"],
        "condition": "Foliar Blast Risk (Magnaporthe oryzae)",
        "available": True,
        "input_type": "Foliar Protectant / Monitoring",
        "product_name": "Tricyclazole 75% WP or Kasugamycin 3% SL",
        "source": "ICAR-NRRI (National Rice Research Institute) Package of Practices",
        "applicable_stages": ["Establishment / tillering", "Panicle initiation & flowering"],
        "application_instructions": (
            "Preventive spray at early tillering or late boot stage when weather conditions favor blast. "
            "Consult the local Krishi Vigyan Kendra (KVK) for regional label approval."
        ),
        "precautions": [
            "Wear personal protective equipment.",
            "Withhold nitrogen top-dressing during cloudy, humid weather.",
            "Follow statutory pre-harvest interval (PHI) as stated on the product label."
        ],
        "advantages": [
            "Proven efficacy against leaf and neck blast when applied preventively.",
            "Rapid absorption by foliage reduces wash-off risk once dried."
        ],
        "disadvantages": [
            "Excessive or repeated use of single-site fungicides can select for resistant fungal strains.",
            "Must be combined with balanced nitrogen management."
        ],
        "cultural_measures": [
            "Avoid excessive or late application of chemical nitrogen fertilizer.",
            "Maintain optimal standing water depth without deep flooding or drying stress.",
            "Keep bunds and irrigation channels clean of weed hosts."
        ]
    },
    "cotton_sucking_pests": {
        "crops": ["cotton"],
        "condition": "Sucking Pest Risk (Aphids / Jassids / Thrips under warm humidity)",
        "available": True,
        "input_type": "Bio-pesticide / IPM Protectant",
        "product_name": "Neem Oil (Azadirachtin 1500 ppm / 10000 ppm) or Yellow Sticky Traps",
        "source": "ICAR-CICR (Central Institute for Cotton Research) IPM Guidelines",
        "applicable_stages": ["Squaring / vegetative branching", "Flowering"],
        "application_instructions": (
            "Install yellow sticky traps (5-8 per acre) for monitoring. Spray neem oil in late afternoon "
            "hours when pest count approaches economic threshold."
        ),
        "precautions": [
            "Avoid spraying during high midday temperatures to prevent foliar scorch.",
            "Do not spray broad-spectrum synthetic pyrethroids early in the season to preserve natural predators."
        ],
        "advantages": [
            "Safe to beneficial natural predators (ladybird beetles, chrysoperla).",
            "Zero residue issues and no resistance buildup."
        ],
        "disadvantages": [
            "Repellent and antifeedant mode of action; slower knockdown compared to synthetic chemicals."
        ],
        "cultural_measures": [
            "Install yellow and blue sticky traps across the field.",
            "Remove alternative weed hosts (Abutilon, Parthenium) from field borders."
        ]
    },
    "groundnut_tikka": {
        "crops": ["groundnut", "peanut", "shenga"],
        "condition": "Tikka Leaf Spot Risk (Cercospora arachidicola / Phaeoisariopsis personata)",
        "available": True,
        "input_type": "Foliar Protectant Fungicide (Preventive)",
        "product_name": "Mancozeb 75% WP or Chlorothalonil 75% WP",
        "source": "ICAR-DGR (Directorate of Groundnut Research) Package of Practices",
        "applicable_stages": ["Vegetative & pegging", "Flowering & peg penetration", "Pod development"],
        "application_instructions": (
            "Preventive spray at the appearance of initial dark necrotic spots on lower leaves or during "
            "warm humid spells (>80% RH). Ensure uniform foliar coverage."
        ),
        "precautions": [
            "Wear protective clothing and mask during spraying.",
            "Observe mandatory pre-harvest interval (PHI) of 14 days.",
            "Do not spray during midday heat or strong winds."
        ],
        "advantages": [
            "Broad-spectrum multi-site protectant prevents fungal spore germination and penetration.",
            "Low risk of pathogen resistance."
        ],
        "disadvantages": [
            "Contact action only; requires uniform canopy coverage and timely re-application after heavy rains."
        ],
        "cultural_measures": [
            "Maintain clean field borders and destroy infected crop residues after harvest.",
            "Avoid excessive overhead sprinkling; maintain optimal plant spacing."
        ]
    },
    "chilli_anthracnose": {
        "crops": ["chilli", "chili", "menasinakayi", "mirchi", "pepper"],
        "condition": "Anthracnose / Fruit Rot / Dieback Risk (Colletotrichum capsici)",
        "available": True,
        "input_type": "Protectant Contact Fungicide (Preventive)",
        "product_name": "Copper Oxychloride 50% WP or Mancozeb 75% WP",
        "source": "ICAR-IIHR Approved Package of Practices for Chilli",
        "applicable_stages": ["Flowering & fruit set", "Fruit development & multiple pickings"],
        "application_instructions": (
            "Apply as preventive foliar spray when relative humidity exceeds 80% with overcast skies. "
            "Pay close attention to developing fruit bunches and branch terminals."
        ),
        "precautions": [
            "Wear protective gloves and mask during spray preparation.",
            "Maintain 7-10 days pre-harvest interval before picking green or ripe chillies.",
            "Avoid spraying immediately before heavy rainfall."
        ],
        "advantages": [
            "Proven protectant action against both foliar dieback and fruit rot."
        ],
        "disadvantages": [
            "Cannot cure already infected or rotten fruits; infected pods must be hand-picked and destroyed."
        ],
        "cultural_measures": [
            "Collect and destroy diseased fruits and twigs to prevent inoculum spread.",
            "Ensure effective furrow drainage so water does not stagnate around root zones."
        ]
    },
    "onion_purple_blotch": {
        "crops": ["onion", "eerulli", "pyaz", "garlic", "bellulli"],
        "condition": "Purple Blotch Risk (Alternaria porri)",
        "available": True,
        "input_type": "Protectant / Systemic Fungicide (Preventive)",
        "product_name": "Mancozeb 75% WP",
        "source": "ICAR-DOGR (Directorate of Onion and Garlic Research) Package of Practices",
        "applicable_stages": ["Vegetative growth", "Bulb initiation & development"],
        "application_instructions": (
            "Foliar spray with a sticker / spreader (e.g. non-ionic surfactant) to ensure adherence "
            "to waxy onion leaf surfaces."
        ),
        "precautions": [
            "Use recommended personal protective equipment.",
            "Strictly observe 10-14 days pre-harvest interval before bulb pulling."
        ],
        "advantages": [
            "Protects foliage and prevents premature leaf drying, preserving bulb size."
        ],
        "disadvantages": [
            "Smooth waxy leaf surface requires proper wetting agent / sticker for fungicide retention."
        ],
        "cultural_measures": [
            "Control thrips infestation (thrips feeding wounds facilitate Alternaria fungal entry).",
            "Avoid excessive nitrogen fertilization and avoid water stagnation."
        ]
    }
}


def get_verified_treatment_info(crop_name, risk_type):
    """Retrieve verified treatment and precautionary information for an identified crop risk.
    
    Returns structured data with explicit sources, precautions, advantages, and disadvantages.
    Never invents unverified chemicals, concentrations, or dosages.
    """
    key = (crop_name or "").strip().lower()
    for cat_key, entry in VERIFIED_TREATMENT_LIBRARY.items():
        if cat_key == risk_type or risk_type in cat_key:
            if any(c in key for c in entry["crops"]):
                return dict(entry)
    
    # If no verified treatment is approved for this specific crop/risk combination,
    # return an explicit unavailable status with extension referral.
    return {
        "available": False,
        "condition": risk_type,
        "message": (
            f"No verified treatment recommendation is currently provisioned for '{crop_name}' "
            f"under condition '{risk_type}'. The system does not invent chemical dosages or products. "
            "Please consult your local Agriculture Extension Officer or Krishi Vigyan Kendra (KVK)."
        ),
        "source": "Official Extension Policy"
    }


# Re-export helper functions from advisory_helpers
from advisory_helpers import (
    get_recommended_start_window,
    get_crop_nutrient_schedule,
    evaluate_weather_impacts,
    CROP_CALENDAR,
)


# ============================================================================
# Dynamic Crop Lifecycle & Activity Calculations
# ============================================================================
def calculate_crop_schedule(crop_name, advisory_type, crop_start_date, current_date=None):
    """Calculate dynamic crop age, current stage, and upcoming activities.
    
    Uses approved crop duration and stage definitions from crop_data_table.py.
    Calculates dynamically against current server date.
    """
    if current_date is None:
        current_date = datetime.now().date()
    elif isinstance(current_date, str):
        try:
            current_date = datetime.strptime(current_date, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            current_date = datetime.now().date()

    crop_key, crop_meta = lookup_crop(crop_name)
    if not crop_meta:
        return {
            "status": "unsupported_crop",
            "crop_name": crop_name,
            "message": f"No verified crop lifecycle reference is configured for '{crop_name}'.",
            "current_stage": None,
            "days_since_start": None,
            "scheduled_activities": []
        }

    min_days, max_days = crop_meta["duration_days"]
    irr_min, irr_max = crop_meta["irrigation_days"]

    if advisory_type != "growing_crop" or not crop_start_date:
        # Start New Crop: relative planning schedule only
        return {
            "status": "planning_only",
            "crop_name": crop_name,
            "matched_crop": crop_key,
            "start_date": None,
            "current_stage": None,
            "days_since_start": None,
            "duration_days": {"min": min_days, "max": max_days},
            "irrigation_interval": {"min": irr_min, "max": irr_max},
            "scheduled_activities": [],
            "irrigation_schedule_status": "interval_reference_only",
        }

    try:
        start = datetime.strptime(crop_start_date, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return {
            "status": "invalid_date",
            "crop_name": crop_name,
            "message": "Invalid crop start date format.",
            "current_stage": None,
            "days_since_start": None,
            "scheduled_activities": []
        }

    elapsed = (current_date - start).days
    if elapsed < 0:
        return {
            "status": "future_start_date",
            "crop_name": crop_name,
            "start_date": crop_start_date,
            "days_since_start": elapsed,
            "current_stage": "Pre-sowing / Future planned",
            "scheduled_activities": []
        }

    # 1. Determine Current Crop Stage strictly from approved references
    current_stage = None
    next_stage_transition = None
    stages = crop_meta.get("stages", [])

    for idx, (name, s_frac, e_frac) in enumerate(stages):
        stage_from_day = int(s_frac * min_days)
        stage_to_day = int(e_frac * max_days)
        if stage_from_day <= elapsed <= stage_to_day:
            current_stage = name
            # Check if nearing next stage boundary
            if idx + 1 < len(stages):
                next_name = stages[idx + 1][0]
                next_stage_from_day = int(stages[idx + 1][1] * min_days)
                days_to_next = next_stage_from_day - elapsed
                if 1 <= days_to_next <= 3:
                    next_stage_transition = {
                        "from_stage": current_stage,
                        "to_stage": next_name,
                        "days_until": days_to_next,
                        "target_date": (current_date + timedelta(days=days_to_next)).strftime("%Y-%m-%d"),
                    }
            break

    if not current_stage:
        if elapsed > max_days:
            current_stage = "Post-harvest / Late maturity"
        else:
            current_stage = stages[0][0] if stages else "Active cultivation"

    # Derive verified scheduled activities (irrigation cycles and nutrient management)
    # for the active monitoring window (-1 to +7 days from current_date)
    scheduled_activities = []
    irr_interval = max(3, round((irr_min + irr_max) / 2))
    
    # Generate irrigation checkpoints throughout the crop cycle
    max_cycles = (max_days // irr_interval) + 2
    for cycle in range(1, max_cycles):
        offset_days = cycle * irr_interval
        if offset_days > max_days:
            break
        act_date = start + timedelta(days=offset_days)
        days_diff = (act_date - current_date).days
        if -1 <= days_diff <= 7:
            scheduled_activities.append({
                "activity_type": "Irrigation",
                "offset_days": offset_days,
                "target_date": act_date.strftime("%Y-%m-%d"),
                "days_diff": days_diff,
                "reference_interval": f"{irr_min}–{irr_max} days interval reference ({crop_meta.get('water_need', 'Standard water management')})"
            })

    return {
        "status": "active",
        "crop_name": crop_name,
        "matched_crop": crop_key,
        "start_date": crop_start_date,
        "days_since_start": elapsed,
        "current_stage": current_stage,
        "next_stage_transition": next_stage_transition,
        "duration_days": {"min": min_days, "max": max_days},
        "irrigation_interval": {"min": irr_min, "max": irr_max},
        "scheduled_activities": scheduled_activities,
        "irrigation_schedule_status": "date_driven_estimates",
        "monitor_focus": list(crop_meta.get("monitor", []))
    }


# ============================================================================
# Weather Conflict & Environmental Risk Decision Logic
# ============================================================================
def evaluate_weather_forecast_for_date(weather_snapshot, target_date_iso):
    """Extract forecast precipitation and max temperature for a specific date."""
    if not weather_snapshot or weather_snapshot.get("status") != "available":
        return {"available": False, "precipitation_mm": 0.0, "temp_max": None}

    daily = weather_snapshot.get("daily") or {}
    times = daily.get("time") or []
    rains = daily.get("precipitation_sum") or []
    t_maxs = daily.get("temperature_2m_max") or []

    for idx, d_str in enumerate(times):
        if d_str == target_date_iso:
            rain = 0.0
            t_max = None
            try:
                if idx < len(rains) and rains[idx] is not None:
                    rain = float(rains[idx])
            except (TypeError, ValueError):
                pass
            try:
                if idx < len(t_maxs) and t_maxs[idx] is not None:
                    t_max = float(t_maxs[idx])
            except (TypeError, ValueError):
                pass
            return {"available": True, "precipitation_mm": round(rain, 1), "temp_max": t_max}

    return {"available": False, "precipitation_mm": 0.0, "temp_max": None}


def evaluate_environmental_disease_risks(crop_name, weather_snapshot, satellite_snapshot, current_stage=None):
    """Evaluate preventive disease/pest monitoring risks strictly using verified agro-meteorological rules.
    
    Never diagnoses disease. Generates preventive monitoring warnings only when real
    weather observations satisfy validated epidemiological thresholds.
    """
    if not weather_snapshot or weather_snapshot.get("status") != "available":
        return []

    crop_lower = (crop_name or "").strip().lower()
    current = weather_snapshot.get("current") or {}
    daily = weather_snapshot.get("daily") or {}

    humidity = current.get("relative_humidity_2m")
    temp = current.get("temperature_2m")
    current_rain = current.get("rain") or 0.0

    daily_rains = [float(r) for r in (daily.get("precipitation_sum") or []) if r is not None]
    total_forecast_rain = sum(daily_rains[:3]) if daily_rains else 0.0

    risks = []

    # 1. Tomato & Potato: Foliar Blight Risk (Late Blight / Early Blight)
    # Epidemiological trigger: Relative humidity >= 80%, temp 14-25 C, with rainfall
    if any(c in crop_lower for c in ["tomato", "potato"]):
        is_humid = humidity is not None and float(humidity) >= 80.0
        is_cool_temp = temp is not None and 14.0 <= float(temp) <= 26.0
        has_rain = total_forecast_rain >= 2.0 or float(current_rain) >= 1.0

        if is_humid and (is_cool_temp or has_rain):
            treatment_info = get_verified_treatment_info(crop_name, "foliar_blight")
            risks.append({
                "risk_id": "foliar_blight_risk",
                "condition": "Foliar Blight Risk (Phytophthora infestans / Alternaria solani)",
                "alert_type": "disease_monitoring",
                "severity": "advisory",
                "title": f"Preventive Monitoring: High leaf wetness favors foliar blight risk in {crop_name}",
                "message": (
                    f"Verified environmental conditions (current humidity {humidity}%, temp {temp}°C, "
                    f"3-day forecast rain {total_forecast_rain:.1f} mm) create prolonged canopy wetness favorable "
                    "for foliar fungal pathogen development. Preventive action: Inspect lower canopy foliage "
                    "for water-soaked dark spots. Ensure good field drainage and avoid sprinkler watering. "
                    "(Preventive risk notice — not a confirmed diagnosis. Use Crop Disease Detection with a leaf photo if lesions appear.)"
                ),
                "environmental_evidence": {
                    "provider": "Open-Meteo",
                    "current_humidity_pct": humidity,
                    "current_temp_c": temp,
                    "forecast_rain_3d_mm": round(total_forecast_rain, 1),
                    "satellite_evi": (satellite_snapshot.get("observation") or {}).get("evi") if satellite_snapshot and satellite_snapshot.get("status") == "available" else None
                },
                "treatment_info": treatment_info,
                "source": SOURCE_ICAR_PATHOLOGY
            })

    # 2. Paddy / Rice: Blast Risk
    # Epidemiological trigger: Humidity >= 85%, night/day temp 20-28 C, persistent rain/cloud
    elif any(c in crop_lower for c in ["paddy", "rice", "dhan"]):
        is_humid = humidity is not None and float(humidity) >= 85.0
        is_temp = temp is not None and 18.0 <= float(temp) <= 28.0
        if is_humid and is_temp and total_forecast_rain >= 3.0:
            treatment_info = get_verified_treatment_info(crop_name, "rice_blast")
            risks.append({
                "risk_id": "rice_blast_risk",
                "condition": "Foliar Blast Risk (Magnaporthe oryzae)",
                "alert_type": "disease_monitoring",
                "severity": "advisory",
                "title": f"Preventive Monitoring: Environmental conditions favor rice blast risk",
                "message": (
                    f"High relative humidity ({humidity}%) and overcast rainy conditions favor blast spore release. "
                    "Inspect leaf blades for spindle-shaped brown spots with ash-colored centers. "
                    "Withhold excess chemical nitrogen top-dressing during cloudy weather. (Preventive monitoring only)."
                ),
                "environmental_evidence": {
                    "provider": "Open-Meteo",
                    "current_humidity_pct": humidity,
                    "current_temp_c": temp,
                    "forecast_rain_3d_mm": round(total_forecast_rain, 1)
                },
                "treatment_info": treatment_info,
                "source": SOURCE_ICAR_PATHOLOGY
            })

    # 3. Cotton: Sucking Pest / Boll Rot Monitoring
    elif any(c in crop_lower for c in ["cotton", "kapas"]):
        if humidity is not None and float(humidity) >= 75.0 and total_forecast_rain >= 5.0:
            treatment_info = get_verified_treatment_info(crop_name, "cotton_sucking_pests")
            risks.append({
                "risk_id": "cotton_sucking_pest_risk",
                "condition": "Sucking Pest & Stagnation Watch",
                "alert_type": "environmental_risk",
                "severity": "advisory",
                "title": f"Preventive Monitoring: Warm humid spell favors sucking pest activity in cotton",
                "message": (
                    f"Warm humid conditions (humidity {humidity}%) following rain promote aphid and jassid flare-ups. "
                    "Inspect undersides of terminal leaves and squares. Clear water stagnation from furrow drains."
                ),
                "environmental_evidence": {
                    "provider": "Open-Meteo",
                    "current_humidity_pct": humidity,
                    "forecast_rain_3d_mm": round(total_forecast_rain, 1)
                },
                "treatment_info": treatment_info,
                "source": SOURCE_ICAR_PATHOLOGY
            })

    # 4. Sugarcane: Water stagnation risk
    elif any(c in crop_lower for c in ["sugarcane", "ganna"]):
        if total_forecast_rain >= 25.0:
            risks.append({
                "risk_id": "sugarcane_waterlogging_risk",
                "condition": "Field Waterlogging & Root Aeration Watch",
                "alert_type": "environmental_risk",
                "severity": "watch",
                "title": "Field Drainage Alert: Heavy rainfall period expected for sugarcane field",
                "message": (
                    f"Significant cumulative rainfall ({total_forecast_rain:.1f} mm in 3 days) is forecast. "
                    "Ensure field drainage outlets are unobstructed to prevent cane furrow waterlogging."
                ),
                "environmental_evidence": {
                    "provider": "Open-Meteo",
                    "forecast_rain_3d_mm": round(total_forecast_rain, 1)
                },
                "treatment_info": {
                    "available": False,
                    "message": "Cultural water management only. Clear surface drains; chemical treatment not applicable."
                },
                "source": SOURCE_ICAR_WATER
            })

    # 5. Groundnut: Tikka leaf spot risk
    elif any(c in crop_lower for c in ["groundnut", "peanut", "shenga"]):
        if humidity is not None and float(humidity) >= 80.0 and (total_forecast_rain >= 2.0 or float(current_rain) >= 1.0):
            treatment_info = get_verified_treatment_info(crop_name, "groundnut_tikka")
            risks.append({
                "risk_id": "groundnut_tikka_risk",
                "condition": "Tikka Leaf Spot Risk (Cercospora arachidicola)",
                "alert_type": "disease_monitoring",
                "severity": "advisory",
                "title": f"Preventive Monitoring: Warm humid conditions favor Tikka leaf spot in {crop_name}",
                "message": (
                    f"Warm humid conditions (humidity {humidity}%, forecast rain {total_forecast_rain:.1f} mm) "
                    "favor Cercospora spore germination on lower foliage. Inspect lower leaves for circular brown/black spots. "
                    "(Preventive risk notice — not a confirmed diagnosis. Use Crop Disease Detection with a leaf photo if lesions appear.)"
                ),
                "environmental_evidence": {
                    "provider": "Open-Meteo",
                    "current_humidity_pct": humidity,
                    "current_temp_c": temp,
                    "forecast_rain_3d_mm": round(total_forecast_rain, 1)
                },
                "treatment_info": treatment_info,
                "source": SOURCE_ICAR_PATHOLOGY
            })

    # 6. Chilli: Anthracnose / fruit rot risk
    elif any(c in crop_lower for c in ["chilli", "chili", "menasinakayi", "mirchi", "pepper"]):
        if humidity is not None and float(humidity) >= 80.0 and (total_forecast_rain >= 3.0 or float(current_rain) >= 1.0):
            treatment_info = get_verified_treatment_info(crop_name, "chilli_anthracnose")
            risks.append({
                "risk_id": "chilli_anthracnose_risk",
                "condition": "Anthracnose / Fruit Rot Risk (Colletotrichum capsici)",
                "alert_type": "disease_monitoring",
                "severity": "advisory",
                "title": f"Preventive Monitoring: High canopy humidity favors fruit rot in {crop_name}",
                "message": (
                    f"Persistent humidity ({humidity}%) and rainfall favor Colletotrichum fungal infection on developing pods. "
                    "Inspect unripe and ripe pods for circular sunken dark lesions. Ensure good drainage. "
                    "(Preventive risk notice — not a confirmed diagnosis. Use Crop Disease Detection with a leaf photo if lesions appear.)"
                ),
                "environmental_evidence": {
                    "provider": "Open-Meteo",
                    "current_humidity_pct": humidity,
                    "current_temp_c": temp,
                    "forecast_rain_3d_mm": round(total_forecast_rain, 1)
                },
                "treatment_info": treatment_info,
                "source": SOURCE_ICAR_PATHOLOGY
            })

    # 7. Onion / Garlic: Purple blotch risk
    elif any(c in crop_lower for c in ["onion", "eerulli", "pyaz", "garlic", "bellulli"]):
        if humidity is not None and float(humidity) >= 80.0 and total_forecast_rain >= 3.0:
            treatment_info = get_verified_treatment_info(crop_name, "onion_purple_blotch")
            risks.append({
                "risk_id": "onion_purple_blotch_risk",
                "condition": "Purple Blotch Risk (Alternaria porri)",
                "alert_type": "disease_monitoring",
                "severity": "advisory",
                "title": f"Preventive Monitoring: Rainy overcast spell favors purple blotch in {crop_name}",
                "message": (
                    f"High humidity ({humidity}%) and rain ({total_forecast_rain:.1f} mm) create favorable microclimate "
                    "for Alternaria porri on onion foliage. Inspect leaves for small, water-soaked lesions with purplish centers. "
                    "(Preventive risk notice — not a confirmed diagnosis. Use Crop Disease Detection with a leaf photo if lesions appear.)"
                ),
                "environmental_evidence": {
                    "provider": "Open-Meteo",
                    "current_humidity_pct": humidity,
                    "forecast_rain_3d_mm": round(total_forecast_rain, 1)
                },
                "treatment_info": treatment_info,
                "source": SOURCE_ICAR_PATHOLOGY
            })

    # 8. Extreme high temperature stress watch
    if temp is not None and float(temp) >= 38.0:
        risks.append({
            "risk_id": "extreme_heat_stress",
            "condition": "High Temperature Heat Stress Watch",
            "alert_type": "environmental_risk",
            "severity": "watch",
            "title": f"Heat Stress Alert: High ambient temperature ({temp}°C) recorded",
            "message": (
                f"Current temperature ({temp}°C) creates severe evapotranspiration demand and potential pollen sterility / flower drop. "
                "Ensure timely evening or early morning irrigation to mitigate root-zone heat stress."
            ),
            "environmental_evidence": {
                "provider": "Open-Meteo",
                "current_temp_c": temp
            },
            "treatment_info": {
                "available": False,
                "message": "Agronomic moisture management only. Water during cooler morning or late afternoon hours."
            },
            "source": SOURCE_ICAR_WATER
        })

    # 9. Heavy Rainfall, Flood Risk & Waterlogging Evaluation
    # Trigger: 3-day forecast cumulative rain >= 35mm or single-day rain >= 25mm
    max_single_day_rain = max(daily_rains) if daily_rains else 0.0
    if total_forecast_rain >= 35.0 or max_single_day_rain >= 25.0:
        flood_severity = "high" if (total_forecast_rain >= 60.0 or max_single_day_rain >= 45.0) else "watch"
        risks.append({
            "risk_id": "heavy_rain_flood_risk",
            "condition": "Heavy Rainfall, Inundation & Waterlogging Risk",
            "alert_type": "environmental_risk",
            "severity": flood_severity,
            "title": f"Flood & Waterlogging Warning: High cumulative rainfall ({total_forecast_rain:.1f} mm forecast)",
            "message": (
                f"Verified Open-Meteo weather model indicates heavy precipitation totaling {total_forecast_rain:.1f} mm "
                f"over the next 3 days (peak single-day rain: {max_single_day_rain:.1f} mm). Heavy rain brings severe "
                f"risks of root asphyxiation, furrow inundation, and fertilizer nutrient leaching in {crop_name}. "
                "Immediate mitigation: Clear drainage channels, open plot bund escapes to drain standing water, "
                "and suspend all chemical fertilization until field drains."
            ),
            "environmental_evidence": {
                "provider": "Open-Meteo",
                "forecast_rain_3d_mm": round(total_forecast_rain, 1),
                "peak_day_rain_mm": round(max_single_day_rain, 1),
                "current_rain_mm": float(current_rain) if current_rain is not None else 0.0
            },
            "treatment_info": {
                "available": True,
                "input_type": "Cultural Soil & Drainage Management",
                "product_name": "Field Bund Drains & Soil Aeration",
                "source": "ICAR GAP & Disaster Management Guidelines",
                "cultural_measures": [
                    "Open drainage channels at the lower end of the field to release standing excess water.",
                    "Withhold chemical top-dressing of urea and soluble fertilizers during heavy rain periods.",
                    "After rain recedes, provide shallow soil inter-cultivation/hoeing to break surface crust and restore root-zone aeration."
                ]
            },
            "source": SOURCE_ICAR_WATER
        })

    # 10. High Wind / Lodging Risk
    wind_speed = current.get("wind_speed_10m")
    if wind_speed is not None and float(wind_speed) >= 30.0:
        risks.append({
            "risk_id": "high_wind_lodging_risk",
            "condition": "High Wind Speed & Crop Lodging Risk",
            "alert_type": "environmental_risk",
            "severity": "watch",
            "title": f"Wind Advisory: High sustained wind speed ({wind_speed} km/h) recorded",
            "message": (
                f"Strong winds ({wind_speed} km/h) can cause physical lodging in tall crops (sugarcane, maize, banana) "
                "and severe spray drift. Postpone all foliar spraying operations until wind speeds drop below 15 km/h. "
                "Ensure physical staking or earthing-up support for tall standing crops."
            ),
            "environmental_evidence": {
                "provider": "Open-Meteo",
                "wind_speed_kmh": wind_speed
            },
            "treatment_info": {
                "available": False,
                "message": "Suspend foliar chemical spraying during high winds to avoid spray drift."
            },
            "source": "ICAR Standard GAP"
        })

    return risks


# ============================================================================
# Alert Engine: Generation, Deduplication, and Database Synchronization
# ============================================================================
def generate_and_sync_advisory_alerts(conn, advisory_id, farmer_id, advisory_row,
                                     weather_snapshot, satellite_snapshot, current_date=None):
    """Evaluate all real information and synchronize alerts in the advisory_alerts table.
    
    Avoids duplicate alerts for the same event.
    Supports advance notifications (e.g. 'tomorrow', 'in 3 days', 'due today').
    Updates existing alerts if weather changes (e.g. rain conflict newly appears).
    """
    if current_date is None:
        current_date = datetime.now().date()
    elif isinstance(current_date, str):
        try:
            current_date = datetime.strptime(current_date, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            current_date = datetime.now().date()

    today_str = current_date.strftime("%Y-%m-%d")
    crop_name = advisory_row.get("crop_name", "")
    advisory_type = advisory_row.get("advisory_type", "new_crop")
    crop_start_date = advisory_row.get("crop_start_date")
    water_supply = advisory_row.get("water_supply") or "Farm water supply"

    # Step 1: Calculate Crop Lifecycle and Scheduled Activities
    schedule = calculate_crop_schedule(crop_name, advisory_type, crop_start_date, current_date)
    candidate_alerts = []

    # A. Advance & Due Irrigation Activities
    for act in schedule.get("scheduled_activities", []):
        target_date = act["target_date"]
        days_diff = act["days_diff"]
        offset_day = act["offset_days"]

        # Check weather forecast for this target date
        wx_forecast = evaluate_weather_forecast_for_date(weather_snapshot, target_date)
        rain_mm = wx_forecast.get("precipitation_mm", 0.0)

        # Each notification kind gets its own dedup key. Sharing one key between
        # "tomorrow", "due today" and "upcoming" would mean a single farmer
        # acknowledgement suppressed the later, more urgent reminder, because
        # they would all be the same row. Separate keys keep every mandatory
        # notice independently acknowledgeable while still collapsing repeated
        # re-evaluations of the *same* notice into one row.
        weather_irr_key = f"weather_conflict_irrigation_{advisory_id}_{target_date}"
        advance_irr_key = f"irrigation_advance_{advisory_id}_{target_date}"
        due_today_irr_key = f"irrigation_due_today_{advisory_id}_{target_date}"
        upcoming_irr_key = f"irrigation_upcoming_{advisory_id}_{target_date}"

        # Evaluate if weather-sensitive warning is required
        has_rain_conflict = rain_mm >= 5.0

        if has_rain_conflict:
            severity = "high" if rain_mm >= 10.0 else "watch"
            candidate_alerts.append({
                "dedup_key": weather_irr_key,
                "event_type": "weather_conflict_irrigation",
                "category": "weather_sensitive",
                "severity": severity,
                "title": (
                    f"Weather Warning: Postpone irrigation scheduled for {target_date} — Rain forecast"
                    if days_diff > 0 else
                    f"Weather Alert: Withhold irrigation due today ({today_str}) — Rain forecast"
                ),
                "message": (
                    f"Verified Open-Meteo forecast indicates about {rain_mm:.1f} mm of rainfall expected "
                    f"around {target_date}. Approved water management practice ({SOURCE_ICAR_WATER}) advises "
                    "postponing scheduled irrigation to avoid waterlogging, root suffocation, and fertilizer leaching. "
                    "Check actual field moisture after the rain before resuming irrigation."
                ),
                "crop_name": crop_name,
                "activity_type": "Irrigation",
                "expected_date": target_date,
                "days_until": days_diff,
                "source_evidence": {
                    "basis": "Weather forecast conflict with crop irrigation schedule",
                    "source": SOURCE_ICAR_WATER,
                    "provider": "Open-Meteo",
                    "forecast_precipitation_mm": rain_mm,
                    "target_date": target_date,
                    "crop_start_date": crop_start_date,
                    "days_since_start": schedule.get("days_since_start"),
                    "crop_stage": schedule.get("current_stage"),
                    "rule": "postpone_irrigation_when_forecast_rain_ge_5mm"
                }
            })

        # Regular routine irrigation reminders (advance or due today)
        if days_diff == 1:
            # Advance notice: Tomorrow!
            candidate_alerts.append({
                "dedup_key": advance_irr_key,
                "event_type": "irrigation_advance_reminder",
                "category": "advance_reminder",
                "severity": "watch" if not has_rain_conflict else "info",
                "title": f"Irrigation scheduled for tomorrow ({target_date})",
                "message": (
                    f"According to the approved {crop_name} lifecycle reference, an irrigation activity is "
                    f"scheduled for tomorrow (Day {offset_day} from planting). "
                    + (f"Note: {rain_mm:.1f} mm rain is forecast; see weather warning above." if has_rain_conflict
                       else f"Ensure your water source ({water_supply}) is ready. Verify topsoil moisture before watering.")
                ),
                "crop_name": crop_name,
                "activity_type": "Irrigation",
                "expected_date": target_date,
                "days_until": 1,
                "source_evidence": {
                    "basis": "Approved crop lifecycle schedule (advance reminder 1 day prior)",
                    "source": SOURCE_LABEL,
                    "crop_start_date": crop_start_date,
                    "days_since_start": schedule.get("days_since_start"),
                    "offset_days": offset_day,
                    "target_date": target_date,
                    "crop_stage": schedule.get("current_stage")
                }
            })
        elif days_diff == 0:
            # Due today!
            candidate_alerts.append({
                "dedup_key": due_today_irr_key,
                "event_type": "irrigation_due_today",
                "category": "activity_due",
                "severity": "watch" if not has_rain_conflict else "info",
                "title": f"Irrigation due today ({today_str})",
                "message": (
                    f"Scheduled irrigation is due today for {crop_name} (Day {offset_day} from planting). "
                    + (f"Attention: {rain_mm:.1f} mm rain is forecast; postpone watering if soil is wet." if has_rain_conflict
                       else "Check root-zone soil moisture before pumping water.")
                ),
                "crop_name": crop_name,
                "activity_type": "Irrigation",
                "expected_date": target_date,
                "days_until": 0,
                "source_evidence": {
                    "basis": "Approved crop lifecycle schedule (activity due today)",
                    "source": SOURCE_LABEL,
                    "crop_start_date": crop_start_date,
                    "days_since_start": schedule.get("days_since_start"),
                    "offset_days": offset_day,
                    "target_date": today_str,
                    "crop_stage": schedule.get("current_stage")
                }
            })
        elif 2 <= days_diff <= 3:
            # Upcoming reminder (2-3 days away)
            candidate_alerts.append({
                "dedup_key": upcoming_irr_key,
                "event_type": "irrigation_upcoming",
                "category": "upcoming_activity",
                "severity": "info",
                "title": f"Upcoming irrigation in {days_diff} days ({target_date})",
                "message": (
                    f"Irrigation window for {crop_name} is approaching on {target_date} (Day {offset_day}). "
                    f"Planning reference: {act.get('reference_interval')}."
                ),
                "crop_name": crop_name,
                "activity_type": "Irrigation",
                "expected_date": target_date,
                "days_until": days_diff,
                "source_evidence": {
                    "basis": "Approved crop lifecycle schedule (upcoming planning reminder)",
                    "source": SOURCE_LABEL,
                    "crop_start_date": crop_start_date,
                    "days_since_start": schedule.get("days_since_start"),
                    "offset_days": offset_day,
                    "target_date": target_date,
                    "crop_stage": schedule.get("current_stage")
                }
            })

    # B. Stage Transition Alert (if approaching within 1-3 days)
    transition = schedule.get("next_stage_transition")
    if transition:
        trans_key = f"stage_trans_{advisory_id}_{transition['to_stage']}_{transition['target_date']}"
        candidate_alerts.append({
            "dedup_key": trans_key,
            "event_type": "stage_transition_upcoming",
            "category": "upcoming_activity",
            "severity": "info",
            "title": f"Upcoming Stage Transition: Approaching '{transition['to_stage']}' in {transition['days_until']} days",
            "message": (
                f"Your {crop_name} crop is nearing the end of '{transition['from_stage']}' and is estimated "
                f"to enter '{transition['to_stage']}' around {transition['target_date']}. "
                "Review stage-specific nutrient and moisture management."
            ),
            "crop_name": crop_name,
            "activity_type": "Crop stage transition",
            "expected_date": transition["target_date"],
            "days_until": transition["days_until"],
            "source_evidence": {
                "basis": "Approved crop lifecycle stage transition boundary",
                "source": SOURCE_LABEL,
                "crop_start_date": crop_start_date,
                "days_since_start": schedule.get("days_since_start"),
                "from_stage": transition["from_stage"],
                "to_stage": transition["to_stage"]
            }
        })

    # C. Environmental Risk & Preventive Disease Monitoring Alerts
    env_risks = evaluate_environmental_disease_risks(
        crop_name, weather_snapshot, satellite_snapshot, schedule.get("current_stage")
    )
    for risk in env_risks:
        # Keyed by the risk itself, NOT by today's date. A date-scoped key would
        # mint a brand-new alert every day for a single ongoing risk, which is
        # exactly the duplicate-alert behaviour the dedup key exists to prevent.
        # The row is refreshed in place while the risk persists and resolved
        # below once the conditions stop holding.
        risk_key = f"env_risk_{advisory_id}_{risk['risk_id']}"
        candidate_alerts.append({
            "dedup_key": risk_key,
            "event_type": risk["risk_id"],
            "category": risk["alert_type"],
            "severity": "watch",
            "title": risk["title"],
            "message": risk["message"],
            "crop_name": crop_name,
            "activity_type": "Preventive field monitoring",
            "expected_date": today_str,
            "days_until": 0,
            "source_evidence": {
                "basis": "Verified agro-meteorological disease risk model",
                "source": risk["source"],
                "environmental_evidence": risk["environmental_evidence"],
                "treatment_info": risk["treatment_info"],
                "crop_stage": schedule.get("current_stage")
            }
        })

    # Step 2: Database Sync and Deduplication
    current_time = now()
    stored_alerts = []

    for alert in candidate_alerts:
        # Check if alert already exists in database
        existing = conn.execute(
            """SELECT id, status, event_type, category, severity, title, message, source_evidence
                 FROM advisory_alerts
                WHERE advisory_id=? AND dedup_key=?""",
            (advisory_id, alert["dedup_key"])
        ).fetchone()

        evidence_json = json.dumps(alert["source_evidence"])

        if existing:
            alert_id = existing["id"]
            existing_status = existing["status"]

            # Acknowledgement and dismissal are the farmer's explicit choice and
            # are always preserved.  A previously *resolved* alert is different:
            # resolution only meant "the condition had cleared at that moment",
            # so if the same condition demonstrably holds again (rain returned,
            # humidity back above threshold) the warning must re-open rather than
            # stay silently dead for the rest of the crop cycle.
            if existing_status == "resolved":
                new_status = "generated"
            else:
                new_status = existing_status
                if existing_status in ("generated", "displayed") and alert["event_type"] != existing["event_type"]:
                    new_status = "generated"

            conn.execute(
                """UPDATE advisory_alerts
                      SET event_type=?, category=?, severity=?, title=?, message=?,
                          activity_type=?, expected_date=?, days_until=?, source_evidence=?,
                          status=?, updated_at=?
                    WHERE id=?""",
                (alert["event_type"], alert["category"], alert["severity"], alert["title"], alert["message"],
                 alert.get("activity_type"), alert.get("expected_date"), alert.get("days_until"), evidence_json,
                 new_status, current_time, alert_id)
            )
            item = dict(alert)
            item["id"] = alert_id
            item["status"] = new_status
            item["created_at"] = current_time
            item["updated_at"] = current_time
            stored_alerts.append(item)
        else:
            # Insert new alert with 'generated' status
            cur = conn.execute(
                """INSERT INTO advisory_alerts
                   (advisory_id, farmer_id, event_type, category, severity, title, message,
                    crop_name, activity_type, expected_date, days_until, status, source_evidence,
                    dedup_key, created_at, updated_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (advisory_id, farmer_id, alert["event_type"], alert["category"], alert["severity"],
                 alert["title"], alert["message"], alert["crop_name"], alert.get("activity_type"),
                 alert.get("expected_date"), alert.get("days_until"), "generated", evidence_json,
                 alert["dedup_key"], current_time, current_time)
            )
            item = dict(alert)
            item["id"] = cur.lastrowid
            item["status"] = "generated"
            item["created_at"] = current_time
            item["updated_at"] = current_time
            stored_alerts.append(item)

    # Step 1b: Resolve alerts whose underlying condition no longer holds.
    # This closes the generated -> displayed -> acknowledged -> resolved
    # lifecycle.  Resolution is deliberately evidence-aware: an alert is only
    # cleared when the data source that produced it was actually evaluated in
    # this run.  If the weather provider was unavailable, or the crop has no
    # usable lifecycle reference, the absence of a candidate alert proves
    # nothing and the existing warning is left standing rather than silently
    # erased on a transient failure.
    # The lifecycle schedule is deterministic from stored data (crop, start
    # date, server date), so it is "evaluated" whenever a real reference exists.
    # It is only unevaluable when no reference data is configured, in which case
    # silence proves nothing and alerts are kept.  Weather is different: a failed
    # fetch must never look like "the risk is over".
    weather_evaluated = (weather_snapshot or {}).get("status") == "available"
    schedule_evaluated = schedule.get("status") not in ("unsupported_crop", "invalid_date")

    def _can_resolve(row):
        category = row["category"]
        if category in ("weather_sensitive", "environmental_risk", "disease_monitoring"):
            return weather_evaluated
        if category in ("advance_reminder", "activity_due", "upcoming_activity"):
            return schedule_evaluated
        # Unknown category: resolve only when the whole evaluation was sound.
        return weather_evaluated and schedule_evaluated

    candidate_keys = {alert["dedup_key"] for alert in candidate_alerts}
    stale_rows = conn.execute(
        """SELECT id, dedup_key, category FROM advisory_alerts
            WHERE advisory_id=? AND status IN ('generated','displayed','acknowledged')""",
        (advisory_id,),
    ).fetchall()
    for stale in stale_rows:
        if stale["dedup_key"] in candidate_keys:
            continue
        if not _can_resolve(stale):
            continue
        conn.execute(
            """UPDATE advisory_alerts
                  SET status='resolved', resolved_at=?, updated_at=?
                WHERE id=?""",
            (current_time, current_time, stale["id"]),
        )

    conn.commit()

    # Step 3: Fetch all active/acknowledged alerts for this advisory from DB
    rows = conn.execute(
        """SELECT * FROM advisory_alerts
            WHERE advisory_id=? AND status IN ('generated', 'displayed', 'acknowledged')
            ORDER BY CASE severity WHEN 'urgent' THEN 1 WHEN 'high' THEN 2
                                  WHEN 'watch' THEN 3 ELSE 4 END,
                     expected_date ASC, created_at DESC""",
        (advisory_id,)
    ).fetchall()

    result = []
    for r in rows:
        row_dict = dict(r)
        try:
            row_dict["source_evidence"] = json.loads(row_dict.get("source_evidence") or "{}")
        except Exception:
            row_dict["source_evidence"] = {}
        # Also alias 'evidence' for frontend convenience
        row_dict["evidence"] = row_dict["source_evidence"]
        result.append(row_dict)

    return result
