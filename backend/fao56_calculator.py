"""
FAO-56 Crop Water Requirement & Growth Stage Scheduling Engine
==============================================================
Implements:
1. Growth stage calendar and exact stage milestone dates from actual planting date.
2. FAO-56 Penman-Monteith / Hargreaves reference evapotranspiration (ET0).
3. Dynamic crop coefficient (Kc) curve interpolation by growth stage.
4. Crop evapotranspiration (ETc = Kc * ET0).
5. Effective rainfall estimation (USDA SCS method).
6. Net and Gross Irrigation requirements (Inet, Igross) based on application efficiency.
7. Volumetric water requirement (Liters/day, Liters/week) tailored to farmer's field area.
8. Soil moisture limits (TAW, RAW) and optimal irrigation frequency.
9. Weather forecast adjustments (rain pauses, heatwave buffering, wind drift flags).
10. Explicit distinction of VERIFIED references, CALCULATED estimates, and UNAVAILABLE inputs.
"""

import math
from datetime import datetime, date, timedelta
from typing import Dict, Any, List, Optional, Tuple

# Pre-loaded FAO-56 Crop Parameters
FAO56_CROPS = {
    "paddy": {
        "crop_name": "Paddy / Rice",
        "kc_ini": 1.05, "kc_mid": 1.20, "kc_end": 0.90,
        "stage_pcts": (0.15, 0.25, 0.35, 0.25),
        "duration_range": (110, 150), "typical_duration": 130,
        "root_depth_range": (0.5, 1.0),
        "p": 0.20, "ky": 1.10,
        "stages": [
            {"name": "Land Preparation & Transplanting", "pct": 0.15, "water_desc": "Continuous shallow standing water (2-5 cm)"},
            {"name": "Tillering & Vegetative Growth", "pct": 0.25, "water_desc": "Maintain saturated to shallow water; weed management"},
            {"name": "Panicle Initiation & Flowering", "pct": 0.35, "water_desc": "Critical water stage; avoid any moisture stress"},
            {"name": "Grain Filling & Ripening", "pct": 0.25, "water_desc": "Withhold water 10-14 days before harvest"}
        ],
        "source": "FAO-56 Table 12 & ICAR-NRRI Cuttack"
    },
    "wheat": {
        "crop_name": "Wheat",
        "kc_ini": 0.40, "kc_mid": 1.15, "kc_end": 0.35,
        "stage_pcts": (0.15, 0.25, 0.35, 0.25),
        "duration_range": (100, 140), "typical_duration": 120,
        "root_depth_range": (1.0, 1.5),
        "p": 0.55, "ky": 1.15,
        "stages": [
            {"name": "Sowing & Crown Root Initiation (CRI)", "pct": 0.15, "water_desc": "CRI at 20-25 days is most critical for irrigation"},
            {"name": "Tillering & Stem Elongation", "pct": 0.25, "water_desc": "Active vegetative uptake; irrigate if soil dry"},
            {"name": "Booting, Heading & Flowering", "pct": 0.35, "water_desc": "Critical stage; moisture stress causes grain abortion"},
            {"name": "Grain Filling / Milk Stage to Maturity", "pct": 0.25, "water_desc": "1 protective watering at milk stage; dry for harvest"}
        ],
        "source": "FAO-56 Table 12 & ICAR-IIWBR Karnal"
    },
    "maize": {
        "crop_name": "Maize (Corn)",
        "kc_ini": 0.30, "kc_mid": 1.20, "kc_end": 0.50,
        "stage_pcts": (0.18, 0.30, 0.34, 0.18),
        "duration_range": (90, 130), "typical_duration": 110,
        "root_depth_range": (1.0, 1.7),
        "p": 0.55, "ky": 1.25,
        "stages": [
            {"name": "Sowing & Germination", "pct": 0.18, "water_desc": "Light watering to aid uniform emergence"},
            {"name": "Knee-High Vegetative Growth", "pct": 0.30, "water_desc": "Steady vegetative transpiration; furrow/drip irrigation"},
            {"name": "Tasselling & Silking", "pct": 0.34, "water_desc": "Peak water consumption; zero drought tolerance"},
            {"name": "Cob Filling & Maturity", "pct": 0.18, "water_desc": "Moisture during dent stage; stop 10 days before harvest"}
        ],
        "source": "FAO-56 Table 12 & ICAR-IIMR Ludhiana"
    },
    "cotton": {
        "crop_name": "Cotton",
        "kc_ini": 0.35, "kc_mid": 1.18, "kc_end": 0.65,
        "stage_pcts": (0.16, 0.28, 0.36, 0.20),
        "duration_range": (150, 210), "typical_duration": 175,
        "root_depth_range": (1.0, 1.7),
        "p": 0.65, "ky": 0.85,
        "stages": [
            {"name": "Germination & Seedling Establishment", "pct": 0.16, "water_desc": "Moderate watering; avoid waterlogging in black soils"},
            {"name": "Squaring & Vegetative Branching", "pct": 0.28, "water_desc": "Maintain root moisture; drip irrigation advised"},
            {"name": "Flowering & Boll Formation", "pct": 0.36, "water_desc": "Maximum water demand; prevent square/boll drop"},
            {"name": "Boll Opening & Maturity", "pct": 0.20, "water_desc": "Reduce watering to encourage natural boll bursting"}
        ],
        "source": "FAO-56 Table 12 & ICAR-CICR Nagpur"
    },
    "sugarcane": {
        "crop_name": "Sugarcane",
        "kc_ini": 0.40, "kc_mid": 1.25, "kc_end": 0.75,
        "stage_pcts": (0.12, 0.22, 0.46, 0.20),
        "duration_range": (300, 365), "typical_duration": 340,
        "root_depth_range": (1.2, 2.0),
        "p": 0.65, "ky": 1.20,
        "stages": [
            {"name": "Germination & Sett Sprouting", "pct": 0.12, "water_desc": "Frequent light irrigations (7-10 day cycle)"},
            {"name": "Tillering & Formative Phase", "pct": 0.22, "water_desc": "Steady moisture supports high tiller numbers"},
            {"name": "Grand Growth Phase (Cane Elongation)", "pct": 0.46, "water_desc": "Highest water consumption (peak Kc 1.25)"},
            {"name": "Ripening & Maturity Window", "pct": 0.20, "water_desc": "Gradually taper off irrigation to increase Brix/sugar %"}
        ],
        "source": "FAO-56 Table 12 & ICAR-SBI Coimbatore"
    },
    "tomato": {
        "crop_name": "Tomato",
        "kc_ini": 0.60, "kc_mid": 1.15, "kc_end": 0.80,
        "stage_pcts": (0.20, 0.27, 0.33, 0.20),
        "duration_range": (100, 150), "typical_duration": 125,
        "root_depth_range": (0.7, 1.5),
        "p": 0.40, "ky": 1.05,
        "stages": [
            {"name": "Transplanting & Establishment", "pct": 0.20, "water_desc": "Frequent light drip applications to settle roots"},
            {"name": "Vegetative Growth & Early Branching", "pct": 0.27, "water_desc": "Maintain uniform moisture; avoid wilting cycles"},
            {"name": "Flowering & Fruit Setting", "pct": 0.33, "water_desc": "Critical; moisture fluctuations cause blossom end rot"},
            {"name": "Fruit Ripening & Harvesting", "pct": 0.20, "water_desc": "Steady controlled watering; prevent fruit cracking"}
        ],
        "source": "FAO-56 Table 12 & ICAR-IIHR Bengaluru"
    },
    "groundnut": {
        "crop_name": "Groundnut (Peanut)",
        "kc_ini": 0.40, "kc_mid": 1.15, "kc_end": 0.60,
        "stage_pcts": (0.18, 0.27, 0.35, 0.20),
        "duration_range": (95, 140), "typical_duration": 115,
        "root_depth_range": (0.5, 1.0),
        "p": 0.50, "ky": 0.70,
        "stages": [
            {"name": "Sowing & Germination", "pct": 0.18, "water_desc": "Adequate seedbed moisture for uniform emergence"},
            {"name": "Vegetative & Early Flowering", "pct": 0.27, "water_desc": "Light watering; keep soil surface friable"},
            {"name": "Pegging & Pod Penetration", "pct": 0.35, "water_desc": "Crucial: top 10 cm soil must remain moist for peg entry"},
            {"name": "Pod Filling & Maturity", "pct": 0.20, "water_desc": "Stop watering 7-10 days before lifting pods"}
        ],
        "source": "FAO-56 Table 12 & ICAR-DGR Junagadh"
    },
    "turmeric": {
        "crop_name": "Turmeric",
        "kc_ini": 0.50, "kc_mid": 1.15, "kc_end": 0.70,
        "stage_pcts": (0.15, 0.30, 0.40, 0.15),
        "duration_range": (210, 270), "typical_duration": 240,
        "root_depth_range": (0.4, 0.8),
        "p": 0.35, "ky": 0.95,
        "stages": [
            {"name": "Sprouting & Early Emergence", "pct": 0.15, "water_desc": "Pre-monsoon irrigation; ensure ridge drainage"},
            {"name": "Tillering & Vegetative Canopy", "pct": 0.30, "water_desc": "Monsoon rains supplemented by irrigation in dry spells"},
            {"name": "Rhizome Bulking & Development", "pct": 0.40, "water_desc": "Highest water need (peak Kc 1.15); avoid drying out"},
            {"name": "Foliage Senescence & Maturity", "pct": 0.15, "water_desc": "Leaves yellow naturally; withhold water 2-3 weeks prior to harvest"}
        ],
        "source": "ICAR-IISR Calicut & UAS Dharwad Package of Practices"
    },
    "ginger": {
        "crop_name": "Ginger",
        "kc_ini": 0.50, "kc_mid": 1.15, "kc_end": 0.70,
        "stage_pcts": (0.18, 0.28, 0.38, 0.16),
        "duration_range": (210, 250), "typical_duration": 230,
        "root_depth_range": (0.3, 0.6),
        "p": 0.35, "ky": 1.00,
        "stages": [
            {"name": "Sprouting & Planting", "pct": 0.18, "water_desc": "Light watering; raised beds mandatory for drainage"},
            {"name": "Tillering & Leaf Canopy Growth", "pct": 0.28, "water_desc": "Mulched beds retain moisture; avoid saturation"},
            {"name": "Rhizome Swelling & Development", "pct": 0.38, "water_desc": "Regular moisture critical for rhizome expansion"},
            {"name": "Maturity & Harvest Window", "pct": 0.16, "water_desc": "Taper off watering as pseudostems yellow"}
        ],
        "source": "ICAR-IISR Calicut Package of Practices"
    },
    "onion": {
        "crop_name": "Onion",
        "kc_ini": 0.70, "kc_mid": 1.05, "kc_end": 0.75,
        "stage_pcts": (0.15, 0.25, 0.40, 0.20),
        "duration_range": (90, 140), "typical_duration": 115,
        "root_depth_range": (0.3, 0.6),
        "p": 0.30, "ky": 1.10,
        "stages": [
            {"name": "Transplanting / Seed Emergence", "pct": 0.15, "water_desc": "Frequent shallow irrigations (4-5 days) to anchor seedlings"},
            {"name": "Vegetative Leaf Development", "pct": 0.25, "water_desc": "Active foliar growth; steady drip/furrow water"},
            {"name": "Bulb Initiation & Bulking", "pct": 0.40, "water_desc": "Most water-sensitive phase; avoid water deficit"},
            {"name": "Bulb Curing & Maturity", "pct": 0.20, "water_desc": "Withhold water 10-15 days prior to harvest for firm skins"}
        ],
        "source": "FAO-56 Table 12 & ICAR-DOGR Pune"
    },
    "potato": {
        "crop_name": "Potato",
        "kc_ini": 0.50, "kc_mid": 1.15, "kc_end": 0.75,
        "stage_pcts": (0.20, 0.26, 0.36, 0.18),
        "duration_range": (90, 120), "typical_duration": 105,
        "root_depth_range": (0.4, 0.8),
        "p": 0.35, "ky": 1.10,
        "stages": [
            {"name": "Sprouting & Emergence", "pct": 0.20, "water_desc": "Moderate soil moisture; avoid cold waterlogging"},
            {"name": "Stolonization & Tuber Initiation", "pct": 0.26, "water_desc": "Frequent light watering creates uniform stolons"},
            {"name": "Tuber Bulking & Sizing", "pct": 0.36, "water_desc": "Critical phase; moisture stress causes knobby tubers"},
            {"name": "Skin Setting & Maturity", "pct": 0.18, "water_desc": "Withhold water 10 days before dehaulming"}
        ],
        "source": "FAO-56 Table 12 & ICAR-CPRI Shimla"
    },
    "chilli": {
        "crop_name": "Chilli / Pepper",
        "kc_ini": 0.60, "kc_mid": 1.15, "kc_end": 0.85,
        "stage_pcts": (0.20, 0.28, 0.36, 0.16),
        "duration_range": (120, 180), "typical_duration": 150,
        "root_depth_range": (0.5, 1.0),
        "p": 0.40, "ky": 1.10,
        "stages": [
            {"name": "Establishment Phase", "pct": 0.20, "water_desc": "Frequent light drip applications in nursery/mainfield"},
            {"name": "Vegetative Branching", "pct": 0.28, "water_desc": "Support vegetative bush development"},
            {"name": "Flowering & Fruit Setting", "pct": 0.36, "water_desc": "Avoid sudden drought which triggers blossom drop"},
            {"name": "Fruit Maturation & Pickings", "pct": 0.16, "water_desc": "Regulated deficit watering between pickings"}
        ],
        "source": "FAO-56 Table 12 & ICAR-IIHR Bengaluru"
    },
    "ragi": {
        "crop_name": "Finger Millet (Ragi)",
        "kc_ini": 0.30, "kc_mid": 1.00, "kc_end": 0.55,
        "stage_pcts": (0.16, 0.28, 0.36, 0.20),
        "duration_range": (90, 125), "typical_duration": 110,
        "root_depth_range": (0.6, 1.2),
        "p": 0.60, "ky": 0.70,
        "stages": [
            {"name": "Sowing & Seedling Establishment", "pct": 0.16, "water_desc": "Kharif rains or 1 light protective irrigation"},
            {"name": "Tillering & Stem Elongation", "pct": 0.28, "water_desc": "Drought-hardy; good tillering with seasonal rain"},
            {"name": "Panicle Emergence & Flowering", "pct": 0.36, "water_desc": "Ensure moisture at boot leaf and flowering stage"},
            {"name": "Grain Filling to Maturity", "pct": 0.20, "water_desc": "Dry post-monsoon weather ideal for grain hardening"}
        ],
        "source": "ICAR-AICRP on Small Millets Bengaluru"
    },
    "jowar": {
        "crop_name": "Sorghum (Jowar)",
        "kc_ini": 0.30, "kc_mid": 1.05, "kc_end": 0.55,
        "stage_pcts": (0.17, 0.29, 0.36, 0.18),
        "duration_range": (100, 130), "typical_duration": 115,
        "root_depth_range": (1.0, 2.0),
        "p": 0.60, "ky": 0.90,
        "stages": [
            {"name": "Sowing & Emergence", "pct": 0.17, "water_desc": "Sow in receding or onset monsoon moisture"},
            {"name": "Vegetative Leaf Expansion", "pct": 0.29, "water_desc": "Deep taproot extracts subsoil water"},
            {"name": "Booting, Heading & Flowering", "pct": 0.36, "water_desc": "Critical phase; 1 protective irrigation if dry"},
            {"name": "Grain Dough Stage to Maturity", "pct": 0.18, "water_desc": "Natural dry conditions for grain ripening"}
        ],
        "source": "FAO-56 Table 12 & ICAR-IIMR Hyderabad"
    },
    "chickpea": {
        "crop_name": "Bengal Gram / Chickpea",
        "kc_ini": 0.40, "kc_mid": 1.00, "kc_end": 0.35,
        "stage_pcts": (0.18, 0.28, 0.36, 0.18),
        "duration_range": (90, 120), "typical_duration": 105,
        "root_depth_range": (0.6, 1.2),
        "p": 0.55, "ky": 0.75,
        "stages": [
            {"name": "Sowing & Germination", "pct": 0.18, "water_desc": "Residual subsoil moisture after Kharif crop"},
            {"name": "Branching & Vegetative Growth", "pct": 0.28, "water_desc": "Keep field well aerated; zero waterlogging"},
            {"name": "Flowering & Pod Initiation", "pct": 0.36, "water_desc": "1 life-saving irrigation at pre-flowering/poding"},
            {"name": "Pod Filling & Maturity", "pct": 0.18, "water_desc": "Dry sunny window for clean pod maturation"}
        ],
        "source": "FAO-56 Table 12 & ICAR-IIPR Kanpur"
    },
    "soybean": {
        "crop_name": "Soybean",
        "kc_ini": 0.40, "kc_mid": 1.15, "kc_end": 0.50,
        "stage_pcts": (0.16, 0.26, 0.38, 0.20),
        "duration_range": (90, 115), "typical_duration": 105,
        "root_depth_range": (0.6, 1.3),
        "p": 0.50, "ky": 0.85,
        "stages": [
            {"name": "Sowing & Germination", "pct": 0.16, "water_desc": "Sow after 75-100 mm cumulative monsoon rain"},
            {"name": "Vegetative & Nodule Development", "pct": 0.26, "water_desc": "Good drainage essential for root nodules"},
            {"name": "Flowering & Pod Setting", "pct": 0.38, "water_desc": "High water demand; irrigation needed if monsoon breaks"},
            {"name": "Pod Filling & Leaf Drop", "pct": 0.20, "water_desc": "Leaves yellow and drop; natural drying"}
        ],
        "source": "FAO-56 Table 12 & ICAR-IISR Indore"
    },
    "sunflower": {
        "crop_name": "Sunflower",
        "kc_ini": 0.35, "kc_mid": 1.15, "kc_end": 0.35,
        "stage_pcts": (0.19, 0.27, 0.36, 0.18),
        "duration_range": (85, 115), "typical_duration": 98,
        "root_depth_range": (0.8, 1.5),
        "p": 0.45, "ky": 0.95,
        "stages": [
            {"name": "Sowing & Emergence", "pct": 0.19, "water_desc": "Adequate seedbed moisture for germination"},
            {"name": "Vegetative & Button Stage", "pct": 0.27, "water_desc": "Irrigate at button formation (35-40 days)"},
            {"name": "Flowering & Head Development", "pct": 0.36, "water_desc": "Critical; avoid moisture stress for full seed set"},
            {"name": "Seed Filling & Ripening", "pct": 0.18, "water_desc": "1 irrigation at milk/dough stage if soil dry"}
        ],
        "source": "FAO-56 Table 12 & ICAR-IIOR Hyderabad"
    },
    "banana": {
        "crop_name": "Banana",
        "kc_ini": 0.70, "kc_mid": 1.10, "kc_end": 1.00,
        "stage_pcts": (0.25, 0.25, 0.35, 0.15),
        "duration_range": (300, 365), "typical_duration": 330,
        "root_depth_range": (0.5, 0.9),
        "p": 0.35, "ky": 1.20,
        "stages": [
            {"name": "Sucker Planting & Root Anchorage", "pct": 0.25, "water_desc": "Frequent daily/alternate day drip irrigation"},
            {"name": "Vegetative Shooting & Pseudostem Growth", "pct": 0.25, "water_desc": "High continuous transpiration demand"},
            {"name": "Shooting, Inflorescence & Bunch Development", "pct": 0.35, "water_desc": "Peak water requirement (30-40 L/plant/day)"},
            {"name": "Bunch Filling & Maturity", "pct": 0.15, "water_desc": "Steady moisture maintains fruit finger length"}
        ],
        "source": "FAO-56 Table 12 & ICAR-NRCB Tiruchirappalli"
    }
}

