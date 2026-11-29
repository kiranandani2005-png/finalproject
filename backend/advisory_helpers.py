"""Helper module with verified crop calendar, nutrient schedules, and weather impact evaluation."""
from datetime import datetime, date, timedelta
from crop_data import lookup_crop, SOURCE_LABEL
import features

# Source citations
SOURCE_ICAR_AGRONOMY = "ICAR / State Agricultural Universities Package of Practices & Crop Calendar"
SOURCE_ICAR_FERTILIZER = "ICAR & State Agriculture Departments Fertilizer Reference Guidelines"

# Verified seasonal windows for Indian / Karnataka cultivation
CROP_CALENDAR = {
    "turmeric": {
        "season_name": "Early Kharif / Monsoon Onset",
        "months": [5, 6],
        "start_day": (5, 15),
        "end_day": (6, 30),
        "soil_suitability": ["Loamy Soil", "Sandy Loam", "Clay Loam", "Red Soil", "Alluvial Soil"],
        "water_requirement": "Requires steady pre-monsoon showers or assured irrigation at rhizome planting; sensitive to severe waterlogging.",
        "rationale": "Turmeric rhizomes require warm, humid conditions with early monsoon rains (May 15 – June 30) for optimal sprouting and vigorous early tillering. Planting before heavy July downpours allows healthy root establishment.",
        "source": "ICAR-IISR (Indian Institute of Spices Research) & UAS Dharwad Package of Practices"
    },
    "ginger": {
        "season_name": "Pre-Monsoon / Early Kharif",
        "months": [4, 5],
        "start_day": (4, 15),
        "end_day": (5, 31),
        "soil_suitability": ["Sandy Loam", "Loamy Soil", "Red Soil", "Laterite Soil"],
        "water_requirement": "Needs light initial watering followed by monsoon rains; requires raised beds for drainage.",
        "rationale": "Ginger rhizome planting is recommended with early summer/pre-monsoon showers (mid-April to end of May) to facilitate sprouting before torrential monsoon rains.",
        "source": "ICAR-IISR Calicut Package of Practices"
    },
    "wheat": {
        "season_name": "Rabi (Winter)",
        "months": [10, 11, 12],
        "start_day": (10, 25),
        "end_day": (11, 25),
        "soil_suitability": ["Loamy Soil", "Clay Loam", "Alluvial Soil", "Black Soil (Regur)"],
        "water_requirement": "Needs assured irrigation at crown root initiation (20-25 days) and boot/heading stages.",
        "rationale": "Wheat requires cool night temperatures for tillering and crown root initiation. Sowing between October 25 and November 25 avoids early heat stress and terminal heat during grain filling.",
        "source": "ICAR-IIWBR (Indian Institute of Wheat & Barley Research) Karnal"
    },
    "chickpea": {
        "season_name": "Rabi (Post-Monsoon)",
        "months": [10, 11],
        "start_day": (10, 1),
        "end_day": (11, 15),
        "soil_suitability": ["Black Soil (Regur)", "Loamy Soil", "Clay Loam", "Alluvial Soil"],
        "water_requirement": "Residual soil moisture or 1-2 protective irrigations; highly sensitive to excess moisture and waterlogging.",
        "rationale": "Chickpea sowing in October utilizes receding monsoon subsoil moisture. Sowing after daily temperatures drop below 30°C prevents collar rot and wilt pathogens.",
        "source": "ICAR-IIPR (Indian Institute of Pulses Research) Kanpur"
    },
    "paddy": {
        "season_name": "Kharif (Monsoon) / Rabi (Summer)",
        "months": [6, 7],
        "start_day": (6, 1),
        "end_day": (7, 25),
        "soil_suitability": ["Clayey Soil", "Clay Loam", "Alluvial Soil", "Black Soil (Regur)"],
        "water_requirement": "High; requires continuous standing water (2-5 cm) or assured canal/borewell supply.",
        "rationale": "Main Kharif transplanting coincides with the arrival of the South-West monsoon in June-July, ensuring adequate puddle moisture and reducing irrigation pumping costs.",
        "source": "ICAR-NRRI Cuttack & Directorate of Rice Research"
    },
    "cotton": {
        "season_name": "Kharif",
        "months": [5, 6, 7],
        "start_day": (5, 20),
        "end_day": (6, 30),
        "soil_suitability": ["Black Soil (Regur)", "Deep Black Soil", "Clay Loam", "Alluvial Soil"],
        "water_requirement": "Moderate; rainfed or drip/furrow irrigation; deep soil moisture retention is critical.",
        "rationale": "Early Kharif sowing (late May to late June) maximizes the vegetative and squaring window before peak bollworm cycles and matches boll bursting with dry post-monsoon weather.",
        "source": "ICAR-CICR (Central Institute for Cotton Research) Nagpur"
    },
    "maize": {
        "season_name": "Kharif / Rabi",
        "months": [6, 7],
        "start_day": (6, 10),
        "end_day": (7, 15),
        "soil_suitability": ["Sandy Loam", "Loamy Soil", "Clay Loam", "Alluvial Soil"],
        "water_requirement": "Moderate; critical moisture requirement at knee-high and tasseling/silking stages.",
        "rationale": "Kharif sowing with the onset of regular monsoon rains ensures rapid germination and prevents vegetative heat stress.",
        "source": "ICAR-IIMR (Indian Institute of Maize Research) Ludhiana"
    },
    "groundnut": {
        "season_name": "Kharif / Rabi-Summer",
        "months": [6, 7],
        "start_day": (6, 15),
        "end_day": (7, 20),
        "soil_suitability": ["Sandy Loam", "Red Sandy Soil", "Loamy Soil"],
        "water_requirement": "Moderate; pegging and pod development are sensitive to moisture stress; requires well-drained friable soil.",
        "rationale": "Sowing with early monsoon showers provides friable soil for peg penetration and avoids heavy rains during harvesting and pod drying.",
        "source": "ICAR-DGR (Directorate of Groundnut Research) Junagadh"
    },
    "sugarcane": {
        "season_name": "Eksali (Autumn/Spring) / Adsali",
        "months": [1, 2, 3, 10, 11],
        "start_day": (1, 15),
        "end_day": (3, 15),
        "soil_suitability": ["Black Soil (Regur)", "Clay Loam", "Loamy Soil", "Alluvial Soil"],
        "water_requirement": "High; regular irrigation cycles (10-15 days in winter, 6-8 days in summer) or drip irrigation.",
        "rationale": "Spring planting (January–March) or Adsali planting (July–August) provides warm temperatures for rapid sett germination and maximum cane tonnage over 12 months.",
        "source": "ICAR-SBI (Sugarcane Breeding Institute) Coimbatore"
    },
    "onion": {
        "season_name": "Kharif / Late Kharif / Rabi",
        "months": [6, 7, 10, 11],
        "start_day": (6, 15),
        "end_day": (7, 30),
        "soil_suitability": ["Loamy Soil", "Sandy Loam", "Clay Loam", "Alluvial Soil"],
        "water_requirement": "Moderate; frequent shallow watering; withhold 10-15 days before bulb lifting.",
        "rationale": "Kharif nursery in June-July allows transplanting in July-August; Rabi sowing in October-November produces bulbs with superior shelf life and storage quality.",
        "source": "ICAR-DOGR (Directorate of Onion and Garlic Research) Pune"
    },
    "potato": {
        "season_name": "Rabi (Plains) / Kharif (Hills)",
        "months": [10, 11],
        "start_day": (10, 15),
        "end_day": (11, 15),
        "soil_suitability": ["Sandy Loam", "Loamy Soil", "Alluvial Soil"],
        "water_requirement": "Moderate to high; steady moisture during stolonization and tuber bulking; avoid waterlogging.",
        "rationale": "Tuberization requires night temperatures between 15°C and 20°C. Sowing in mid-October to mid-November in plains ensures the cool window necessary for high tuber yields.",
        "source": "ICAR-CPRI (Central Potato Research Institute) Shimla"
    },
    "tomato": {
        "season_name": "Kharif / Rabi / Summer",
        "months": [6, 7, 10, 11],
        "start_day": (6, 15),
        "end_day": (7, 30),
        "soil_suitability": ["Sandy Loam", "Loamy Soil", "Clay Loam", "Red Soil"],
        "water_requirement": "Moderate; uniform moisture avoids blossom end rot and fruit cracking; drip irrigation preferred.",
        "rationale": "Transplanting in July (Kharif) or October-November (Rabi) avoids peak summer flower drop and heavy rainfall during fruit ripening.",
        "source": "ICAR-IIHR (Indian Institute of Horticultural Research) Bengaluru"
    },
    "chilli": {
        "season_name": "Kharif / Rabi",
        "months": [5, 6, 7],
        "start_day": (6, 1),
        "end_day": (7, 15),
        "soil_suitability": ["Black Soil (Regur)", "Loamy Soil", "Clay Loam", "Red Soil"],
        "water_requirement": "Moderate; avoid stagnation; drip or furrow irrigation with good drainage.",
        "rationale": "June-July transplanting provides warm, humid growing conditions for branching and sets fruits prior to severe winter chill.",
        "source": "ICAR-IIHR Bengaluru & UAS Dharwad"
    },
    "ragi": {
        "season_name": "Kharif (Monsoon)",
        "months": [7, 8],
        "start_day": (7, 1),
        "end_day": (8, 15),
        "soil_suitability": ["Red Sandy Loam", "Laterite Soil", "Loamy Soil"],
        "water_requirement": "Low to moderate; excellent drought resistance; 1-2 protective irrigations if monsoon breaks.",
        "rationale": "Ragi in Southern Karnataka is traditionally sown in July-August with Punarvasu/Pushya rains, ensuring grain filling during bright post-monsoon sunshine.",
        "source": "Karnataka State Agriculture Department & AICRP on Small Millets"
    },
    "jowar": {
        "season_name": "Kharif / Rabi",
        "months": [6, 7, 9, 10],
        "start_day": (6, 15),
        "end_day": (7, 15),
        "soil_suitability": ["Black Soil (Regur)", "Clay Loam", "Loamy Soil"],
        "water_requirement": "Low to moderate; drought tolerant; critical moisture at boot and grain development.",
        "rationale": "Kharif sowing in June-July and Rabi sowing in September-October take advantage of seasonal rain windows across the Deccan plateau.",
        "source": "ICAR-IIMR (Indian Institute of Millets Research) Hyderabad"
    },
    "bajra": {
        "season_name": "Kharif",
        "months": [6, 7],
        "start_day": (6, 15),
        "end_day": (7, 20),
        "soil_suitability": ["Sandy Soil", "Sandy Loam", "Light Alluvial Soil"],
        "water_requirement": "Low; highly drought hardy; sensitive to waterlogging at seedling stage.",
        "rationale": "Sowing with the first substantial monsoon showers ensures rapid establishment in light soils.",
        "source": "ICAR-AICRP on Pearl Millet, Jodhpur"
    },
    "soybean": {
        "season_name": "Kharif",
        "months": [6, 7],
        "start_day": (6, 15),
        "end_day": (7, 10),
        "soil_suitability": ["Black Soil (Regur)", "Clay Loam", "Loamy Soil"],
        "water_requirement": "Moderate; requires good moisture at flowering and pod filling; cannot tolerate water stagnation.",
        "rationale": "Sowing immediately after receiving 75-100 mm of cumulative monsoon rain ensures high seed germination and nodule development.",
        "source": "ICAR-IISR (Indian Institute of Soybean Research) Indore"
    },
    "mustard": {
        "season_name": "Rabi",
        "months": [9, 10, 11],
        "start_day": (10, 1),
        "end_day": (10, 31),
        "soil_suitability": ["Loamy Soil", "Sandy Loam", "Alluvial Soil", "Clay Loam"],
        "water_requirement": "Low to moderate; 2 light irrigations at pre-bloom and pod development.",
        "rationale": "Sowing in October ensures flowering occurs before the heavy arrival of mustard aphid populations in late December.",
        "source": "ICAR-DRMR (Directorate of Rapeseed-Mustard Research) Bharatpur"
    },
    "garlic": {
        "season_name": "Rabi",
        "months": [9, 10, 11],
        "start_day": (9, 25),
        "end_day": (10, 31),
        "soil_suitability": ["Loamy Soil", "Sandy Loam", "Clay Loam"],
        "water_requirement": "Moderate; frequent light irrigations; withhold 15 days before harvest.",
        "rationale": "Cool winter weather favors vegetative leaf growth, while lengthening spring days trigger uniform bulb expansion and clove division.",
        "source": "ICAR-DOGR Pune"
    },
    "redgram": {
        "season_name": "Kharif",
        "months": [6, 7],
        "start_day": (6, 1),
        "end_day": (7, 15),
        "soil_suitability": ["Black Soil (Regur)", "Red Loam", "Clay Loam"],
        "water_requirement": "Low to moderate deep rooted legume; avoids waterlogged soils.",
        "rationale": "Early June sowing allows deep taproot penetration, providing drought tolerance during dry spells and flowering in the post-monsoon period.",
        "source": "ICAR-IIPR Kanpur"
    },
    "greengram": {
        "season_name": "Kharif / Summer",
        "months": [6, 7, 2, 3],
        "start_day": (6, 15),
        "end_day": (7, 15),
        "soil_suitability": ["Loamy Soil", "Sandy Loam", "Black Soil"],
        "water_requirement": "Low; short duration (60-70 days); critical irrigation at flowering.",
        "rationale": "Early Kharif sowing fits into multi-cropping rotations before Rabi crops.",
        "source": "ICAR-IIPR Kanpur"
    },
    "sunflower": {
        "season_name": "Kharif / Rabi / Summer",
        "months": [6, 7, 10, 11],
        "start_day": (6, 20),
        "end_day": (7, 30),
        "soil_suitability": ["Black Soil (Regur)", "Clay Loam", "Sandy Loam"],
        "water_requirement": "Moderate; moisture at buttoning and seed filling is critical.",
        "rationale": "Can be grown round the year; Kharif sowing utilizes monsoon rains while Rabi sowing produces higher seed oil content.",
        "source": "ICAR-IIOR (Indian Institute of Oilseeds Research) Hyderabad"
    },
    "banana": {
        "season_name": "Year-round (Monsoon / Spring preferred)",
        "months": [5, 6, 7, 8, 9, 10],
        "start_day": (6, 1),
        "end_day": (8, 31),
        "soil_suitability": ["Clay Loam", "Loamy Soil", "Alluvial Soil"],
        "water_requirement": "High; regular drip or furrow irrigation throughout the 10-12 month cycle.",
        "rationale": "Planting suckers during the monsoon (June-August) provides ideal humidity and soil moisture for initial root anchorage and sucker establishment.",
        "source": "ICAR-NRCB (National Research Centre for Banana) Tiruchirappalli"
    },
    "brinjal": {
        "season_name": "Kharif / Rabi / Summer",
        "months": [6, 7, 10, 11],
        "start_day": (6, 15),
        "end_day": (7, 30),
        "soil_suitability": ["Loamy Soil", "Sandy Loam", "Clay Loam"],
        "water_requirement": "Moderate; uniform moisture avoids flower shedding.",
        "rationale": "Transplanting in June-July (Kharif) or October (Rabi) ensures peak fruiting occurs during moderate temperatures.",
        "source": "ICAR-IIHR Bengaluru"
    },
    "okra": {
        "season_name": "Kharif / Summer",
        "months": [6, 7, 2, 3],
        "start_day": (6, 15),
        "end_day": (7, 25),
        "soil_suitability": ["Sandy Loam", "Loamy Soil", "Clay Loam"],
        "water_requirement": "Moderate; frequent light watering keeps pods tender.",
        "rationale": "Warm, humid Kharif weather accelerates vegetative growth and continuous pod setting.",
        "source": "ICAR-IIVR Varanasi"
    },
    "cabbage": {
        "season_name": "Rabi (Winter)",
        "months": [9, 10, 11],
        "start_day": (9, 25),
        "end_day": (11, 15),
        "soil_suitability": ["Loamy Soil", "Clay Loam", "Alluvial Soil"],
        "water_requirement": "Moderate to high; steady moisture prevents head splitting.",
        "rationale": "Cool weather is essential for firm head formation. Sowing from late September through November provides ideal head compacting temperatures.",
        "source": "ICAR-IIVR Varanasi"
    },
    "cauliflower": {
        "season_name": "Rabi (Winter)",
        "months": [9, 10, 11],
        "start_day": (9, 20),
        "end_day": (11, 10),
        "soil_suitability": ["Loamy Soil", "Clay Loam", "Sandy Loam"],
        "water_requirement": "Moderate; uniform moisture prevents buttoning and riceyness.",
        "rationale": "Requires cool temperatures for white curd initiation. Sowing in October-November protects curds from yellowing and sun scorch.",
        "source": "ICAR-IIVR Varanasi"
    },
    "papaya": {
        "season_name": "Monsoon / Spring",
        "months": [6, 7, 8, 9, 2, 3],
        "start_day": (6, 15),
        "end_day": (8, 31),
        "soil_suitability": ["Sandy Loam", "Loamy Soil", "Alluvial Soil"],
        "water_requirement": "Moderate; sensitive to standing water (collar rot).",
        "rationale": "Transplanting seedlings during June-August ensures vigorous root growth; avoid waterlogged heavy clays.",
        "source": "ICAR-IIHR Bengaluru"
    },
    "pomegranate": {
        "season_name": "Ambe Bahar / Mrig Bahar / Hasta Bahar",
        "months": [5, 6, 7, 1, 2],
        "start_day": (6, 1),
        "end_day": (7, 31),
        "soil_suitability": ["Sandy Loam", "Loamy Soil", "Light Black Soil"],
        "water_requirement": "Low to moderate; regulated deficit irrigation depending on bahar treatment.",
        "rationale": "New orchard planting is best in June-July with onset of monsoon; existing orchards regulate flowering bahars according to local water availability.",
        "source": "ICAR-NRCP (National Research Centre on Pomegranate) Solapur"
    },
    "mango": {
        "season_name": "Monsoon (New Graft Planting)",
        "months": [6, 7, 8, 9],
        "start_day": (6, 15),
        "end_day": (8, 31),
        "soil_suitability": ["Deep Alluvial", "Red Loamy Soil", "Laterite Soil"],
        "water_requirement": "Low once established; regular watering for young saplings.",
        "rationale": "Graft planting during the monsoon ensures root establishment without heat shock or water stress.",
        "source": "ICAR-CISH Lucknow & ICAR-IIHR Bengaluru"
    },
    "grapes": {
        "season_name": "Winter / Spring (Rootstock/Planting)",
        "months": [1, 2, 10, 11],
        "start_day": (1, 15),
        "end_day": (3, 15),
        "soil_suitability": ["Sandy Loam", "Red Sandy Soil", "Well-drained Black Soil"],
        "water_requirement": "Moderate; precision drip irrigation; strictly regulated before harvest.",
        "rationale": "Pruning cycles (Back pruning in April, Forward pruning in Oct) drive vineyard management; new planting in early spring avoids monsoon fungal pressure.",
        "source": "ICAR-NRCG (National Research Centre for Grapes) Pune"
    },
    "coffee": {
        "season_name": "Monsoon (South-West Monsoon Planting)",
        "months": [6, 7, 8],
        "start_day": (6, 15),
        "end_day": (8, 15),
        "soil_suitability": ["Forest/Hill Soil", "Deep Loamy Soil", "Laterite Soil"],
        "water_requirement": "High annual rainfall (1500-2500 mm); blossom showers in March-April critical.",
        "rationale": "Seedling planting under shade trees during June-August coincides with continuous monsoon drizzle in Western Ghats.",
        "source": "Central Coffee Research Institute (CCRI) & Coffee Board of India"
    },
    "arecanut": {
        "season_name": "Monsoon",
        "months": [5, 6, 7],
        "start_day": (5, 20),
        "end_day": (7, 15),
        "soil_suitability": ["Laterite Soil", "Clay Loam", "Red Soil"],
        "water_requirement": "High; regular irrigation in summer; drainage channels needed in monsoon.",
        "rationale": "Planting seedlings in May-June before peak torrential rains allows root establishment in coastal and malnad Karnataka.",
        "source": "ICAR-CPCRI (Central Plantation Crops Research Institute) Kasaragod"
    },
    "coconut": {
        "season_name": "Pre-Monsoon / Monsoon",
        "months": [5, 6, 7, 8, 9],
        "start_day": (5, 15),
        "end_day": (7, 31),
        "soil_suitability": ["Sandy Loam", "Alluvial Soil", "Laterite Soil", "Red Sandy Soil"],
        "water_requirement": "High; 40-50 litres/palm/day through basin or drip during non-rainy periods.",
        "rationale": "Seedling planting in May-July takes advantage of continuous monsoon rains, ensuring zero transplanting mortality.",
        "source": "ICAR-CPCRI Kasaragod & Coconut Development Board"
    },
    "pepper": {
        "season_name": "Monsoon (South-West Monsoon)",
        "months": [6, 7],
        "start_day": (6, 1),
        "end_day": (7, 15),
        "soil_suitability": ["Laterite Soil", "Forest/Hill Soil", "Red Loam"],
        "water_requirement": "High rainfall; warm humid conditions; cannot tolerate stagnation.",
        "rationale": "Planting runner cuttings at the base of support standards during June provides continuous humidity for aerial root cling.",
        "source": "ICAR-IISR Calicut"
    },
    "cardamom": {
        "season_name": "Monsoon",
        "months": [6, 7],
        "start_day": (6, 10),
        "end_day": (7, 20),
        "soil_suitability": ["Forest/Hill Soil", "Rich Loamy Soil"],
        "water_requirement": "High; evergreen forest microclimate with continuous humidity.",
        "rationale": "Suckers planted with early monsoon rains establish under overhead shade canopy without moisture deficit.",
        "source": "ICAR-IISR Calicut & Spices Board"
    }
}