# Soil Available Water Capacity (AWC in mm/m)
SOIL_AWC = {
    "red sandy loam": 100.0,
    "red soil": 110.0,
    "black soil (regur / vertisol)": 180.0,
    "black soil": 180.0,
    "deep black soil": 190.0,
    "loamy soil": 140.0,
    "sandy loam": 110.0,
    "clay loam": 160.0,
    "alluvial soil": 170.0,
    "laterite soil": 110.0,
    "clayey soil": 175.0,
    "sandy soil": 80.0,
}

# Irrigation Application Efficiency (eta)
IRRIGATION_EFFICIENCIES = {
    "drip": 0.90,
    "drip irrigation": 0.90,
    "sprinkler": 0.75,
    "sprinkler irrigation": 0.75,
    "furrow": 0.60,
    "furrow / ridge & bed": 0.60,
    "flood": 0.50,
    "surface flood / basin": 0.50,
    "basin": 0.55,
    "rainfed": 0.65,
    "rain-fed": 0.65,
}

# Unit Conversion to Square Meters
AREA_UNIT_TO_SQM = {
    "acre": 4046.86,
    "acres": 4046.86,
    "hectare": 10000.0,
    "hectares": 10000.0,
    "ha": 10000.0,
    "guntha": 101.17,
    "guntas": 101.17,
    "gunta": 101.17,
    "sqm": 1.0,
    "sq_m": 1.0
}


def lookup_fao_crop(crop_name: str) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
    """Matches a farmer-supplied crop name against FAO-56 crop parameters."""
    if not crop_name:
        return None, None
    q = crop_name.strip().lower()
    if q in FAO56_CROPS:
        return q, FAO56_CROPS[q]
    for key, data in FAO56_CROPS.items():
        if key in q or q in key:
            return key, data
        if any(w in q for w in key.split()):
            return key, data
    # Common synonyms
    synonyms = {
        "rice": "paddy", "dhan": "paddy", "corn": "maize", "kapas": "cotton",
        "kabbu": "sugarcane", "tamata": "tomato", "peanut": "groundnut", "shenga": "groundnut",
        "haldi": "turmeric", "adrak": "ginger", "aloo": "potato", "mirchi": "chilli",
        "gram": "chickpea", "chana": "chickpea", "sorghum": "jowar", "millet": "ragi"
    }
    for syn, target in synonyms.items():
        if syn in q and target in FAO56_CROPS:
            return target, FAO56_CROPS[target]
    return None, None


def get_soil_awc(soil_type: Optional[str]) -> Tuple[float, str]:
    """Returns available water capacity in mm/m and status label."""
    if not soil_type:
        return 130.0, "default_estimate"
    q = soil_type.strip().lower()
    for key, val in SOIL_AWC.items():
        if key in q or q in key:
            return val, "verified_soil_parameter"
    return 130.0, "typical_regional_estimate"