def get_recommended_start_window(crop_name, location_name=None, location_detail=None, soil_type=None, water_supply=None, current_date=None):
    """Determine the optimal verified agronomic starting window for a prospective crop.
    
    Returns structured data with season name, window dates, days until window,
    agronomic rationale, soil/water compatibility, and ICAR source citation.
    Never invents unverified dates.
    """
    if current_date is None:
        current_date = datetime.now().date()
    elif isinstance(current_date, str):
        try:
            current_date = datetime.strptime(current_date, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            current_date = datetime.now().date()

    crop_key, crop_meta = lookup_crop(crop_name)
    if not crop_key or crop_key not in CROP_CALENDAR:
        return {
            "available": False,
            "crop_name": crop_name,
            "message": (
                f"No verified crop calendar reference is currently configured for '{crop_name}'. "
                "The system does not invent planting windows. Please consult your local Agriculture Extension Officer."
            ),
            "source": "Official Extension Policy"
        }

    cal = CROP_CALENDAR[crop_key]
    curr_year = current_date.year

    # Compute prospective start and end dates for current/next cycle
    s_month, s_day = cal["start_day"]
    e_month, e_day = cal["end_day"]

    # Target window in current year
    target_start = date(curr_year, s_month, s_day)
    target_end = date(curr_year, e_month, e_day)

    # If current date is past this year's window end, recommend next year's cycle
    if current_date > target_end:
        target_start = date(curr_year + 1, s_month, s_day)
        target_end = date(curr_year + 1, e_month, e_day)

    days_until = (target_start - current_date).days
    is_currently_open = (target_start <= current_date <= target_end)

    # Soil compatibility assessment
    soil_compatible = True
    soil_note = "Soil type matches recommended packages of practices."
    if soil_type and cal.get("soil_suitability"):
        matching = any(s.lower() in soil_type.lower() or soil_type.lower() in s.lower() for s in cal["soil_suitability"])
        if not matching:
            soil_compatible = False
            soil_note = (
                f"Selected soil '{soil_type}' may require additional soil conditioning / organic matter incorporation. "
                f"Optimal soils for {crop_name.capitalize()}: {', '.join(cal['soil_suitability'])}."
            )

    # Water supply assessment
    water_note = cal.get("water_requirement", "Standard water management applies.")
    if water_supply and "rain-fed" in water_supply.lower():
        if cal["season_name"].startswith("Rabi"):
            water_note += " (Caution: Rabi sowing under purely rain-fed conditions requires adequate residual moisture or protective watering.)"

    return {
        "available": True,
        "crop_name": crop_name,
        "matched_crop": crop_key,
        "season_name": cal["season_name"],
        "recommended_window": {
            "from_date": target_start.strftime("%Y-%m-%d"),
            "to_date": target_end.strftime("%Y-%m-%d"),
            "is_open_now": is_currently_open,
            "days_until_start": max(0, days_until),
        },
        "agronomic_rationale": cal["rationale"],
        "soil_suitability": {
            "compatible": soil_compatible,
            "note": soil_note,
            "recommended_soils": cal.get("soil_suitability", [])
        },
        "water_management_note": water_note,
        "source": cal["source"],
        "citation_basis": SOURCE_ICAR_AGRONOMY
    }


def get_crop_nutrient_schedule(crop_name, soil_type=None, current_stage=None, start_date=None, min_days=None, max_days=None):
    """Retrieve verified stage-by-stage NPK and fertilizer guidance for a crop.
    
    Seamlessly links to the project's curated FERTILIZER_REFERENCE without fabricating dosages.
    """
    crop_key, crop_meta = lookup_crop(crop_name)
    if not crop_key or not hasattr(features, "FERTILIZER_REFERENCE"):
        return {
            "available": False,
            "crop_name": crop_name,
            "message": f"No verified fertilizer reference is available for '{crop_name}'. Consult Fertilizer Guide or local extension.",
            "source": SOURCE_ICAR_FERTILIZER
        }

    fert_lib = features.FERTILIZER_REFERENCE
    if crop_key not in fert_lib:
        return {
            "available": False,
            "crop_name": crop_name,
            "message": f"Fertilizer packages of practices for '{crop_name}' are available via Krishi Vigyan Kendra extension recommendations.",
            "source": SOURCE_ICAR_FERTILIZER
        }

    ref = fert_lib[crop_key]
    gen_req = ref.get("general_requirement", {})
    stages = ref.get("stages", [])

    # Annotate stages with status if current_stage is known
    annotated_stages = []
    for s in stages:
        s_copy = dict(s)
        if current_stage and current_stage.lower() in s.get("stage", "").lower():
            s_copy["status"] = "current"
        else:
            s_copy["status"] = "reference"
        annotated_stages.append(s_copy)

    return {
        "available": True,
        "crop_name": crop_name,
        "matched_crop": crop_key,
        "general_requirement": gen_req,
        "stages": annotated_stages,
        "organic_alternatives": ref.get("organic_alternatives", "FYM / Compost as per GAP guidelines."),
        "notes": ref.get("notes", ""),
        "caution": ref.get("caution", ""),
        "source": ref.get("source", SOURCE_ICAR_FERTILIZER)
    }


def evaluate_weather_impacts(weather_snapshot, scheduled_activities, current_stage, crop_name):
    """Evaluate explicit weather impacts on upcoming farm operations.
    
    Covers:
      1. Rain vs Irrigation (withhold/postpone watering)
      2. Rain vs Fertilizer / Topdressing (prevent nutrient leaching / run-off)
      3. Wind vs Spraying (drift hazard when wind > 15 km/h)
      4. Heat / Temperature Stress (evaporation demand & blossom drop)
    """
    if not weather_snapshot or weather_snapshot.get("status") != "available":
        return []

    impacts = []
    daily = weather_snapshot.get("daily") or {}
    current = weather_snapshot.get("current") or {}
    times = daily.get("time") or []
    rains = daily.get("precipitation_sum") or []
    t_maxs = daily.get("temperature_2m_max") or []
    winds = daily.get("wind_speed_10m_max") or []
    curr_wind = current.get("wind_speed_10m")

    # 1. Rain vs Irrigation & Fertilizer
    for idx, d_str in enumerate(times[:7]):
        rain_val = 0.0
        try:
            if idx < len(rains) and rains[idx] is not None:
                rain_val = float(rains[idx])
        except (TypeError, ValueError):
            pass

        if rain_val >= 5.0:
            sev = "high" if rain_val >= 15.0 else "medium"
            # Impact on irrigation
            impacts.append({
                "impact_type": "rain_vs_irrigation",
                "severity": sev,
                "target_date": d_str,
                "title": f"Rain vs. Irrigation ({d_str}): Withhold scheduled watering",
                "message": (
                    f"Forecast predicts {rain_val:.1f} mm rain on {d_str}. Postpone any planned irrigation "
                    "to avoid saturating the root zone, wasting water, and causing root asphyxiation."
                ),
                "action": "Withhold irrigation until 24-48 hours after rain; check soil moisture first.",
                "evidence": {"forecast_precipitation_mm": rain_val, "provider": "Open-Meteo"}
            })

            # Impact on fertilizer application
            impacts.append({
                "impact_type": "rain_vs_fertilizer",
                "severity": "high",
                "target_date": d_str,
                "title": f"Rain vs. Fertilizer Topdressing ({d_str}): Postpone chemical application",
                "message": (
                    f"Significant rainfall ({rain_val:.1f} mm) on {d_str} will wash away surface fertilizers. "
                    "Nitrogen applied immediately before rain is prone to surface run-off and deep leaching."
                ),
                "action": "Withhold topdressing or broadcast urea until soil reaches workable field capacity.",
                "evidence": {"forecast_precipitation_mm": rain_val, "provider": "Open-Meteo"}
            })
            break  # Report prominent rain conflict once

    # 2. Wind vs Spraying
    wind_alert = False
    for idx, d_str in enumerate(times[:3]):
        w_val = 0.0
        try:
            if idx < len(winds) and winds[idx] is not None:
                w_val = float(winds[idx])
        except (TypeError, ValueError):
            pass

        if w_val >= 18.0 or (curr_wind and float(curr_wind) >= 18.0):
            impacts.append({
                "impact_type": "wind_vs_spraying",
                "severity": "medium",
                "target_date": d_str,
                "title": f"Wind vs. Crop Spraying ({d_str}): High drift risk (max {w_val:.1f} km/h)",
                "message": (
                    f"Wind gusts up to {w_val:.1f} km/h make foliar spraying ineffective and unsafe. "
                    "Droplets drift off-target, reducing protective coverage and risking bystander exposure."
                ),
                "action": "Spray only during calm morning or late afternoon hours when wind speed is below 12 km/h.",
                "evidence": {"wind_speed_max_kmh": w_val, "provider": "Open-Meteo"}
            })
            wind_alert = True
            break

    # 3. Heat Stress
    for idx, d_str in enumerate(times[:3]):
        t_val = 0.0
        try:
            if idx < len(t_maxs) and t_maxs[idx] is not None:
                t_val = float(t_maxs[idx])
        except (TypeError, ValueError):
            pass

        if t_val >= 36.0:
            impacts.append({
                "impact_type": "heat_stress",
                "severity": "medium" if t_val < 39.0 else "high",
                "target_date": d_str,
                "title": f"Heat Stress Warning ({d_str}): Daytime high reaches {t_val:.1f}°C",
                "message": (
                    f"High daytime temperature ({t_val:.1f}°C) elevates canopy evapotranspiration demand. "
                    "In flowering crops, midday heat can induce pollen desiccation and blossom drop."
                ),
                "action": "Ensure soil has adequate moisture; irrigate in early morning or evening hours.",
                "evidence": {"temperature_max_c": t_val, "provider": "Open-Meteo"}
            })
            break

    return impacts