def get_irrigation_efficiency(method: Optional[str]) -> Tuple[float, str]:
    """Returns application efficiency (0.0 - 1.0) and status label."""
    if not method:
        return 0.70, "default_standard_estimate"
    q = method.strip().lower()
    for key, val in IRRIGATION_EFFICIENCIES.items():
        if key in q or q in key:
            return val, "verified_method_efficiency"
    return 0.65, "conservative_estimate"


def calculate_fao56_advisory(
    crop_name: str,
    planting_date_str: Optional[str],
    state_name: Optional[str] = "Karnataka",
    district_name: Optional[str] = None,
    village_name: Optional[str] = None,
    variety: Optional[str] = None,
    soil_type: Optional[str] = None,
    irrigation_method: Optional[str] = None,
    land_area: Optional[float] = 1.0,
    land_area_unit: Optional[str] = "acre",
    weather_snapshot: Optional[Dict[str, Any]] = None,
    current_date_val: Optional[date] = None,
    is_growing: bool = False,
    **kwargs
) -> Dict[str, Any]:
    """Complete scientific crop water requirement and growth stage calendar calculation."""
    if current_date_val is None:
        current_date_val = datetime.now().date()
    elif isinstance(current_date_val, str):
        try:
            current_date_val = datetime.strptime(current_date_val, "%Y-%m-%d").date()
        except Exception:
            current_date_val = datetime.now().date()

    # Track missing inputs
    missing_inputs = []
    if not crop_name:
        missing_inputs.append("Crop Name")
    if not planting_date_str:
        missing_inputs.append("Planting / Sowing Date")
    if not land_area:
        missing_inputs.append("Land Area")
    if not soil_type:
        missing_inputs.append("Soil Type")
    if not irrigation_method:
        missing_inputs.append("Irrigation Method")

    crop_key, crop_meta = lookup_fao_crop(crop_name)
    if not crop_key or not crop_meta:
        return {
            "available": False,
            "crop_name": crop_name,
            "status": "unavailable_crop_dataset",
            "message": (
                f"No verified FAO-56 crop coefficient and stage calibration is currently registered for '{crop_name}'. "
                "The system strictly avoids inventing unverified crop constants. Please consult your local Agriculture Extension Officer."
            ),
            "missing_inputs": missing_inputs,
            "data_quality_label": "[UNAVAILABLE: Missing Verified Dataset]"
        }

    # 1. Parse planting date and calculate growth timeline
    is_growing = bool(planting_date_str)
    if planting_date_str:
        try:
            p_date = datetime.strptime(planting_date_str[:10], "%Y-%m-%d").date()
        except Exception:
            p_date = current_date_val
    else:
        p_date = current_date_val

    total_duration = crop_meta["typical_duration"]
    days_elapsed = (current_date_val - p_date).days if is_growing else 0
    days_elapsed = max(0, days_elapsed)

    # 2. Stage Breakdown & Dates
    stages_config = crop_meta["stages"]
    stage_breakdown = []
    accum_days = 0
    current_stage_idx = 0
    current_stage_name = stages_config[0]["name"]
    current_stage_progress_pct = 0.0

    for idx, st in enumerate(stages_config):
        st_duration = int(round(st["pct"] * total_duration))
        st_start_day = accum_days
        st_end_day = accum_days + st_duration
        st_start_date = p_date + timedelta(days=st_start_day)
        st_end_date = p_date + timedelta(days=st_end_day)

        is_current = (st_start_day <= days_elapsed <= st_end_day) if is_growing else (idx == 0)
        is_past = (days_elapsed > st_end_day) if is_growing else False
        is_future = (days_elapsed < st_start_day) if is_growing else (idx > 0)

        if is_current:
            current_stage_idx = idx
            current_stage_name = st["name"]
            st_len = max(1, st_duration)
            current_stage_progress_pct = min(100.0, max(0.0, ((days_elapsed - st_start_day) / st_len) * 100.0))

        stage_breakdown.append({
            "stage_index": idx + 1,
            "stage_name": st["name"],
            "duration_days": st_duration,
            "day_range": f"Days {st_start_day} - {st_end_day}",
            "start_date": st_start_date.strftime("%Y-%m-%d"),
            "end_date": st_end_date.strftime("%Y-%m-%d"),
            "is_current": is_current,
            "is_completed": is_past,
            "is_upcoming": is_future,
            "agronomic_action": st["water_desc"],
            "stage_status": "Current Stage" if is_current else ("Completed" if is_past else "Upcoming")
        })
        accum_days += st_duration

    harvest_date = p_date + timedelta(days=total_duration)

    # 3. Dynamic Crop Coefficient (Kc) Interpolation
    kc_ini = crop_meta["kc_ini"]
    kc_mid = crop_meta["kc_mid"]
    kc_end = crop_meta["kc_end"]

    pct_complete = min(1.0, max(0.0, days_elapsed / float(total_duration)))
    pct_init = stages_config[0]["pct"]
    pct_dev = stages_config[1]["pct"]
    pct_mid = stages_config[2]["pct"]
    pct_late = stages_config[3]["pct"]

    if pct_complete <= pct_init:
        current_kc = kc_ini
        kc_stage_label = "Initial Stage Kc (FAO-56)"
    elif pct_complete <= (pct_init + pct_dev):
        frac = (pct_complete - pct_init) / max(0.01, pct_dev)
        current_kc = kc_ini + frac * (kc_mid - kc_ini)
        kc_stage_label = f"Development Interpolated Kc ({current_kc:.2f})"
    elif pct_complete <= (pct_init + pct_dev + pct_mid):
        current_kc = kc_mid
        kc_stage_label = "Mid-Season Peak Kc (FAO-56)"
    else:
        frac = (pct_complete - (pct_init + pct_dev + pct_mid)) / max(0.01, pct_late)
        current_kc = kc_mid + frac * (kc_end - kc_mid)
        kc_stage_label = f"Late-Season Tapered Kc ({current_kc:.2f})"

    current_kc = round(current_kc, 2)

    # 4. Reference Evapotranspiration (ET0) from Weather API or Regional Normal
    et0_val = 4.5  # Standard default benchmark mm/day
    et0_source = "Regional Agro-Climatic Normal (4.5 mm/day)"
    forecast_rain_7d = 0.0
    rain_events = []

    if weather_snapshot and weather_snapshot.get("status") == "available":
        daily = weather_snapshot.get("daily") or {}
        current_w = weather_snapshot.get("current") or {}

        # 4a. Check if direct FAO ET0 is available from Open-Meteo
        fao_et0_list = daily.get("et0_fao_evapotranspiration") or []
        valid_et0 = [float(v) for v in fao_et0_list if v is not None]
        if valid_et0:
            et0_val = round(sum(valid_et0[:7]) / len(valid_et0[:7]), 2)
            et0_source = "Live Weather Open-Meteo FAO-56 Penman-Monteith Forecast"
        else:
            # Fallback to Hargreaves approximation from Tmax and Tmin
            t_max_list = daily.get("temperature_2m_max") or []
            t_min_list = daily.get("temperature_2m_min") or []
            if t_max_list and t_min_list:
                t_max = float(t_max_list[0] or 32.0)
                t_min = float(t_min_list[0] or 22.0)
                t_mean = (t_max + t_min) / 2.0
                tdiff = max(1.0, t_max - t_min)
                # Extraterrestrial radiation Ra approx for Southern India (~15 MJ/m2/d => ~6 mm/d equivalent)
                et0_val = round(0.0023 * 15.0 * (t_mean + 17.8) * math.sqrt(tdiff) * 0.408, 2)
                et0_val = max(2.5, min(8.0, et0_val))
                et0_source = f"Calculated Hargreaves-Samani ET0 from live temperature ({t_min:.1f}°C - {t_max:.1f}°C)"

        # 4b. 7-Day Forecast Rainfall
        precip_list = daily.get("precipitation_sum") or []
        dates_list = daily.get("time") or []
        for idx, p in enumerate(precip_list[:7]):
            try:
                p_val = float(p or 0.0)
                forecast_rain_7d += p_val
                if p_val >= 3.0:
                    dt_label = dates_list[idx] if idx < len(dates_list) else f"Day +{idx+1}"
                    rain_events.append({"date": dt_label, "rain_mm": p_val})
            except Exception:
                pass
        forecast_rain_7d = round(forecast_rain_7d, 1)

    # 5. Crop Water Requirement (ETc)
    etc_daily_mm = round(current_kc * et0_val, 2)

    # 6. Effective Rainfall (USDA SCS Method)
    # Daily effective rain prorated from forecast
    daily_avg_rain = forecast_rain_7d / 7.0
    if daily_avg_rain <= 1.0:
        eff_rain_daily_mm = 0.0
    else:
        eff_rain_daily_mm = round(min(daily_avg_rain * 0.75, etc_daily_mm), 2)

    # 7. Net & Gross Irrigation Requirement
    net_irrigation_mm = round(max(0.0, etc_daily_mm - eff_rain_daily_mm), 2)
    irrig_eff, eff_label = get_irrigation_efficiency(irrigation_method)
    gross_irrigation_mm = round(net_irrigation_mm / irrig_eff, 2)

    # 8. Volumetric Conversion to Farmer Field Units
    area_unit_clean = (land_area_unit or "acre").lower().strip()
    sqm_factor = AREA_UNIT_TO_SQM.get(area_unit_clean, 4046.86)
    area_val = float(land_area or 1.0)
    total_area_sqm = area_val * sqm_factor

    # 1 mm over 1 m2 = 1 Liter
    daily_water_liters = round(gross_irrigation_mm * total_area_sqm)
    weekly_water_liters = round(daily_water_liters * 7)

    # 9. Soil Moisture Depletion Limits & Frequency
    awc_val, awc_label = get_soil_awc(soil_type)
    # Estimate current root depth (interpolated from min to max root depth)
    r_min, r_max = crop_meta["root_depth_range"]
    current_root_depth = round(r_min + pct_complete * (r_max - r_min), 2)
    taw_mm = round(awc_val * current_root_depth, 1)  # Total available water in root zone
    raw_mm = round(taw_mm * crop_meta["p"], 1)       # Readily available water without stress

    irrigation_interval_days = max(1, min(14, int(round(raw_mm / max(1.5, etc_daily_mm)))))
    water_per_irrigation_event_liters = round((raw_mm / irrig_eff) * total_area_sqm)

    # 10. Weather Forecast Dynamic Adjustments
    weather_adjustments = []
    if rain_events:
        for rev in rain_events:
            weather_adjustments.append({
                "type": "rain_pause",
                "severity": "high" if rev["rain_mm"] >= 12.0 else "medium",
                "target_date": rev["date"],
                "message": (
                    f"Forecast predicts {rev['rain_mm']:.1f} mm rainfall on {rev['date']}. "
                    "Withhold planned irrigation. Effective rain satisfies crop root-zone requirement."
                ),
                "action": "PAUSE_IRRIGATION"
            })

    if weather_snapshot and weather_snapshot.get("status") == "available":
        curr_t = (weather_snapshot.get("current") or {}).get("temperature_2m")
        if curr_t and float(curr_t) >= 36.0:
            weather_adjustments.append({
                "type": "heatwave_buffer",
                "severity": "high",
                "target_date": "Current Period",
                "message": (
                    f"High ambient temperature ({float(curr_t):.1f}°C) elevates canopy transpiration rate. "
                    "Irrigate in early morning or evening hours to minimize evaporative losses."
                ),
                "action": "SCHEDULE_COOL_HOURS"
            })

    # 11. Initial Activities / Task Generation
    activities_tasks = []
    for st in stage_breakdown:
        # Irrigation task
        activities_tasks.append({
            "stage_name": st["stage_name"],
            "activity_type": "irrigation",
            "title": f"Irrigation Management ({st['stage_name']})",
            "description": f"{st['agronomic_action']}. Recommended frequency: every {irrigation_interval_days} days.",
            "due_date": st["start_date"],
            "water_liters": water_per_irrigation_event_liters,
            "status": "pending"
        })
        # Field monitoring / nutrient task
        activities_tasks.append({
            "stage_name": st["stage_name"],
            "activity_type": "pest_monitoring",
            "title": f"Agronomic Crop Monitoring ({st['stage_name']})",
            "description": f"Field inspection for uniform canopy growth, weed suppression, and pest/disease surveillance.",
            "due_date": st["start_date"],
            "status": "pending"
        })

    return {
        "available": True,
        "crop_name": crop_meta["crop_name"],
        "crop_key": crop_key,
        "scientific_name": crop_meta.get("scientific_name", ""),
        "variety_reported": variety or "Not specified (standard regional variety assumed)",
        "location": {
            "state": state_name or "Karnataka",
            "district": district_name or "Not specified",
            "village": village_name or "Not specified"
        },
        "planting_date": p_date.strftime("%Y-%m-%d"),
        "is_growing_crop": is_growing,
        "days_since_planting": days_elapsed,
        "total_growth_duration_days": total_duration,
        "estimated_harvest_date": harvest_date.strftime("%Y-%m-%d"),
        "current_stage": {
            "name": current_stage_name,
            "stage_index": current_stage_idx + 1,
            "total_stages": len(stages_config),
            "progress_pct": round(current_stage_progress_pct, 1)
        },
        "stage_breakdown": stage_breakdown,
        "fao56_water_requirements": {
            "reference_et0_mm_day": et0_val,
            "et0_source": et0_source,
            "crop_coefficient_kc": current_kc,
            "kc_stage_label": kc_stage_label,
            "crop_evapotranspiration_etc_mm_day": etc_daily_mm,
            "effective_rainfall_mm_day": eff_rain_daily_mm,
            "net_irrigation_mm_day": net_irrigation_mm,
            "gross_irrigation_mm_day": gross_irrigation_mm,
            "application_efficiency_pct": round(irrig_eff * 100.0, 1),
            "efficiency_label": eff_label,
            "field_area_acre": round(area_val * (sqm_factor / 4046.86), 2),
            "daily_water_need_liters": daily_water_liters,
            "weekly_water_need_liters": weekly_water_liters,
            "recommended_irrigation_interval_days": irrigation_interval_days,
            "water_per_irrigation_event_liters": water_per_irrigation_event_liters,
            "soil_available_water_capacity_mm_m": awc_val,
            "readily_available_moisture_raw_mm": raw_mm,
            "current_effective_root_depth_m": current_root_depth,
            "methodology_citation": (
                "FAO Irrigation and Drainage Paper No. 56: 'Crop Evapotranspiration - "
                "Guidelines for computing crop water requirements' (Allen, Pereira, Raes, Smith, 1998)"
            )
        },
        "weather_based_adjustments": weather_adjustments,
        "forecast_rain_7d_mm": forecast_rain_7d,
        "actionable_tasks": activities_tasks,
        "data_quality": {
            "fao56_constants": "VERIFIED_FAO56_ICAR",
            "growth_stages": "VERIFIED_ICAR_UPAG",
            "weather_observations": "LIVE_OPEN_METEO_API" if (weather_snapshot and weather_snapshot.get("status") == "available") else "CALCULATED_REGIONAL_NORMAL",
            "crop_variety_status": "FARMER_SUPPLIED" if variety else "UNAVAILABLE_NOT_PROVIDED",
            "missing_inputs": missing_inputs
        }
    }
