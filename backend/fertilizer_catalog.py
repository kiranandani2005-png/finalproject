from dynamic_crop_resolver import EXTENDED_ICAR_CROP_PROFILES
"""
Fertilizer & Nutrient Management Guide - Scientific Crop & Variety Catalogue
=============================================================================
Authoritative agronomic datasets from ICAR (Indian Council of Agricultural Research),
State Agricultural Universities (UAS Bangalore, UAS Dharwad, TNAU Coimbatore,
PAU Ludhiana, ANGRAU, MPKV Rahuri), and Krishi Vigyan Kendras (KVKs).

Includes:
- Verified Indian varieties for Sugarcane, Maize, Rice/Paddy, Cotton, Groundnut, Wheat, etc.
- Multi-stage crop management timeline generation based on planting date.
- Soil-specific nutrient adjustments (Black Vertisols, Red Sandy Loam, Alluvial, Laterite, etc.).
- Irrigation schedules tailored to method (Drip, Sprinkler, Furrow, Basin/Flood, Rainfed).
- Weed management protocols & Herbicide safety.
- Pest & disease precautions with Economic Threshold Levels (ETL) and IPM controls.
- Expected harvesting windows and maturity indicators.
- ReportLab PDF generator for downloadable advisory reports.
"""

from datetime import datetime, timedelta, date
import io
import math

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


# ============================================================
# 1. VERIFIED CROP & VARIETY CATALOGUE
# ============================================================

CROP_VARIETY_CATALOGUE = {
    "sugarcane": [
        {
            "id": "co_86032",
            "name": "Co 86032 (Nayana)",
            "type": "Mid-Late General Purpose Wonder Cane",
            "source": "ICAR - Sugarcane Breeding Institute (SBI) Coimbatore",
            "duration_days": 360,
            "duration_text": "12 months (Eksali / Annual)",
            "sowing_windows": [
                {"name": "Spring / Eksali", "months": [1, 2, 3], "window": "Jan 15 - Mar 31"},
                {"name": "Adsali (Special Season)", "months": [7, 8], "window": "Jul 15 - Aug 31"}
            ],
            "yield_potential": "105 - 125 tonnes/ha",
            "sucrose_pct": "19.5 - 20.5% (CCS: 13.5%)",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Clay Loam", "Red Sandy Loam", "Alluvial Soil"],
            "states": ["Karnataka", "Maharashtra", "Tamil Nadu", "Andhra Pradesh", "Telangana", "Gujarat"],
            "key_traits": "Drought hardy, profuse tillering, erect non-lodging canes, excellent ratoonability, resistant to smut.",
            "spacing": "120 cm to 150 cm wide row for paired-row drip irrigation or 90 cm furrow"
        },
        {
            "id": "co_0238",
            "name": "Co 0238 (Karan 4)",
            "type": "Early Maturing High Sucrose Miracle Variety",
            "source": "ICAR - Sugarcane Breeding Institute (Regional Centre Karnal)",
            "duration_days": 330,
            "duration_text": "10 - 11 months (Early Maturity)",
            "sowing_windows": [
                {"name": "Spring Sowing", "months": [2, 3], "window": "Feb 15 - Mar 31"},
                {"name": "Autumn Sowing", "months": [10, 11], "window": "Oct 01 - Nov 10"}
            ],
            "yield_potential": "85 - 110 tonnes/ha",
            "sucrose_pct": "18.5 - 19.5% (High early sugar recovery)",
            "recommended_soils": ["Loamy Soil", "Alluvial Soil", "Clay Loam", "Black Soil (Regur / Vertisol)"],
            "states": ["Uttar Pradesh", "Punjab", "Haryana", "Bihar", "Uttarakhand"],
            "key_traits": "Revolutionized North Indian sugar recovery; heavy thick canes, fast canopy closure, high commercial sugar.",
            "spacing": "90 cm to 120 cm row-to-row with deep trench planting"
        },
        {
            "id": "com_0265",
            "name": "CoM 0265 (Phule 265)",
            "type": "Heavy Biomass Saline & Water Stress Tolerant",
            "source": "MPKV Rahuri & ICAR-SBI",
            "duration_days": 390,
            "duration_text": "12 - 14 months (Adsali / Pre-seasonal)",
            "sowing_windows": [
                {"name": "Adsali Planting", "months": [7, 8], "window": "Jul 15 - Aug 20"},
                {"name": "Pre-seasonal Planting", "months": [10, 11], "window": "Oct 15 - Nov 15"}
            ],
            "yield_potential": "115 - 140 tonnes/ha",
            "sucrose_pct": "18.0 - 19.0%",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Clay Loam", "Saline / Alkaline Affected Soils"],
            "states": ["Maharashtra", "Karnataka", "Gujarat", "Andhra Pradesh"],
            "key_traits": "Tolerant to salt stress and moisture stress; very heavy solid canes; outstanding biomass production.",
            "spacing": "120 cm - 150 cm pit or furrow planting"
        },
        {
            "id": "colk_94184",
            "name": "CoLk 94184 (Birendra)",
            "type": "Waterlogging & Submergence Tolerant",
            "source": "ICAR - Indian Institute of Sugarcane Research (IISR) Lucknow",
            "duration_days": 345,
            "duration_text": "11 - 12 months",
            "sowing_windows": [
                {"name": "Spring Season", "months": [2, 3], "window": "Feb 15 - Mar 25"},
                {"name": "Autumn Season", "months": [10], "window": "Oct 01 - Oct 30"}
            ],
            "yield_potential": "80 - 95 tonnes/ha",
            "sucrose_pct": "17.8 - 18.5%",
            "recommended_soils": ["Alluvial Soil", "Lowland Clay Loam"],
            "states": ["Uttar Pradesh", "Bihar", "West Bengal", "Assam"],
            "key_traits": "Withstands 2-3 months standing flood water; highly resistant to Red Rot; excellent for flood-prone riverine belts.",
            "spacing": "90 cm trench planting"
        }
    ],
    "maize": [
        {
            "id": "dhm_117",
            "name": "DHM 117",
            "type": "Single Cross High-Yielding Hybrid",
            "source": "ICAR-IIMR Ludhiana & PJTSAU Hyderabad",
            "duration_days": 95,
            "duration_text": "90 - 95 days (Medium Maturity)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 15"},
                {"name": "Rabi Season", "months": [10, 11], "window": "Oct 15 - Nov 20"}
            ],
            "yield_potential": "70 - 78 quintals/ha",
            "recommended_soils": ["Loamy Soil", "Red Sandy Loam", "Black Soil (Regur / Vertisol)"],
            "states": ["Telangana", "Andhra Pradesh", "Karnataka", "Maharashtra", "Tamil Nadu"],
            "key_traits": "Orange-yellow flint kernels, tight husk protection against ear rots, resistant to Maydis leaf blight and stalk rot.",
            "spacing": "60 cm x 20 cm (Plant population: 83,333 plants/ha)"
        },
        {
            "id": "ganga_11",
            "name": "Ganga 11",
            "type": "Widely Adapted Composite / Hybrid",
            "source": "ICAR - Indian Institute of Maize Research (IIMR)",
            "duration_days": 105,
            "duration_text": "100 - 105 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 10 - Jul 10"},
                {"name": "Spring / Zaid", "months": [1, 2], "window": "Jan 20 - Feb 20"}
            ],
            "yield_potential": "60 - 68 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil", "Sandy Loam"],
            "states": ["Punjab", "Haryana", "Uttar Pradesh", "Rajasthan", "Madhya Pradesh", "Karnataka"],
            "key_traits": "High stay-green character; drought hardy; retains green fodder value after grain cob harvest.",
            "spacing": "60 cm x 20 cm"
        },
        {
            "id": "cp_818",
            "name": "CP 818",
            "type": "Commercial Single Cross High-Biomass Hybrid",
            "source": "Collaborative Testing under ICAR-AICRP on Maize",
            "duration_days": 110,
            "duration_text": "105 - 110 days (Full Season)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 01 - Jul 15"},
                {"name": "Rabi Season", "months": [10, 11], "window": "Oct 15 - Nov 30"}
            ],
            "yield_potential": "75 - 85 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Clay Loam", "Black Soil (Regur / Vertisol)"],
            "states": ["Karnataka", "Maharashtra", "Andhra Pradesh", "Madhya Pradesh", "Bihar"],
            "key_traits": "Deep orange semi-dent grains, long cylindrical cobs (18-20 cm), high shelling percentage (82%).",
            "spacing": "60 cm x 20 cm or 75 cm x 20 cm"
        },
        {
            "id": "pusa_hm4",
            "name": "Pusa HM 4 / HQPM 1",
            "type": "Quality Protein Maize (QPM) Biofortified",
            "source": "ICAR - Indian Agricultural Research Institute (IARI) New Delhi",
            "duration_days": 95,
            "duration_text": "90 - 95 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 10"},
                {"name": "Spring Season", "months": [2], "window": "Feb 01 - Feb 25"}
            ],
            "yield_potential": "55 - 65 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil", "Red Sandy Loam"],
            "states": ["Delhi", "Punjab", "Haryana", "Uttar Pradesh", "Karnataka", "Bihar"],
            "key_traits": "Biofortified with 0.8% lysine and 0.2% tryptophan; 100% biological value comparable to milk protein.",
            "spacing": "60 cm x 20 cm"
        },
        {
            "id": "coh_m8",
            "name": "CoH(M) 8",
            "type": "High Stover & Grain Hybrid",
            "source": "TNAU Coimbatore & ICAR-IIMR",
            "duration_days": 105,
            "duration_text": "100 - 105 days",
            "sowing_windows": [
                {"name": "Adipattam (Kharif)", "months": [6, 7], "window": "Jun 15 - Jul 31"},
                {"name": "Thaipattam (Rabi/Spring)", "months": [1, 2], "window": "Jan 10 - Feb 15"}
            ],
            "yield_potential": "68 - 75 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Clay Loam"],
            "states": ["Tamil Nadu", "Karnataka", "Kerala"],
            "key_traits": "Resistant to downy mildew; heavy cob weight, uniform cob placement on stalks.",
            "spacing": "60 cm x 25 cm"
        }
    ],
    "paddy": [
        {
            "id": "bpt_5204",
            "name": "BPT 5204 (Samba Mahsuri)",
            "type": "Fine-Grain Premium Quality Standard",
            "source": "ANGRAU Bapatla & ICAR-NRRI Cuttack",
            "duration_days": 145,
            "duration_text": "140 - 150 days (Medium-Late)",
            "sowing_windows": [
                {"name": "Kharif Nursery", "months": [5, 6], "window": "May 25 - Jun 25 (Transplanting: Jul 01 - Jul 25)"},
                {"name": "Late Kharif", "months": [7], "window": "Jul 01 - Jul 20"}
            ],
            "yield_potential": "52 - 62 quintals/ha",
            "recommended_soils": ["Clay Loam", "Alluvial Soil", "Black Soil (Regur / Vertisol)"],
            "states": ["Andhra Pradesh", "Telangana", "Karnataka", "Tamil Nadu", "Odisha", "Chhattisgarh"],
            "key_traits": "Benchmark Indian consumer preference; fine slender translucent grains, high head rice recovery (70%), non-sticky cooking.",
            "spacing": "20 cm x 15 cm (2-3 seedlings per hill)"
        },
        {
            "id": "ir_64",
            "name": "IR 64",
            "type": "High-Tillering Semi-Dwarf Global Standard",
            "source": "IRRI & ICAR-National Rice Research Institute (NRRI) Cuttack",
            "duration_days": 120,
            "duration_text": "115 - 125 days (Medium)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 05 - Jul 10"},
                {"name": "Rabi / Boro Season", "months": [11, 12], "window": "Nov 15 - Dec 20"}
            ],
            "yield_potential": "55 - 65 quintals/ha",
            "recommended_soils": ["Clay Loam", "Alluvial Soil", "Loamy Soil"],
            "states": ["Odisha", "West Bengal", "Bihar", "Madhya Pradesh", "Karnataka", "Tamil Nadu"],
            "key_traits": "Long slender grain, high fertilizer responsiveness, tolerant to green leafhopper and blast.",
            "spacing": "20 cm x 10 cm or 20 cm x 15 cm"
        },
        {
            "id": "pusa_basmati_1509",
            "name": "Pusa Basmati 1509",
            "type": "Early Maturing Aromatic Basmati",
            "source": "ICAR - Indian Agricultural Research Institute (IARI) New Delhi",
            "duration_days": 115,
            "duration_text": "115 - 120 days (Early Basmati)",
            "sowing_windows": [
                {"name": "Kharif Nursery", "months": [6], "window": "Jun 10 - Jun 30 (Transplanting: Jul 05 - Jul 25)"}
            ],
            "yield_potential": "45 - 55 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil", "Clay Loam"],
            "states": ["Punjab", "Haryana", "Uttar Pradesh", "Uttarakhand", "Jammu & Kashmir"],
            "key_traits": "Saves 3-4 irrigations compared to traditional Basmati; non-shattering; cooked rice length extends to 19 mm; high export value.",
            "spacing": "20 cm x 15 cm"
        },
        {
            "id": "pusa_basmati_1121",
            "name": "Pusa Basmati 1121",
            "type": "Extra-Long Slender Global Export Landmark",
            "source": "ICAR - Indian Agricultural Research Institute (IARI) New Delhi",
            "duration_days": 142,
            "duration_text": "140 - 145 days",
            "sowing_windows": [
                {"name": "Kharif Nursery", "months": [5, 6], "window": "May 25 - Jun 15 (Transplanting: Jun 25 - Jul 15)"}
            ],
            "yield_potential": "42 - 50 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil"],
            "states": ["Punjab", "Haryana", "Western Uttar Pradesh", "Rajasthan"],
            "key_traits": "World's longest basmati grain with cooked elongation ratio of 2.5x; distinct pleasant aroma; premier global pricing.",
            "spacing": "20 cm x 15 cm"
        },
        {
            "id": "swarna_mtu7029",
            "name": "Swarna (MTU 7029)",
            "type": "Submergence-Tolerant Late High-Yielder",
            "source": "APRRI Maruteru & ICAR-NRRI",
            "duration_days": 150,
            "duration_text": "145 - 155 days (Late Maturity)",
            "sowing_windows": [
                {"name": "Kharif Nursery", "months": [5, 6], "window": "May 15 - Jun 15 (Transplanting: Jun 20 - Jul 20)"}
            ],
            "yield_potential": "60 - 70 quintals/ha",
            "recommended_soils": ["Clay Loam", "Alluvial Soil", "Deep Black Soil"],
            "states": ["Andhra Pradesh", "Odisha", "West Bengal", "Bihar", "Jharkhand", "Assam"],
            "key_traits": "High tolerance to field waterlogging, robust stiff straw, responds strongly to balanced NPK, massive grain panicles.",
            "spacing": "20 cm x 15 cm"
        },
        {
            "id": "jaya",
            "name": "Jaya",
            "type": "Semi-Dwarf Heavy Feeder",
            "source": "ICAR - Directorate of Rice Research / NRRI",
            "duration_days": 130,
            "duration_text": "125 - 135 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 10 - Jul 15"},
                {"name": "Rabi Season", "months": [11, 12], "window": "Nov 15 - Dec 25"}
            ],
            "yield_potential": "55 - 65 quintals/ha",
            "recommended_soils": ["Clay Loam", "Alluvial Soil", "Red Sandy Loam"],
            "states": ["Karnataka", "Kerala", "Maharashtra", "Gujarat", "Tamil Nadu"],
            "key_traits": "Historic benchmark 'Miracle Rice of India'; broad coarse grains, responsive to heavy fertilisation.",
            "spacing": "20 cm x 15 cm"
        }
    ],
    "cotton": [
        {
            "id": "bt_rch2",
            "name": "Bt Cotton RCH 2 (BG II)",
            "type": "Transgenic Bollgard II Hybrid",
            "source": "ICAR-CICR Nagpur & Rasi Seeds",
            "duration_days": 165,
            "duration_text": "160 - 175 days",
            "sowing_windows": [
                {"name": "Kharif Irrigated", "months": [5, 6], "window": "May 20 - Jun 20"},
                {"name": "Kharif Rainfed", "months": [6, 7], "window": "Jun 15 - Jul 15"}
            ],
            "yield_potential": "25 - 32 quintals seed cotton/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Clay Loam", "Deep Red Loam"],
            "states": ["Maharashtra", "Gujarat", "Karnataka", "Telangana", "Andhra Pradesh", "Madhya Pradesh"],
            "key_traits": "Bollgard II dual-toxin resistance (Cry1Ac + Cry2Ab) against bollworm complex; large boll size (4.5-5.0 g), exceptional boll retention.",
            "spacing": "90 cm x 60 cm (18,518 plants/ha) or 120 cm x 45 cm"
        },
        {
            "id": "bunny_bt",
            "name": "Bunny Bt (NCS 145 BG II)",
            "type": "High Ginning Outturn BG-II Hybrid",
            "source": "ICAR-CICR & Nuziveedu Seeds",
            "duration_days": 160,
            "duration_text": "155 - 165 days",
            "sowing_windows": [
                {"name": "Kharif Sowing", "months": [6, 7], "window": "Jun 15 - Jul 20"}
            ],
            "yield_potential": "24 - 30 quintals seed cotton/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Loamy Soil", "Clay Loam"],
            "states": ["Karnataka", "Andhra Pradesh", "Maharashtra", "Madhya Pradesh"],
            "key_traits": "Ginning outturn 36-37%, high tensile fibre strength (28-29 g/tex), strong taproot system resilient to moisture stress.",
            "spacing": "90 cm x 60 cm"
        },
        {
            "id": "shankar_6",
            "name": "Shankar 6 (Guj Cot 106)",
            "type": "Benchmark Premium Staple Hybrid",
            "source": "JAU Junagadh & ICAR-CICR",
            "duration_days": 170,
            "duration_text": "165 - 180 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [5, 6, 7], "window": "May 25 - Jul 10"}
            ],
            "yield_potential": "22 - 28 quintals seed cotton/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Alluvial Loam"],
            "states": ["Gujarat", "Maharashtra", "Rajasthan", "Madhya Pradesh"],
            "key_traits": "Indian standard for spinning mills and export staple (28.5-29.5 mm staple length, 3.8-4.2 micronaire); uniform boll opening.",
            "spacing": "120 cm x 45 cm or 90 cm x 60 cm"
        },
        {
            "id": "suraj",
            "name": "Suraj (ICAR-CICR)",
            "type": "High Density Planting System (HDPS) Variety",
            "source": "ICAR - Central Institute for Cotton Research (CICR) Nagpur",
            "duration_days": 145,
            "duration_text": "140 - 150 days (Compact / Short Duration)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 10"}
            ],
            "yield_potential": "20 - 25 quintals seed cotton/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Red Sandy Loam"],
            "states": ["Maharashtra", "Karnataka", "Telangana", "Madhya Pradesh"],
            "key_traits": "Erect compact architecture engineered for High Density Planting (100,000 plants/ha at 60 cm x 15 cm); early escape from pink bollworm; mechanical picking friendly.",
            "spacing": "60 cm x 15 cm (HDPS)"
        }
    ],
    "groundnut": [
        {
            "id": "tmv_2",
            "name": "TMV 2",
            "type": "Spanish Bunch Premier Standard",
            "source": "TNAU Tindivanam & ICAR-Directorate of Groundnut Research (DGR) Junagadh",
            "duration_days": 105,
            "duration_text": "100 - 105 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 20"},
                {"name": "Rabi / Summer", "months": [12, 1], "window": "Dec 01 - Jan 20"}
            ],
            "yield_potential": "20 - 24 quintals pods/ha",
            "recommended_soils": ["Red Sandy Loam", "Sandy Loam", "Loamy Soil"],
            "states": ["Tamil Nadu", "Karnataka", "Andhra Pradesh", "Maharashtra"],
            "key_traits": "Oil content 49.5%, shelling turnout 74%, uniform pod maturation, pods clustered at plant base for easy pulling.",
            "spacing": "30 cm x 10 cm (Plant population: 333,333 plants/ha)"
        },
        {
            "id": "jl_24",
            "name": "JL 24 (Phule Pragati)",
            "type": "Early Bold Seeded Bunch",
            "source": "MPKV Rahuri & ICAR-DGR Junagadh",
            "duration_days": 95,
            "duration_text": "90 - 95 days (Extra Early)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 10"},
                {"name": "Summer Season", "months": [1, 2], "window": "Jan 15 - Feb 15"}
            ],
            "yield_potential": "22 - 26 quintals pods/ha",
            "recommended_soils": ["Red Sandy Loam", "Sandy Loam", "Light Alluvial"],
            "states": ["Maharashtra", "Gujarat", "Karnataka", "Madhya Pradesh", "Rajasthan"],
            "key_traits": "Bold pink seeds, 75% shelling outturn, early maturity allows crop to escape terminal drought stress.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "kadiri_6",
            "name": "Kadiri 6 (K 6)",
            "type": "Drought-Tolerant High-Shelling Semi-Spread",
            "source": "ANGRAU RARS Kadiri & ICAR-DGR",
            "duration_days": 110,
            "duration_text": "105 - 110 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 25"}
            ],
            "yield_potential": "22 - 27 quintals pods/ha",
            "recommended_soils": ["Red Sandy Loam", "Laterite Soil", "Sandy Loam"],
            "states": ["Andhra Pradesh", "Karnataka", "Tamil Nadu"],
            "key_traits": "Deep taproot architecture, remarkable resistance to mid-season dry spells in Rayalaseema and South Karnataka dry tracts; 76% shelling.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "girnar_4",
            "name": "Girnar 4 (ICAR-DGR)",
            "type": "High-Oleic Acid Health Oilseed",
            "source": "ICAR - Directorate of Groundnut Research (DGR) Junagadh",
            "duration_days": 112,
            "duration_text": "110 - 115 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 15"},
                {"name": "Summer Season", "months": [1, 2], "window": "Jan 15 - Feb 10"}
            ],
            "yield_potential": "26 - 32 quintals pods/ha",
            "recommended_soils": ["Sandy Loam", "Red Sandy Loam", "Loamy Soil"],
            "states": ["Gujarat", "Rajasthan", "Karnataka", "Tamil Nadu", "Andhra Pradesh"],
            "key_traits": "Contains 78.5% Oleic acid (equal to olive oil); extended confectionery and edible oil shelf-life; high industrial buy-back value.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "tag_24",
            "name": "TAG 24",
            "type": "Semi-Dwarf Compact High Harvest Index",
            "source": "BARC Trombay & ICAR-DGR",
            "duration_days": 100,
            "duration_text": "95 - 100 days",
            "sowing_windows": [
                {"name": "Summer Season", "months": [1, 2], "window": "Jan 15 - Feb 15"},
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 15"}
            ],
            "yield_potential": "24 - 28 quintals pods/ha",
            "recommended_soils": ["Red Sandy Loam", "Sandy Loam"],
            "states": ["Maharashtra", "Karnataka", "Gujarat", "Andhra Pradesh"],
            "key_traits": "High harvest index, dark green compact leaves, highly responsive to summer irrigation and sprinkler schedules.",
            "spacing": "30 cm x 10 cm"
        }
    ],
"wheat": [
        {
            "id": "hd_2967",
            "name": "HD 2967",
            "type": "High-Yielding Double Dwarf Bread Wheat",
            "source": "ICAR - Indian Agricultural Research Institute (IARI) New Delhi",
            "duration_days": 140,
            "duration_text": "135 - 145 days (Timely Sown)",
            "sowing_windows": [
                {"name": "Rabi Timely Sown", "months": [11], "window": "Nov 01 - Nov 25"}
            ],
            "yield_potential": "55 - 65 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil", "Clay Loam"],
            "states": ["Punjab", "Haryana", "Uttar Pradesh", "Bihar", "Rajasthan"],
            "key_traits": "Amber semi-hard lustrous grain, high protein (12%), resistant to yellow and brown rust.",
            "spacing": "20 cm row-to-row (Seed rate: 100 kg/ha)"
        },
        {
            "id": "gw_322",
            "name": "GW 322",
            "type": "Central & Peninsular Zone High Yielder",
            "source": "JAU Junagadh & ICAR-IIWBR Karnal",
            "duration_days": 115,
            "duration_text": "110 - 120 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [11], "window": "Nov 10 - Nov 30"}
            ],
            "yield_potential": "48 - 58 quintals/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Loamy Soil"],
            "states": ["Madhya Pradesh", "Gujarat", "Maharashtra", "Karnataka"],
            "key_traits": "Early heat tolerance, bold lustrous grain, superior chapati score, drought tolerant.",
            "spacing": "20 cm row-to-row"
        },
        {
            "id": "pbw_550",
            "name": "PBW 550",
            "type": "Early Sown Semi-Dwarf Landmark",
            "source": "Punjab Agricultural University (PAU) Ludhiana",
            "duration_days": 145,
            "duration_text": "140 - 150 days",
            "sowing_windows": [
                {"name": "Rabi Timely", "months": [11], "window": "Nov 01 - Nov 15"}
            ],
            "yield_potential": "58 - 65 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil"],
            "states": ["Punjab", "Haryana", "Western UP"],
            "key_traits": "High tillering, resistant to lodging, excellent bread-making characteristics.",
            "spacing": "20 cm row-to-row"
        },
        {
            "id": "dbw_187",
            "name": "DBW 187 (Karan Vandana)",
            "type": "Biofortified Iron & Protein Rich",
            "source": "ICAR - Indian Institute of Wheat and Barley Research (IIWBR) Karnal",
            "duration_days": 120,
            "duration_text": "115 - 125 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [11], "window": "Nov 05 - Nov 25"}
            ],
            "yield_potential": "60 - 75 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil", "Clay Loam"],
            "states": ["Uttar Pradesh", "Bihar", "West Bengal", "Assam"],
            "key_traits": "High iron content (43 ppm), protein (11.8%), resistant to wheat blast and leaf blight.",
            "spacing": "20 cm row-to-row"
        }
    ],
    "chickpea": [
        {
            "id": "jg_11",
            "name": "JG 11",
            "type": "Desi Chickpea Fusarium Wilt Resistant",
            "source": "JNKVV Jabalpur & ICAR-IIPR Kanpur",
            "duration_days": 100,
            "duration_text": "95 - 105 days",
            "sowing_windows": [
                {"name": "Rabi Season", "months": [10, 11], "window": "Oct 10 - Nov 15"}
            ],
            "yield_potential": "18 - 24 quintals/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Clay Loam"],
            "states": ["Madhya Pradesh", "Karnataka", "Maharashtra", "Andhra Pradesh"],
            "key_traits": "Erect branching, highly resistant to Fusarium wilt, excellent for mechanical harvesting.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "jaki_9218",
            "name": "JAKI 9218",
            "type": "Bold-Seeded High-Yielding Desi",
            "source": "Dr. PDKV Akola & ICAR-IIPR",
            "duration_days": 105,
            "duration_text": "100 - 110 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [10, 11], "window": "Oct 15 - Nov 20"}
            ],
            "yield_potential": "20 - 25 quintals/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Loamy Soil"],
            "states": ["Maharashtra", "Madhya Pradesh", "Karnataka", "Gujarat"],
            "key_traits": "Attractive yellowish-brown bold grains (25 g/100 seeds), tolerant to collar rot and wilt.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "annigeri_1",
            "name": "Annigeri 1 (A 1)",
            "type": "Classic Dryland Benchmark Standard",
            "source": "UAS Dharwad Agricultural Research Station",
            "duration_days": 95,
            "duration_text": "90 - 100 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [9, 10], "window": "Sep 25 - Oct 30"}
            ],
            "yield_potential": "16 - 22 quintals/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Medium Black Soils"],
            "states": ["Karnataka", "Andhra Pradesh", "Maharashtra"],
            "key_traits": "Highest drought tolerance in peninsular dry tracts, early maturity escapes terminal moisture stress.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "digvijay",
            "name": "Digvijay",
            "type": "Wilt Resistant Large Seeded Desi",
            "source": "MPKV Rahuri Pulses Improvement Project",
            "duration_days": 105,
            "duration_text": "100 - 110 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [10, 11], "window": "Oct 15 - Nov 15"}
            ],
            "yield_potential": "20 - 26 quintals/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Clay Loam"],
            "states": ["Maharashtra", "Karnataka", "Madhya Pradesh"],
            "key_traits": "Resistant to race 1 of Fusarium wilt, dark yellowish brown seed, responsive to 1-2 protective irrigations.",
            "spacing": "30 cm x 10 cm"
        }
    ],
    "tomato": [
        {
            "id": "arka_rakshak",
            "name": "Arka Rakshak (F1 Hybrid)",
            "type": "Triple Disease Resistant Vegetable Hybrid",
            "source": "ICAR - Indian Institute of Horticultural Research (IIHR) Bengaluru",
            "duration_days": 140,
            "duration_text": "135 - 145 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 20"},
                {"name": "Rabi Season", "months": [10, 11], "window": "Oct 15 - Nov 15"}
            ],
            "yield_potential": "80 - 100 tonnes/ha",
            "recommended_soils": ["Red Sandy Loam", "Loamy Soil", "Clay Loam"],
            "states": ["Karnataka", "Tamil Nadu", "Andhra Pradesh", "Maharashtra"],
            "key_traits": "Triple disease resistance against ToLCV, Bacterial Wilt and Early Blight; deep red firm fruits with thick pericarp suitable for long distance freight.",
            "spacing": "90 cm x 60 cm with staking"
        },
        {
            "id": "arka_vikas",
            "name": "Arka Vikas",
            "type": "Semi-Determinate Open-Pollinated High Yielder",
            "source": "ICAR - IIHR Bengaluru",
            "duration_days": 125,
            "duration_text": "120 - 130 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 10 - Jul 15"},
                {"name": "Summer Season", "months": [1, 2], "window": "Jan 15 - Feb 15"}
            ],
            "yield_potential": "45 - 55 tonnes/ha",
            "recommended_soils": ["Red Sandy Loam", "Loamy Soil"],
            "states": ["Karnataka", "Maharashtra", "Tamil Nadu", "Madhya Pradesh"],
            "key_traits": "Heat tolerant, medium large oblate fruits with light green shoulder, excellent cooking puree quality.",
            "spacing": "75 cm x 45 cm"
        },
        {
            "id": "pusa_ruby",
            "name": "Pusa Ruby",
            "type": "Early Indeterminate Benchmark",
            "source": "ICAR - Indian Agricultural Research Institute (IARI) New Delhi",
            "duration_days": 115,
            "duration_text": "110 - 120 days",
            "sowing_windows": [
                {"name": "Autumn / Winter", "months": [9, 10], "window": "Sep 15 - Oct 20"},
                {"name": "Spring / Summer", "months": [1, 2], "window": "Jan 10 - Feb 10"}
            ],
            "yield_potential": "35 - 42 tonnes/ha",
            "recommended_soils": ["Loamy Soil", "Sandy Loam", "Alluvial Soil"],
            "states": ["Delhi", "Punjab", "Uttar Pradesh", "West Bengal", "Karnataka"],
            "key_traits": "Early ripening, flattish round fruits with yellow pulp, widely adaptable across all agro-climates.",
            "spacing": "75 cm x 60 cm"
        },
        {
            "id": "pkm_1",
            "name": "PKM 1",
            "type": "High Lycopene Open-Pollinated Standard",
            "source": "Horticultural College and Research Institute (TNAU) Periyakulam",
            "duration_days": 130,
            "duration_text": "125 - 135 days",
            "sowing_windows": [
                {"name": "Main Kharif", "months": [6, 7], "window": "Jun 15 - Jul 31"}
            ],
            "yield_potential": "40 - 50 tonnes/ha",
            "recommended_soils": ["Red Sandy Loam", "Loamy Soil"],
            "states": ["Tamil Nadu", "Karnataka", "Andhra Pradesh"],
            "key_traits": "High lycopene antioxidant content, round smooth attractive glossy red fruits.",
            "spacing": "60 cm x 45 cm"
        }
    ],
    "potato": [
        {
            "id": "kufri_jyoti",
            "name": "Kufri Jyoti",
            "type": "Wide Adaptability Table & Processing Tuber",
            "source": "ICAR - Central Potato Research Institute (CPRI) Shimla",
            "duration_days": 100,
            "duration_text": "95 - 105 days",
            "sowing_windows": [
                {"name": "Rabi Season", "months": [10, 11], "window": "Oct 15 - Nov 15"}
            ],
            "yield_potential": "25 - 35 tonnes/ha",
            "recommended_soils": ["Loamy Soil", "Sandy Loam", "Alluvial Soil"],
            "states": ["Punjab", "Uttar Pradesh", "West Bengal", "Karnataka", "Himachal Pradesh"],
            "key_traits": "Oval white tubers, shallow eyes, field resistance to late blight.",
            "spacing": "60 cm x 20 cm"
        },
        {
            "id": "kufri_pukhraj",
            "name": "Kufri Pukhraj",
            "type": "Early Bulking High Yielder",
            "source": "ICAR - Central Potato Research Institute (CPRI) Shimla",
            "duration_days": 85,
            "duration_text": "75 - 90 days (Early Bulker)",
            "sowing_windows": [
                {"name": "Rabi Early", "months": [9, 10], "window": "Sep 25 - Oct 25"}
            ],
            "yield_potential": "35 - 45 tonnes/ha",
            "recommended_soils": ["Alluvial Soil", "Sandy Loam", "Loamy Soil"],
            "states": ["Punjab", "Haryana", "Uttar Pradesh", "Bihar", "West Bengal", "Madhya Pradesh"],
            "key_traits": "Bulks rapidly in 70 days, large yellow oval tubers, yellow flesh, early vacation of land for wheat.",
            "spacing": "60 cm x 20 cm"
        },
        {
            "id": "kufri_bahar",
            "name": "Kufri Bahar",
            "type": "North Indian Plains Flagship Table Variety",
            "source": "ICAR - CPRI Shimla",
            "duration_days": 105,
            "duration_text": "100 - 110 days",
            "sowing_windows": [
                {"name": "Main Rabi", "months": [10, 11], "window": "Oct 15 - Nov 10"}
            ],
            "yield_potential": "30 - 38 tonnes/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil"],
            "states": ["Uttar Pradesh", "Haryana", "Punjab", "Bihar"],
            "key_traits": "Large round-oval tubers with white skin and shallow eyes; excellent consumer preference.",
            "spacing": "60 cm x 20 cm"
        },
        {
            "id": "kufri_chipsona1",
            "name": "Kufri Chipsona 1",
            "type": "Industrial Crisp & French Fry Processing",
            "source": "ICAR - CPRI Shimla",
            "duration_days": 110,
            "duration_text": "105 - 115 days",
            "sowing_windows": [
                {"name": "Rabi Season", "months": [10, 11], "window": "Oct 15 - Nov 15"}
            ],
            "yield_potential": "32 - 40 tonnes/ha",
            "recommended_soils": ["Loamy Soil", "Alluvial Soil", "Sandy Loam"],
            "states": ["Uttar Pradesh", "Punjab", "Gujarat", "Madhya Pradesh", "Karnataka"],
            "key_traits": "High dry matter (> 21%), low reducing sugars (< 0.1%), zero browning on frying, contract farming benchmark.",
            "spacing": "60 cm x 25 cm"
        }
    ],
    "ragi": [
        {
            "id": "gpu_28",
            "name": "GPU 28",
            "type": "Blast Resistant Dryland Finger Millet",
            "source": "UAS Bangalore & AICRP on Small Millets",
            "duration_days": 110,
            "duration_text": "105 - 115 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [7, 8], "window": "Jul 01 - Aug 15"}
            ],
            "yield_potential": "35 - 42 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Laterite Soil", "Sandy Loam"],
            "states": ["Karnataka", "Tamil Nadu", "Andhra Pradesh", "Odisha"],
            "key_traits": "Moderate blast resistance, top-curved finger head, exceptional calcium and iron content.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "ml_365",
            "name": "ML 365",
            "type": "Drought Hardy Medium Duration",
            "source": "UAS Bangalore Mandya Station",
            "duration_days": 115,
            "duration_text": "110 - 120 days",
            "sowing_windows": [
                {"name": "Main Kharif", "months": [7, 8], "window": "Jul 15 - Aug 20"}
            ],
            "yield_potential": "38 - 45 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Laterite Soil"],
            "states": ["Karnataka", "Tamil Nadu", "Andhra Pradesh"],
            "key_traits": "High tillering, blast immune, compact incurved fingers, excellent fodder quality.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "indaf_8",
            "name": "Indaf 8",
            "type": "Late High Biomass Dual Purpose",
            "source": "UAS Bangalore",
            "duration_days": 125,
            "duration_text": "120 - 130 days",
            "sowing_windows": [
                {"name": "Early Kharif", "months": [6, 7], "window": "Jun 20 - Jul 25"}
            ],
            "yield_potential": "40 - 48 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Loamy Soil"],
            "states": ["Karnataka", "Tamil Nadu"],
            "key_traits": "Heavy earheads, robust thick stems, superior green fodder biomass.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "kmr_301",
            "name": "KMR 301",
            "type": "Biofortified High Calcium",
            "source": "UAS Bangalore",
            "duration_days": 118,
            "duration_text": "115 - 122 days",
            "sowing_windows": [
                {"name": "Kharif Sowing", "months": [7, 8], "window": "Jul 10 - Aug 15"}
            ],
            "yield_potential": "36 - 44 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Laterite Soil"],
            "states": ["Karnataka", "Tamil Nadu", "Odisha"],
            "key_traits": "Contains 360 mg calcium / 100 g grain; non-lodging, highly responsive to FYM and biofertilizers.",
            "spacing": "30 cm x 10 cm"
        }
    ],
    "jowar": [
        {
            "id": "csh_16",
            "name": "CSH 16",
            "type": "High-Yielding Kharif Grain Sorghum",
            "source": "ICAR - Indian Institute of Millets Research (IIMR) Hyderabad",
            "duration_days": 110,
            "duration_text": "105 - 110 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 10"}
            ],
            "yield_potential": "40 - 48 quintals/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Clay Loam"],
            "states": ["Maharashtra", "Karnataka", "Madhya Pradesh", "Rajasthan"],
            "key_traits": "Bold creamy-white grains, semi-compact panicle, stay-green trait.",
            "spacing": "45 cm x 15 cm"
        },
        {
            "id": "csv_29r",
            "name": "CSV 29R",
            "type": "Premium Rabi Grain Quality Benchmark",
            "source": "ICAR - IIMR Hyderabad & MPKV Rahuri",
            "duration_days": 120,
            "duration_text": "115 - 125 days",
            "sowing_windows": [
                {"name": "Rabi Season", "months": [9, 10], "window": "Sep 20 - Oct 25"}
            ],
            "yield_potential": "32 - 38 quintals/ha",
            "recommended_soils": ["Deep Black Soil (Vertisol)"],
            "states": ["Maharashtra", "Karnataka", "Andhra Pradesh", "Telangana"],
            "key_traits": "Pearly white bold grain, superior chapati score (roti making), highly drought tolerant.",
            "spacing": "45 cm x 15 cm"
        },
        {
            "id": "m_35_1",
            "name": "M 35-1 (Maldandi)",
            "type": "Historic Legendary Rabi Landrace",
            "source": "Mahatma Phule Krishi Vidyapeeth (MPKV) Rahuri",
            "duration_days": 125,
            "duration_text": "120 - 130 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [9, 10], "window": "Sep 15 - Oct 20"}
            ],
            "yield_potential": "25 - 32 quintals/ha",
            "recommended_soils": ["Medium to Deep Black Soil"],
            "states": ["Maharashtra", "North Karnataka", "Telangana"],
            "key_traits": "Unmatched soft roti texture and sweet taste; high consumer price premium; drought hardy.",
            "spacing": "45 cm x 15 cm"
        }
    ],
    "bajra": [
        {
            "id": "hhb_67",
            "name": "HHB 67 Improved",
            "type": "Extra Early Drought Escaping Pearl Millet",
            "source": "ICRISAT & CCS HAU Hisar / ICAR-IIMR",
            "duration_days": 65,
            "duration_text": "62 - 68 days (Extra Early)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 20"}
            ],
            "yield_potential": "25 - 30 quintals/ha",
            "recommended_soils": ["Sandy Loam", "Red Sandy Loam"],
            "states": ["Rajasthan", "Haryana", "Gujarat", "Uttar Pradesh"],
            "key_traits": "Shortest duration pearl millet hybrid in the world; high downy mildew resistance; matures within 65 days.",
            "spacing": "45 cm x 12 cm"
        },
        {
            "id": "rhb_177",
            "name": "RHB 177",
            "type": "Arid Zone High Grain Yielder",
            "source": "SKNAU Jobner & ICAR-IIMR",
            "duration_days": 75,
            "duration_text": "72 - 78 days",
            "sowing_windows": [
                {"name": "Kharif Sowing", "months": [6, 7], "window": "Jun 25 - Jul 25"}
            ],
            "yield_potential": "28 - 34 quintals/ha",
            "recommended_soils": ["Sandy Loam", "Light Alluvial"],
            "states": ["Rajasthan", "Gujarat", "Haryana"],
            "key_traits": "Grey-brown bold grains, thick candle-like earhead, resilient in drought tracts.",
            "spacing": "45 cm x 12 cm"
        },
        {
            "id": "ghb_538",
            "name": "GHB 538",
            "type": "High Tillering Gujarat Hybrid",
            "source": "Junagadh Agricultural University Jamnagar",
            "duration_days": 80,
            "duration_text": "78 - 84 days",
            "sowing_windows": [
                {"name": "Kharif / Summer", "months": [6, 7, 2], "window": "Jun 20 - Jul 20 / Feb 10 - Mar 10"}
            ],
            "yield_potential": "32 - 38 quintals/ha",
            "recommended_soils": ["Sandy Loam", "Medium Black"],
            "states": ["Gujarat", "Maharashtra", "Rajasthan"],
            "key_traits": "Profuse productive tillers (4-5 tillers/plant), non-lodging stiff stems.",
            "spacing": "45 cm x 15 cm"
        }
    ],
    "soybean": [
        {
            "id": "js_335",
            "name": "JS 335",
            "type": "High Podding Kharif Oilseed Standard",
            "source": "JNKVV Jabalpur & ICAR-IISR Indore",
            "duration_days": 98,
            "duration_text": "95 - 100 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 10"}
            ],
            "yield_potential": "24 - 28 quintals/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Clay Loam"],
            "states": ["Madhya Pradesh", "Maharashtra", "Rajasthan", "Karnataka"],
            "key_traits": "Yellow seed with brown hilum, 20% oil and 40% protein, non-shattering pods.",
            "spacing": "45 cm x 5 cm"
        },
        {
            "id": "js_9560",
            "name": "JS 9560",
            "type": "Extra-Early Drought Escaping Landmark",
            "source": "JNKVV Jabalpur",
            "duration_days": 85,
            "duration_text": "82 - 88 days (Extra Early)",
            "sowing_windows": [
                {"name": "Kharif Sowing", "months": [6, 7], "window": "Jun 15 - Jul 05"}
            ],
            "yield_potential": "22 - 26 quintals/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Clay Loam"],
            "states": ["Madhya Pradesh", "Maharashtra", "Rajasthan", "Karnataka"],
            "key_traits": "Matures in 85 days; allows timely October wheat or chickpea sowing; drought escaping.",
            "spacing": "45 cm x 5 cm"
        },
        {
            "id": "nrc_37",
            "name": "NRC 37 (Ahilya 4)",
            "type": "Girdle Beetle & Stem Fly Resistant",
            "source": "ICAR - Indian Institute of Soybean Research (IISR) Indore",
            "duration_days": 100,
            "duration_text": "98 - 103 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 10"}
            ],
            "yield_potential": "25 - 30 quintals/ha",
            "recommended_soils": ["Black Soil (Regur / Vertisol)", "Clay Loam"],
            "states": ["Madhya Pradesh", "Maharashtra", "Rajasthan"],
            "key_traits": "High tolerance to insect pest complex (stem fly, girdle beetle, semilooper); strong erect stem.",
            "spacing": "45 cm x 5 cm"
        }
    ],
    "banana": [
        {
            "id": "grand_naine",
            "name": "Grand Naine (G9)",
            "type": "Tissue Culture Commercial Cavendish",
            "source": "ICAR - National Research Centre for Banana (NRCB) Tiruchirappalli",
            "duration_days": 365,
            "duration_text": "11 - 12 months",
            "sowing_windows": [
                {"name": "Year Round Planting", "months": [1,2,3,4,5,6,7,8,9,10,11,12], "window": "Year round with irrigation"}
            ],
            "yield_potential": "70 - 90 tonnes/ha",
            "recommended_soils": ["Alluvial Soil", "Clay Loam", "Red Sandy Loam"],
            "states": ["Maharashtra", "Gujarat", "Tamil Nadu", "Andhra Pradesh", "Karnataka"],
            "key_traits": "Uniform heavy cylindrical bunches (30-35 kg), bright yellow fruit peel, sweet pulp.",
            "spacing": "1.8 m x 1.8 m (3,086 plants/ha)"
        },
        {
            "id": "robusta",
            "name": "Robusta (Harichhal)",
            "type": "Semi-Tall Commercial Cavendish",
            "source": "ICAR - NRCB Tiruchirappalli & KAU",
            "duration_days": 375,
            "duration_text": "12 - 13 months",
            "sowing_windows": [
                {"name": "Year Round", "months": [1,2,3,4,5,6,7,8,9,10,11,12], "window": "Year round with irrigation"}
            ],
            "yield_potential": "60 - 75 tonnes/ha",
            "recommended_soils": ["Clay Loam", "Alluvial Soil", "Red Sandy Loam"],
            "states": ["Karnataka", "Tamil Nadu", "Kerala", "Maharashtra"],
            "key_traits": "Thick peel resistant to transport abrasion, 8-10 hands per bunch, high commercial yield.",
            "spacing": "1.8 m x 1.8 m"
        },
        {
            "id": "rasthali",
            "name": "Rasthali (Silk / Malbhog)",
            "type": "Premium Aromatic Dessert Banana",
            "source": "ICAR - NRCB Tiruchirappalli",
            "duration_days": 395,
            "duration_text": "13 - 14 months",
            "sowing_windows": [
                {"name": "Monsoon / Post-Monsoon", "months": [6,7,8,9,10], "window": "Jun - Oct"}
            ],
            "yield_potential": "40 - 50 tonnes/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil"],
            "states": ["Tamil Nadu", "Karnataka", "Andhra Pradesh", "Bihar", "West Bengal"],
            "key_traits": "Thin peel, ivory-white flesh, exquisite sub-acid apple flavour, commands 50% price premium.",
            "spacing": "2.1 m x 2.1 m"
        }
    ]
}


# ============================================================
# 2. AGRONOMIC STAGES & MANAGEMENT TEMPLATES
# ============================================================

CROP_STAGE_BLUEPRINTS = {
    "sugarcane": [
        {
            "name": "Germination & Sprouting",
            "pct_range": (0.0, 0.10),
            "description": "Bud sprouting, sett root establishment, and primary shoot emergence.",
            "water": "Keep furrows/trenches evenly moist without stagnation. In light soils irrigate every 6-8 days; drip 2 hours alternate days.",
            "nutrient": "Basal dose: Apply full P2O5 (60 kg/ha), 25% K2O (30 kg/ha), 10% N (25 kg/ha) + 25 kg/ha ZnSO4 and 25 kg/ha FeSO4 placed deep along planting furrows.",
            "weed": "Pre-emergence herbicide Atrazine 50% WP @ 2.0 kg a.i./ha in 600 L water sprayed on moist soil within 3 days of sett planting.",
            "pest": "Termites and Early Shoot Borer precaution: Sett treatment with Carbendazim 0.1% + Imidacloprid 17.8 SL (1 ml/L) for 15 minutes prior to planting."
        },
        {
            "name": "Tillering & Formative Phase",
            "pct_range": (0.10, 0.30),
            "description": "Rapid tiller emergence, root system expansion, and leaf canopy establishment.",
            "water": "CRITICAL WATER PHASE: Tiller mortality spikes if water stress occurs. Furrow: 7-9 day intervals; Drip: 4-5 mm/day continuous schedule.",
            "nutrient": "Apply 40% N (100 kg/ha) in 2 equal splits (at 45 DAP and 75 DAP). In sandy soil, divide into 3 splits to prevent leaching.",
            "weed": "Mechanical inter-cultivation or hand weeding at 45 and 90 DAP; perform partial earthing up to bury weeds and support tiller anchors.",
            "pest": "Early shoot borer (Chilo infuscatellus): Install pheromone traps @ 10/ha; soil application of Chlorantraniliprole 0.4% GR @ 18.75 kg/ha or release Trichogramma chilonis egg parasitoid @ 50,000/ha."
        },
        {
            "name": "Grand Growth & Cane Elongation",
            "pct_range": (0.30, 0.75),
            "description": "Maximum internode elongation, stalk thickening, and biomass accumulation.",
            "water": "Maximum evapotranspiration period. Irrigate every 8-10 days in furrow; drip: 6-8 mm/day. Avoid severe moisture deficit.",
            "nutrient": "Apply remaining 50% N (125 kg/ha) and remaining 75% K2O (95 kg/ha) during full earthing-up at 120-150 DAP.",
            "weed": "Canopy shade smothers ground weeds; hand rogue climbers, ipomoea, and striga parasitic weeds.",
            "pest": "Top borer (Scirpophaga excerptalis) and Woolly aphid (Ceratovacuna lanigera): Conserve natural predators Micromus igorotus; spray Chlorpyrifos 20 EC @ 2 ml/L only if severe."
        },
        {
            "name": "Maturation & Ripening",
            "pct_range": (0.75, 1.0),
            "description": "Sucrose synthesis, accumulation in cane stalks, and drying of lower senescent leaves.",
            "water": "Gradually reduce irrigation frequency; COMPLETELY WITHHOLD irrigation 15-20 days before harvest to build juice brix and sucrose purity.",
            "nutrient": "ZERO nitrogen application. Late nitrogen promotes unwanted vegetative flushes and sharply degrades sugar recovery.",
            "weed": "Trash mulching between cane rows retains residual moisture and keeps field clean for harvesting crews.",
            "pest": "Rodent monitoring: Zinc phosphide 2% baiting along borders. Screen for Red Rot symptoms (spindle leaf drying)."
        }
    ],
    "maize": [
        {
            "name": "Seedling & Emergence",
            "pct_range": (0.0, 0.20),
            "description": "Seed germination, coleoptile emergence, and initial root system anchoring (V1 - V3).",
            "water": "Sow in moist seedbed. Provide 1st light irrigation at 5-7 DAS if topsoil dries out.",
            "nutrient": "Basal dose: 25% N (30 kg/ha), 100% P2O5 (60 kg/ha), 100% K2O (40 kg/ha) + 25 kg/ha Zinc Sulphate placed 5 cm beside and below the seed.",
            "weed": "Pre-emergence Atrazine 50% WP @ 1.0 - 1.25 kg a.i./ha in 500 L water within 48 hours of sowing.",
            "pest": "Fall Armyworm (Spodoptera frugiperda): Install pheromone traps @ 10/ha; seed treatment with Cyantraniliprole 19.8% + Thiamethoxam 19.8% FS (4 ml/kg seed)."
        },
        {
            "name": "Knee-High / Rapid Vegetative",
            "pct_range": (0.20, 0.45),
            "description": "Stem elongation, leaf collar emergence (V6 - V8), and tassel initiation inside whorl.",
            "water": "Critical moisture stage. Moisture stress stunts stem height. Irrigate every 8-10 days (furrow) or every 2-3 days (drip).",
            "nutrient": "Top-dress 50% N (60 kg/ha) as Urea side-dressed 10-12 cm away from plants before mechanical hoeing / earthing up.",
            "weed": "Inter-cultivation with blade harrow at 20-25 DAS, or post-emergence spray of Tembotrione 34.4% SC @ 120 ml/ha + surfactant at 20 DAS.",
            "pest": "Fall Armyworm whorl damage: Spray Neem seed kernel extract (NSKE 5%) or Emamectin benzoate 5% SG @ 0.4 g/L directed into central whorls."
        },
        {
            "name": "Tasseling & Silking",
            "pct_range": (0.45, 0.65),
            "description": "Tassel emergence, pollen shedding, silk emergence, and ovule fertilization.",
            "water": "MOST DROUGHT-SENSITIVE STAGE. Even 2-3 days of moisture stress reduces fertilization and grain count by 40-50%. Keep field moist.",
            "nutrient": "Top-dress remaining 25% N (30 kg/ha) at pre-tasseling stage to maximize ear length and kernel ovule retention.",
            "weed": "Dense leaf canopy shade prevents weed competition.",
            "pest": "Stem borer (Chilo partellus) and Maydis Leaf Blight: Spray Mancozeb 75 WP @ 2.5 g/L or Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1 ml/L if lesions appear."
        },
        {
            "name": "Grain Filling & Dough Stage",
            "pct_range": (0.65, 0.85),
            "description": "Kernel milk, soft dough, and hard dough development; starch deposition.",
            "water": "Irrigate at 8-10 day intervals. Avoid dry spells which cause loose shriveled kernel tips.",
            "nutrient": "Foliar spray of 1% 13:0:45 (Potassium nitrate) to enhance test weight and grain lustre.",
            "weed": "Rogue out off-type plants and diseased stalks.",
            "pest": "Cob borer and birds: Maintain field bird scares; inspect cob tips for ear rots."
        },
        {
            "name": "Physiological Maturity",
            "pct_range": (0.85, 1.0),
            "description": "Black layer formation at grain base, husk drying, and kernel moisture loss.",
            "water": "Withhold irrigation 10-12 days before harvest when husk turns papery straw-yellow.",
            "nutrient": "No fertilizer application required.",
            "weed": "Clean field edges for harvesting access.",
            "pest": "Harvest promptly when grain moisture reaches 20-22% to avoid post-maturity mould and weevil infestation."
        }
    ],
    "paddy": [
        {
            "name": "Nursery & Transplanting",
            "pct_range": (0.0, 0.20),
            "description": "Seed germination in nursery bed, seedling pulling at 21-25 days, and field transplanting (2-3 seedlings/hill).",
            "water": "Puddle field well; maintain 2-3 cm shallow water layer at transplanting. Avoid deep submergence of young seedlings.",
            "nutrient": "Incorporate FYM 10 t/ha or green manure (Dhaincha). Chemical basal: 50% N (50-60 kg/ha), 100% P2O5 (50-60 kg/ha), 50% K2O (25-30 kg/ha) + 25 kg/ha ZnSO4 (to prevent Khaira disease).",
            "weed": "Pre-emergence herbicide Pretilachlor 50% EC @ 1.5 L/ha or Pyrazosulfuron-ethyl 10% WP @ 200 g/ha applied at 3-5 DAT in 2-3 cm standing water.",
            "pest": "Seedling root dip in Pseudomonas fluorescens (10 g/L) for 30 minutes; monitor for Yellow Stem Borer egg masses."
        },
        {
            "name": "Active Tillering",
            "pct_range": (0.20, 0.40),
            "description": "Prolific tiller production, root system anchoring, and canopy coverage.",
            "water": "Practice Alternate Wetting and Drying (AWD) — allow water level to recede 5 cm below soil surface before re-flooding to 2-3 cm. Saves 25-30% irrigation water.",
            "nutrient": "Top-dress 25% N (25-30 kg/ha) as Urea mixed with neem cake (4:1 ratio) at 20-25 DAT.",
            "weed": "Operate cono-weeder or rotary weeder between rows at 20 and 40 DAT to incorporate weeds and aerate root zone.",
            "pest": "Brown Plant Hopper (BPH) and Stem Borer: Maintain 30 cm alleyways every 2-3 meters. Spray Chlorantraniliprole 18.5 SC @ 0.3 ml/L or Cartap hydrochloride 50 SP @ 2 g/L."
        },
        {
            "name": "Panicle Initiation & Booting",
            "pct_range": (0.40, 0.60),
            "description": "Spikelet differentiation inside flag leaf sheath and swollen boot development.",
            "water": "CRITICAL MOISTURE PERIOD: Maintain continuous standing water of 4-5 cm from panicle initiation to flowering. Water stress here induces spikelet sterility.",
            "nutrient": "Top-dress remaining 25% N (25-30 kg/ha) + remaining 50% K2O (25-30 kg/ha). Potash at panicle initiation strengthens straw, prevents lodging, and aids grain filling.",
            "weed": "Hand weeding of escaping grassy weeds (Echinochloa colona).",
            "pest": "Blast (Magnaporthe oryzae) and Sheath Blight: Spray Tricyclazole 75 WP @ 0.6 g/L or Trifloxystrobin 25% + Tebuconazole 50% WG @ 0.8 g/L."
        },
        {
            "name": "Flowering & Grain Filling",
            "pct_range": (0.60, 0.85),
            "description": "Anthesis, panicle emergence, pollination, milk stage, and dough development.",
            "water": "Maintain 2-3 cm shallow water until dough stage. Do not let soil crack.",
            "nutrient": "Foliar spray of 1% Potassium schoenite or DAP 1% to boost test weight and grain lustre.",
            "weed": "Clean field bunds to eliminate pest refuges.",
            "pest": "Rice earhead bug (Leptocorisa acuta): Dust Malathion 5% DP @ 25 kg/ha during early morning or spray Chlorpyrifos 20 EC @ 2 ml/L."
        },
        {
            "name": "Ripening & Harvesting",
            "pct_range": (0.85, 1.0),
            "description": "Grain hardens, moisture drops, panicles turn golden yellow.",
            "water": "DRAIN WATER COMPLETELY 10-12 days before harvest to facilitate uniform grain drying and mechanical combine movement.",
            "nutrient": "No fertilizer application.",
            "weed": "None.",
            "pest": "Harvest when 80-85% grains in panicles turn golden yellow and moisture reaches 20-22%."
        }
    ],
    "cotton": [
        {
            "name": "Germination & Seedling Phase",
            "pct_range": (0.0, 0.18),
            "description": "Seed germination, cotyledon opening, and primary taproot growth.",
            "water": "Pre-sowing irrigation to field capacity. Avoid flooding in heavy black soil which suffocates seedlings.",
            "nutrient": "Basal dose: 20% N (25 kg/ha), 100% P2O5 (60 kg/ha), 30% K2O (20 kg/ha) + 10 kg/ha Borax (Boron prevents flower bud shed).",
            "weed": "Pre-emergence Pendimethalin 30% EC @ 3.3 L/ha in 600 L water within 2 days of sowing.",
            "pest": "Early sucking pests (Thrips, Jassids, Aphids): Seed treatment with Imidacloprid 70 WS @ 7 g/kg seed; install yellow sticky traps @ 10/ha."
        },
        {
            "name": "Square Formation / Squaring",
            "pct_range": (0.18, 0.40),
            "description": "Sympodial branching and emergence of pyramidal flower buds (squares).",
            "water": "Furrow irrigation every 12-15 days or drip 2-3 mm/day. Moisture stress leads to heavy square drop.",
            "nutrient": "Top-dress 40% N (50 kg/ha) and 35% K2O (20 kg/ha) applied in bands 7-10 cm away from plant rows followed by earthing up.",
            "weed": "Inter-row bullock or tractor cultivation; hand weeding along crop row.",
            "pest": "Whitefly & Sucking complex: Spray Flonicamid 50 WG @ 0.3 g/L or Diafenthiuron 50 WP @ 1.2 g/L if Jassids exceed ETL (5 nymphs/leaf)."
        },
        {
            "name": "Peak Flowering & Boll Development",
            "pct_range": (0.40, 0.75),
            "description": "White/pink flower blooming, fertilization, and rapid boll expansion.",
            "water": "Peak water requirement. Drip: 4-6 mm/day; Furrow: 10-12 days interval. Moisture stress causes boll shedding.",
            "nutrient": "Top-dress remaining 40% N (50 kg/ha) and remaining 35% K2O (20 kg/ha). Foliar spray of 2% KNO3 (Potassium nitrate) twice at 15-day intervals prevents leaf reddening.",
            "weed": "Manual hand weeding of escaping tall weeds.",
            "pest": "Pink Bollworm (Pectinophora gossypiella): Install pheromone traps @ 5/ha; monitor rosette flowers; spray Profenofos 50 EC @ 2 ml/L or Chlorantraniliprole 18.5 SC @ 0.3 ml/L if rosette flowers > 10%."
        },
        {
            "name": "Boll Maturation & Bursting",
            "pct_range": (0.75, 1.0),
            "description": "Boll capsule desiccation, carpel splitting, and fluffy white cotton lint expansion.",
            "water": "TERMINATE IRRIGATION when 20-30% bolls burst open. Late watering stains lint and triggers vegetative re-growth.",
            "nutrient": "Zero nitrogen.",
            "weed": "Clean crop rows for manual picking.",
            "pest": "Pick clean seed cotton in sunny morning hours after dew evaporates; harvest in 3-4 pickings; store dry."
        }
    ],
    "groundnut": [
        {
            "name": "Germination & Seedling",
            "pct_range": (0.0, 0.20),
            "description": "Seed germination, radicle emergence, and seedling emergence with 4-5 leaves.",
            "water": "Sow in moist seedbed. Light red soils need 1 protective irrigation at 7-10 DAS if rain fails.",
            "nutrient": "Basal dose: 100% N (25 kg/ha starter N), 100% P2O5 (50 kg/ha), 100% K2O (40 kg/ha) + 10 kg/ha ZnSO4 + 5 kg/ha Borax. Inoculate seed with Rhizobium + PSB @ 10 g/kg seed.",
            "weed": "Pre-emergence Pendimethalin 30% EC @ 3.3 L/ha or Oxyfluorfen 23.5% EC @ 1.0 L/ha within 2 days of sowing.",
            "pest": "Collar rot and root rot: Seed treatment with Trichoderma viride @ 4 g/kg or Thiram + Carbendazim @ 2 g/kg seed."
        },
        {
            "name": "Vegetative & Branching",
            "pct_range": (0.20, 0.35),
            "description": "Primary and secondary branch production; bacterial nodule formation on roots.",
            "water": "Moderate moisture; sprinkler irrigation works best. Avoid over-watering to encourage deep root penetration.",
            "nutrient": "Rhizobium root nodules fix atmospheric nitrogen. Avoid excess chemical N.",
            "weed": "One inter-cultivation with blade harrow and hand weeding at 20-25 DAS.",
            "pest": "Leaf miner and Spodoptera: Install pheromone traps @ 10/ha; spray Neem oil 1500 ppm @ 5 ml/L."
        },
        {
            "name": "Flowering & Pegging (CRITICAL)",
            "pct_range": (0.35, 0.60),
            "description": "Yellow flower bloom, self-pollination, and downward gynophore (peg) elongation into soil.",
            "water": "MOST CRITICAL IRRIGATION STAGE: Soil must be loose and moist for peg penetration. Water stress reduces peg entry by 50-70%. Irrigate every 7-8 days.",
            "nutrient": "APPLY GYPSUM @ 500 kg/ha close to plant base (or 250 kg basal + 250 kg at 40-45 DAS). Gypsum provides Calcium (prevents 'pops' / empty pods) and Sulphur (boosts oil synthesis).",
            "weed": "CRITICAL WARNING: DO NOT disturb soil or perform inter-cultivation after pegging starts (after 40 DAS) to prevent snapping pegs. Hand weed only.",
            "pest": "Tikka Leaf Spot (Cercospora arachidicola): Spray Mancozeb 75 WP @ 2.5 g/L or Hexaconazole 5 EC @ 2 ml/L at first appearance of circular spots."
        },
        {
            "name": "Pod Development & Seed Filling",
            "pct_range": (0.60, 0.85),
            "description": "Underground pod enlargement, shell hardening, and kernel filling.",
            "water": "Maintain adequate moisture in top 15 cm soil. Waterlogging causes pod rot (Aspergillus flavus).",
            "nutrient": "Foliar spray of 0.5% FeSO4 + 0.1% Citric acid if lime-induced iron chlorosis (yellow upper leaves) appears in calcareous soils.",
            "weed": "Hand pulling of stray tall weeds.",
            "pest": "Rust (Puccinia arachidis): Spray Tebuconazole 25.9 EC @ 1 ml/L."
        },
        {
            "name": "Maturity & Harvesting",
            "pct_range": (0.85, 1.0),
            "description": "Vines yellow, pods mature with dark internal markings.",
            "water": "Stop irrigation 7-10 days before harvest. If soil is baked hard, give a light irrigation 2 days prior to facilitate pulling without leaving pods in ground.",
            "nutrient": "No fertilizer application.",
            "weed": "None.",
            "pest": "Harvest when 75-80% pods show dark brown to black inner shell markings and kernels have varietal tint."
        }
    ]
}

# Generic fallback stage template for other crops (wheat, tomato, potato, chickpea, etc.)
GENERIC_STAGE_BLUEPRINT = [
    {
        "name": "Establishment & Vegetative",
        "pct_range": (0.0, 0.35),
        "description": "Seedling emergence, root establishment, and active vegetative growth.",
        "water": "Provide regular moisture based on soil drying. Avoid standing water.",
        "nutrient": "Apply full P, K, and 50% N as basal dose along with recommended micronutrients.",
        "weed": "Timely pre-emergence herbicide or hand weeding within 20-30 DAS.",
        "pest": "Monitor for early sucking pests and damping-off; use certified seed."
    },
    {
        "name": "Flowering & Reproductive Phase",
        "pct_range": (0.35, 0.70),
        "description": "Bud formation, flowering, and fruit/grain initiation.",
        "water": "Critical moisture stage. Maintain optimal soil moisture to prevent flower drop.",
        "nutrient": "Top-dress remaining nitrogen in split applications; supplement micronutrients as needed.",
        "weed": "Keep crop canopy free of weed competition.",
        "pest": "Screen for fruit/pod borers and fungal blights; apply ICAR-recommended IPM measures."
    },
    {
        "name": "Maturity & Harvesting",
        "pct_range": (0.70, 1.0),
        "description": "Ripening, color development, and harvest preparation.",
        "water": "Withhold water 7-14 days prior to harvest to facilitate curing and transport.",
        "nutrient": "No late nitrogen.",
        "weed": "Clean field before harvest.",
        "pest": "Harvest at peak maturity indices; grade and store in clean ventilated storage."
    }
]


# ============================================================
# 3. SOIL SPECIFIC NUTRIENT ADJUSTMENTS
# ============================================================

SOIL_AGRONOMIC_PROPERTIES = {
    "black soil (regur / vertisol)": {
        "title": "Black Soil (Regur / Vertisol)",
        "npk_adjustment": "High clay content and high CEC; high phosphorus fixation. Apply full phosphorus 5-7 cm deep at basal; split nitrogen into 2-3 doses.",
        "drainage_note": "Prone to waterlogging; make broad-bed and furrows (BBF) or surface drainage channels to prevent root asphyxiation during heavy rains.",
        "micronutrient_emphasis": "Prone to Zinc and Iron chlorosis under high pH (> 8.0); apply ZnSO4 @ 25 kg/ha at basal.",
        "water_retention": "High water holding capacity; longer irrigation intervals permitted."
    },
    "red sandy loam": {
        "title": "Red Sandy Loam",
        "npk_adjustment": "Rapid leaching of nitrogen and potash; split N and K into 3-4 smaller split doses rather than heavy basal application.",
        "drainage_note": "Well-drained to somewhat excessively drained; crusting risk on drying.",
        "micronutrient_emphasis": "Often deficient in Boron and Zinc; incorporate 10-15 tonnes FYM/ha to build organic matter and CEC.",
        "water_retention": "Moderate to low water retention; shorter, more frequent irrigation cycles recommended."
    },
    "loamy soil": {
        "title": "Loamy Soil",
        "npk_adjustment": "Balanced texture and excellent nutrient holding capacity; standard ICAR split doses optimal.",
        "drainage_note": "Well drained with ideal aeration; minimal structural problems.",
        "micronutrient_emphasis": "General micronutrient maintenance as per soil test.",
        "water_retention": "Balanced retention; standard FAO-56 irrigation intervals."
    },
    "alluvial soil": {
        "title": "Alluvial Soil",
        "npk_adjustment": "High inherent fertility and responsive to balanced fertilization; standard split application.",
        "drainage_note": "Moderately well drained fertile flood plain.",
        "micronutrient_emphasis": "Intensive cropping requires Zinc (25 kg/ha ZnSO4) and Sulphur.",
        "water_retention": "High available water capacity."
    },
    "clay loam": {
        "title": "Clay Loam",
        "npk_adjustment": "Good nutrient retention; apply P and K as basal with split nitrogen.",
        "drainage_note": "Avoid cultivation when wet to prevent hardpan compaction.",
        "micronutrient_emphasis": "Zinc and Iron as needed.",
        "water_retention": "High retention."
    },
    "laterite soil": {
        "title": "Laterite Soil",
        "npk_adjustment": "Acidic pH (5.0-6.0), high iron and aluminum oxides; high phosphorus fixation. Use Rock phosphate or SSP; apply agricultural lime @ 2-3 t/ha based on soil test.",
        "drainage_note": "Excessively drained; prone to surface crusting and nutrient runoff.",
        "micronutrient_emphasis": "Deficient in Boron, Calcium, and Magnesium; apply Borax @ 10 kg/ha and Gypsum.",
        "water_retention": "Low water retention; requires mulching and organic amendments."
    }
}


# ============================================================
# 4. TIMELINE & REPORT GENERATION ENGINE
# ============================================================

# Auto-register extended ICAR crop profiles (turmeric, onion, ginger, chilli, etc.)
for _k, _prof in EXTENDED_ICAR_CROP_PROFILES.items():
    if _k not in CROP_VARIETY_CATALOGUE:
        CROP_VARIETY_CATALOGUE[_k] = _prof.get("varieties", [])
    if _k not in CROP_STAGE_BLUEPRINTS and "stages" in _prof:
        CROP_STAGE_BLUEPRINTS[_k] = _prof["stages"]

# Auto-register additional ICAR & State Agricultural University varieties
try:
    from extended_crop_varieties import EXTENDED_CROP_VARIETIES
    for _k, _vars in EXTENDED_CROP_VARIETIES.items():
        if _k not in CROP_VARIETY_CATALOGUE:
            CROP_VARIETY_CATALOGUE[_k] = list(_vars)
        else:
            _existing_ids = {v.get("id") for v in CROP_VARIETY_CATALOGUE[_k]}
            for _v in _vars:
                if _v.get("id") not in _existing_ids:
                    CROP_VARIETY_CATALOGUE[_k].append(_v)
except Exception as _e:
    pass


def get_crop_varieties(crop_key):
    """
    Returns verified ICAR / SAU varieties for any crop key, handling
    aliases (e.g. rice -> paddy, corn -> maize, peanut -> groundnut).
    Never returns an empty list for any supported Indian crop.
    """
    k = (crop_key or "").strip().lower()
    if k in CROP_VARIETY_CATALOGUE and CROP_VARIETY_CATALOGUE[k]:
        return CROP_VARIETY_CATALOGUE[k]

    if k in EXTENDED_ICAR_CROP_PROFILES and EXTENDED_ICAR_CROP_PROFILES[k].get("varieties"):
        return EXTENDED_ICAR_CROP_PROFILES[k]["varieties"]

    alias_map = {
        "rice": "paddy", "dhan": "paddy", "bhatta": "paddy",
        "corn": "maize", "makka": "maize", "cholam": "maize",
        "peanut": "groundnut", "moongphali": "groundnut", "shenga": "groundnut",
        "gram": "chickpea", "bengal gram": "chickpea", "bengal_gram": "chickpea", "chana": "chickpea", "kadale": "chickpea",
        "sorghum": "jowar", "jola": "jowar",
        "pearl millet": "bajra", "pearl_millet": "bajra", "sajje": "bajra",
        "finger millet": "ragi", "finger_millet": "ragi", "mandua": "ragi",
        "haldi": "turmeric", "arishina": "turmeric", "pasupu": "turmeric",
        "adrak": "ginger", "shunti": "ginger", "allam": "ginger",
        "mirchi": "chilli", "menasinakai": "chilli", "chillies": "chilli", "pepper_chilli": "chilli",
        "pyaaz": "onion", "ullagaddi": "onion", "eerulli": "onion",
        "lahsun": "garlic", "bellulli": "garlic", "veluthulli": "garlic",
        "sarson": "mustard", "sasive": "mustard", "rai": "mustard",
        "tur": "redgram", "arhar": "redgram", "pigeonpea": "redgram", "togari": "redgram",
        "moong": "greengram", "mung": "greengram", "hesaru": "greengram",
        "urad": "blackgram", "uddu": "blackgram",
        "soya": "soybean",
        "ganna": "sugarcane", "kabbu": "sugarcane",
        "kapas": "cotton", "hatti": "cotton",
        "kela": "banana", "bale": "banana",
        "alu": "potato", "aloo": "potato", "urulaikizhangu": "potato",
        "tamatar": "tomato", "thakkali": "tomato",
        "gehun": "wheat", "godhi": "wheat",
        "jao": "barley",
        "seb": "apple", "sebu": "apple",
        "aam": "mango", "mavu": "mango",
        "dalimb": "pomegranate", "anar": "pomegranate", "dalimba": "pomegranate",
        "angoor": "grapes", "drakshi": "grapes",
        "papita": "papaya", "pappayi": "papaya",
        "baingan": "brinjal", "eggplant": "brinjal", "badanekai": "brinjal",
        "bhendi": "okra", "bhindi": "okra", "bendekai": "okra", "ladies finger": "okra",
        "patta gobhi": "cabbage", "kobi": "cabbage",
        "phool gobhi": "cauliflower", "hookosu": "cauliflower",
        "tarbooz": "watermelon", "kallangadi": "watermelon",
        "gajar": "carrot",
        "amrood": "guava", "seebe": "guava", "perakka": "guava",
        "supari": "arecanut", "adike": "arecanut",
        "nariyal": "coconut", "thengu": "coconut", "kobbari": "coconut",
        "elaichi": "cardamom", "yelakki": "cardamom",
        "chai": "tea",
        "kaapi": "coffee",
        "surajmukhi": "sunflower",
        "black_pepper": "pepper", "black pepper": "pepper", "kali mirch": "pepper", "kari menasu": "pepper"
    }
    for alias, target in alias_map.items():
        if alias == k or alias in k or k in alias:
            if target in CROP_VARIETY_CATALOGUE and CROP_VARIETY_CATALOGUE[target]:
                return CROP_VARIETY_CATALOGUE[target]
            if target in EXTENDED_ICAR_CROP_PROFILES and EXTENDED_ICAR_CROP_PROFILES[target].get("varieties"):
                return EXTENDED_ICAR_CROP_PROFILES[target]["varieties"]

    for cat_k, v_list in CROP_VARIETY_CATALOGUE.items():
        if cat_k in k or k in cat_k:
            return v_list

    for ext_k, ext_val in EXTENDED_ICAR_CROP_PROFILES.items():
        if ext_k in k or k in ext_k:
            return ext_val.get("varieties", [])

    # Dynamic lookup via dynamic_crop_resolver for uncatalogued crops
    try:
        from dynamic_crop_resolver import resolve_dynamic_crop_guide
        dyn = resolve_dynamic_crop_guide(k)
        if dyn and dyn.get("varieties"):
            return dyn["varieties"]
    except Exception:
        pass

    # Fallback to sugarcane if unknown
    return CROP_VARIETY_CATALOGUE.get("sugarcane", [])


def calculate_crop_management_timeline(
    crop_key,
    variety_id=None,
    state_name="Karnataka",
    district="Mandya",
    soil_type="Black Soil (Regur / Vertisol)",
    planting_date_str=None,
    irrigation_source="Borewell",
    irrigation_method="Drip / Micro-Irrigation",
    area=1.0,
    area_unit="acre"
):
    """
    Computes a scientifically verified, dated crop-management timeline.
    Integrates ICAR/SAU datasets with variety duration, soil-specific nutrient rules,
    and irrigation methods.
    """
    crop_key = (crop_key or "").strip().lower()
    # Check if in dynamic extended profiles (e.g. Turmeric, Mango, Apple, etc.)
    if crop_key in EXTENDED_ICAR_CROP_PROFILES and crop_key not in CROP_VARIETY_CATALOGUE:
        ext = EXTENDED_ICAR_CROP_PROFILES[crop_key]
        CROP_VARIETY_CATALOGUE[crop_key] = ext["varieties"]
        CROP_STAGE_BLUEPRINTS[crop_key] = ext["stages"]

    if crop_key not in CROP_VARIETY_CATALOGUE:
        # Alias lookup
        for k in CROP_VARIETY_CATALOGUE:
            if crop_key in k or k in crop_key:
                crop_key = k
                break

    if crop_key not in CROP_VARIETY_CATALOGUE:
        try:
            from dynamic_crop_resolver import resolve_dynamic_crop_guide
            dyn = resolve_dynamic_crop_guide(crop_key)
            if dyn and dyn.get("key") in CROP_VARIETY_CATALOGUE:
                crop_key = dyn["key"]
        except Exception:
            pass

    if crop_key not in CROP_VARIETY_CATALOGUE:
        crop_key = "sugarcane"

    # Retrieve verified Indian crop calendar details
    cal_info = None
    try:
        from indian_crop_calendar_dataset import get_crop_calendar_info, validate_sowing_date
        cal_info = get_crop_calendar_info(crop_key)
    except Exception:
        cal_info = None

    # Parse planting date
    today = date.today()
    if planting_date_str:
        try:
            planting_date = datetime.strptime(planting_date_str.strip(), "%Y-%m-%d").date()
        except Exception:
            planting_date = today
    elif cal_info and cal_info.get("optimal_sowing_date"):
        try:
            planting_date = datetime.strptime(cal_info["optimal_sowing_date"], "%Y-%m-%d").date()
        except Exception:
            planting_date = today
    else:
        planting_date = today

    # Variety lookup
    varieties = get_crop_varieties(crop_key)
    selected_variety = None
    if variety_id:
        v_clean = variety_id.strip().lower()
        for v in varieties:
            if v["id"].lower() == v_clean or v_clean in v["name"].lower():
                selected_variety = v
                break
    if not selected_variety and varieties:
        selected_variety = varieties[0]

    duration_days = selected_variety.get("duration_days", 120) if selected_variety else 120

    # Area conversions
    try:
        area_val = float(area) if area else 1.0
        if area_val <= 0:
            area_val = 1.0
    except Exception:
        area_val = 1.0

    area_unit_clean = "acre" if "acre" in str(area_unit).lower() else "ha"
    area_ha = area_val * 0.404686 if area_unit_clean == "acre" else area_val

    # Sowing window evaluation against ICAR guidelines & Indian Crop Calendar
    planting_month = planting_date.month
    cal_val = None
    try:
        from indian_crop_calendar_dataset import validate_sowing_date
        cal_val = validate_sowing_date(crop_key, planting_date.strftime("%Y-%m-%d"))
    except Exception:
        pass

    if cal_val:
        if cal_val.get("is_in_season"):
            sowing_status = "Optimal ICAR Sowing Window"
            sowing_status_type = "optimal"
            sowing_note = cal_val.get("message", "Planting date aligns with verified Indian sowing window.")
        else:
            sowing_status = "⚠️ Off-Season Alert"
            sowing_status_type = "caution"
            sowing_note = cal_val.get("warning", "Planting date is outside the recommended seasonal window in India.")
    else:
        sowing_status = "Optimal ICAR Sowing Window"
        sowing_status_type = "optimal"
        sowing_note = "Your planting date falls within the recommended ICAR seasonal window for this crop and variety."

        matched_window = None
        if selected_variety and "sowing_windows" in selected_variety:
            for w in selected_variety["sowing_windows"]:
                if planting_month in w["months"]:
                    matched_window = w
                    break
            if not matched_window:
                sowing_status = "Off-Season / Transition Planting"
                sowing_status_type = "caution"
                windows_str = ", ".join([w["window"] for w in selected_variety.get("sowing_windows", [])])
                sowing_note = f"Documented ICAR sowing windows for {selected_variety['name']}: {windows_str}. Off-season planting may require intensive moisture monitoring and pest vigilance."

    # Soil-specific adjustment lookup
    soil_key = (soil_type or "").strip().lower()
    soil_adj = None
    for k, v in SOIL_AGRONOMIC_PROPERTIES.items():
        if k in soil_key or soil_key in k:
            soil_adj = v
            break
    if not soil_adj:
        soil_adj = SOIL_AGRONOMIC_PROPERTIES["loamy soil"]

    # Growth stages blueprint
    blueprint = CROP_STAGE_BLUEPRINTS.get(crop_key, GENERIC_STAGE_BLUEPRINT)
    growth_stages = []

    for stage_def in blueprint:
        p_start, p_end = stage_def["pct_range"]
        das_start = int(round(p_start * duration_days))
        das_end = int(round(p_end * duration_days))
        s_date = planting_date + timedelta(days=das_start)
        e_date = planting_date + timedelta(days=das_end)

        # Adapt irrigation guidance to farmer's method
        irrig_text = stage_def["water"]
        method_lower = (irrigation_method or "").lower()
        if "drip" in method_lower:
            irrig_text = f"💧 DRIP SCHEDULE: {irrig_text} Apply water at 2-3 day intervals based on crop evapotranspiration. Soluble fertigation can be applied weekly."
        elif "sprinkler" in method_lower:
            irrig_text = f"💧 SPRINKLER SCHEDULE: {irrig_text} Irrigate early morning or calm evening (wind < 12 km/h). Avoid sprinkling during open flowering."
        elif "furrow" in method_lower:
            irrig_text = f"💧 FURROW SCHEDULE: {irrig_text} Irrigate through ridge-and-furrow channels at 8-12 day intervals."
        elif "flood" in method_lower or "basin" in method_lower:
            irrig_text = f"💧 BASIN / FLOOD: {irrig_text} Avoid over-ponding; ensure proper surface runoff drainage."
        elif "rainfed" in method_lower:
            irrig_text = f"💧 RAINFED: {irrig_text} Conserve soil moisture through mulching; provide life-saving supplemental irrigation if dry spell exceeds 10 days."

        growth_stages.append({
            "name": stage_def["name"],
            "das_start": das_start,
            "das_end": das_end,
            "start_date": s_date.strftime("%Y-%m-%d"),
            "end_date": e_date.strftime("%Y-%m-%d"),
            "start_formatted": s_date.strftime("%d %b"),
            "end_formatted": e_date.strftime("%d %b"),
            "start_formatted_full": s_date.strftime("%d %b %Y"),
            "end_formatted_full": e_date.strftime("%d %b %Y"),
            "duration_days": das_end - das_start,
            "description": stage_def["description"],
            "irrigation": irrig_text,
            "nutrient": stage_def["nutrient"],
            "weed": stage_def["weed"],
            "pest": stage_def["pest"]
        })

    # Expected Harvest Window
    harvest_start = planting_date + timedelta(days=duration_days - 5)
    harvest_end = planting_date + timedelta(days=duration_days + 10)

    # General requirement baselines
    from features import FERTILIZER_REFERENCE
    gen_req = FERTILIZER_REFERENCE.get(crop_key, {}).get("general_requirement", {"N": 120, "P": 60, "K": 60})
    n_ha = gen_req.get("N", 120)
    p_ha = gen_req.get("P", 60)
    k_ha = gen_req.get("K", 60)

    plot_n = round(n_ha * area_ha, 1)
    plot_p = round(p_ha * area_ha, 1)
    plot_k = round(k_ha * area_ha, 1)

    # Fertilizer bags calculation (50 kg bags)
    # Urea (46% N), DAP (18% N, 46% P2O5), MOP (60% K2O), SSP (16% P2O5)
    dap_plot_kg = round(plot_p / 0.46, 1) if plot_p > 0 else 0
    dap_bags = round(dap_plot_kg / 50.0, 1)
    n_from_dap = dap_plot_kg * 0.18
    rem_n = max(0.0, plot_n - n_from_dap)
    urea_plot_kg = round(rem_n / 0.46, 1) if rem_n > 0 else 0
    urea_bags = round(urea_plot_kg / 50.0, 1)
    mop_plot_kg = round(plot_k / 0.60, 1) if plot_k > 0 else 0
    mop_bags = round(mop_plot_kg / 50.0, 1)

    return {
        "crop_key": crop_key,
        "crop_name": crop_key.replace("_", " ").title(),
        "variety": selected_variety,
        "farmer_inputs": {
            "state": state_name,
            "district": district,
            "soil_type": soil_type,
            "planting_date": planting_date.strftime("%Y-%m-%d"),
            "planting_date_formatted": planting_date.strftime("%d %B"),
            "planting_date_full": planting_date.strftime("%d %b %Y"),
            "irrigation_source": irrigation_source,
            "irrigation_method": irrigation_method,
            "area": area_val,
            "area_unit": area_unit_clean,
            "area_ha": round(area_ha, 3)
        },
        "sowing_status": {
            "status": sowing_status,
            "type": sowing_status_type,
            "note": sowing_note
        },
        "seasonal_validation": cal_val,
        "calendar_info": cal_info,
        "soil_adaptation": soil_adj,
        "growth_stages": growth_stages,
        "harvest_window": {
            "start_date": harvest_start.strftime("%Y-%m-%d"),
            "end_date": harvest_end.strftime("%Y-%m-%d"),
            "start_formatted": harvest_start.strftime("%d %b"),
            "end_formatted": harvest_end.strftime("%d %b"),
            "start_formatted_full": harvest_start.strftime("%d %b %Y"),
            "end_formatted_full": harvest_end.strftime("%d %b %Y"),
            "duration_days": duration_days
        },
        "npk_summary": {
            "target_per_ha": {"N": n_ha, "P": p_ha, "K": k_ha},
            "target_plot": {"N": plot_n, "P": plot_p, "K": plot_k},
            "fertilizer_products": [
                {"name": "Urea (46% N)", "kg": urea_plot_kg, "bags_50kg": urea_bags, "note": "Primary nitrogen top-dress"},
                {"name": "DAP (18:46:0)", "kg": dap_plot_kg, "bags_50kg": dap_bags, "note": "Supplies phosphorus & basal nitrogen"},
                {"name": "MOP (60% K2O)", "kg": mop_plot_kg, "bags_50kg": mop_bags, "note": "Potash for strength and drought resilience"}
            ]
        },
        "source": selected_variety.get("source", "ICAR & State Agricultural Universities"),
        "disclaimer": (
            "This crop management plan and input schedule is derived from verified agronomic packages "
            "published by ICAR institutes and State Agricultural Universities. Actual field requirements "
            "depend on your local soil testing report, pest pressure, and seasonal rainfall."
        )
    }


def generate_management_pdf(timeline_data):
    """
    Generates an official, publication-quality A4 PDF report using ReportLab.
    Returns bytes buffer.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=24,
        rightMargin=24,
        topMargin=24,
        bottomMargin=24
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "HeaderTitle",
        parent=styles["Normal"],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#1b5e20"),
        fontName="Helvetica-Bold"
    )
    subtitle_style = ParagraphStyle(
        "HeaderSub",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#455a64")
    )
    sec_title = ParagraphStyle(
        "SecTitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#1b5e20"),
        fontName="Helvetica-Bold",
        spaceBefore=6,
        spaceAfter=4
    )
    th_style = ParagraphStyle(
        "TH",
        parent=styles["Normal"],
        fontSize=7.5,
        leading=9.5,
        textColor=colors.white,
        fontName="Helvetica-Bold"
    )
    td_bold = ParagraphStyle(
        "TDBold",
        parent=styles["Normal"],
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#1b5e20"),
        fontName="Helvetica-Bold"
    )
    td_style = ParagraphStyle(
        "TD",
        parent=styles["Normal"],
        fontSize=7,
        leading=9.5,
        textColor=colors.HexColor("#263238")
    )
    disclaimer_style = ParagraphStyle(
        "Disc",
        parent=styles["Normal"],
        fontSize=6.5,
        leading=8.5,
        textColor=colors.HexColor("#78909c")
    )

    story = []

    # Title Banner
    story.append(Paragraph("SMART AGRICULTURE • ICAR & SAU SCIENTIFIC CROP ADVISORY", title_style))
    story.append(Paragraph("Verified Crop-Management Timeline, Growth Stages & Soil-Specific Input Plan", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2e7d32"), spaceBefore=4, spaceAfter=8))

    # Section 1: Farmer & Field Profile
    inp = timeline_data.get("farmer_inputs", {})
    var = timeline_data.get("variety", {})
    sow = timeline_data.get("sowing_status", {})
    harv = timeline_data.get("harvest_window", {})

    farmer_table_data = [
        [
            Paragraph("Crop & Variety", th_style),
            Paragraph(f"<b>{timeline_data.get('crop_name')}</b> — {var.get('name', 'Standard Variety')}", td_style),
            Paragraph("Location", th_style),
            Paragraph(f"{inp.get('district', 'District')}, {inp.get('state', 'State')}", td_style)
        ],
        [
            Paragraph("Breeder / Source", th_style),
            Paragraph(var.get("source", "ICAR / SAU"), td_style),
            Paragraph("Soil Type", th_style),
            Paragraph(inp.get("soil_type", "Black Soil"), td_style)
        ],
        [
            Paragraph("Planting Date", th_style),
            Paragraph(f"<b>{inp.get('planting_date_formatted')}</b>", td_style),
            Paragraph("Plot Area", th_style),
            Paragraph(f"{inp.get('area')} {inp.get('area_unit')} ({inp.get('area_ha')} ha)", td_style)
        ],
        [
            Paragraph("Irrigation Mode", th_style),
            Paragraph(f"{inp.get('irrigation_method')} ({inp.get('irrigation_source')})", td_style),
            Paragraph("Expected Harvest", th_style),
            Paragraph(f"<b>{harv.get('start_formatted')} – {harv.get('end_formatted')}</b> ({harv.get('duration_days')} days)", td_style)
        ]
    ]

    t_profile = Table(farmer_table_data, colWidths=[90, 185, 90, 182])
    t_profile.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#2e7d32")),
        ('BACKGROUND', (2,0), (2,-1), colors.HexColor("#2e7d32")),
        ('BACKGROUND', (1,0), (1,-1), colors.HexColor("#f1f8e9")),
        ('BACKGROUND', (3,0), (3,-1), colors.HexColor("#f1f8e9")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#c8e6c9")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_profile)

    # Sowing status note
    story.append(Spacer(1, 4))
    story.append(Paragraph(f"<b>Sowing Window Status:</b> {sow.get('status')} — {sow.get('note')}", td_style))
    story.append(Spacer(1, 6))

    # Section 2: Soil-Specific Management Strategy
    story.append(Paragraph("Soil-Specific Nutrient & Water Management Adaptation", sec_title))
    soil_adj = timeline_data.get("soil_adaptation", {})
    soil_table_data = [
        [Paragraph("Soil Group", th_style), Paragraph(soil_adj.get("title", "Standard Loam"), td_bold)],
        [Paragraph("Nutrient Strategy", th_style), Paragraph(soil_adj.get("npk_adjustment", ""), td_style)],
        [Paragraph("Drainage & Structure", th_style), Paragraph(soil_adj.get("drainage_note", ""), td_style)],
        [Paragraph("Micronutrient Need", th_style), Paragraph(soil_adj.get("micronutrient_emphasis", ""), td_style)]
    ]
    t_soil = Table(soil_table_data, colWidths=[110, 437])
    t_soil.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#388e3c")),
        ('BACKGROUND', (1,0), (1,-1), colors.HexColor("#fafafa")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#c8e6c9")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_soil)
    story.append(Spacer(1, 6))

    # Section 3: Dated Crop Management Timeline
    story.append(Paragraph("Scientifically Verified Growth Stages & Dated Action Timeline", sec_title))
    stage_rows = [
        [
            Paragraph("Stage & Dates", th_style),
            Paragraph("Growth Description", th_style),
            Paragraph("Water & Irrigation", th_style),
            Paragraph("Fertilizer & Nutrients", th_style),
            Paragraph("Weed & Pest Control", th_style)
        ]
    ]

    for stg in timeline_data.get("growth_stages", []):
        stage_cell = f"<b>{stg['name']}</b><br/><font color='#1b5e20'>{stg['start_formatted']}<br/>to {stg['end_formatted']}</font><br/><font color='#78909c' size='6'>DAS {stg['das_start']}-{stg['das_end']}</font>"
        wp_cell = f"<b>Weed:</b> {stg['weed']}<br/><b>Pest/IPM:</b> {stg['pest']}"
        stage_rows.append([
            Paragraph(stage_cell, td_style),
            Paragraph(stg['description'], td_style),
            Paragraph(stg['irrigation'], td_style),
            Paragraph(stg['nutrient'], td_style),
            Paragraph(wp_cell, td_style)
        ])

    t_stages = Table(stage_rows, colWidths=[90, 105, 110, 120, 122])
    t_stages.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1b5e20")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#c8e6c9")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f9fbf9")]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(t_stages)
    story.append(Spacer(1, 6))

    # Section 4: Fertilizer Split & Stoichiometric Product Summary
    story.append(Paragraph("Fertilizer Quantity & 50 kg Bag Recommendation for Your Plot", sec_title))
    npk_s = timeline_data.get("npk_summary", {})
    t_ha = npk_s.get("target_per_ha", {})
    t_plot = npk_s.get("target_plot", {})

    fert_rows = [
        [
            Paragraph("Fertilizer Product", th_style),
            Paragraph("Total Plot Kg", th_style),
            Paragraph("50 kg Bags", th_style),
            Paragraph("Agronomic Role & Application Window", th_style)
        ]
    ]
    for p in npk_s.get("fertilizer_products", []):
        fert_rows.append([
            Paragraph(f"<b>{p['name']}</b>", td_style),
            Paragraph(f"{p['kg']} kg", td_style),
            Paragraph(f"<b>{p['bags_50kg']} bags</b>", td_bold),
            Paragraph(p['note'], td_style)
        ])

    t_fert = Table(fert_rows, colWidths=[120, 80, 80, 267])
    t_fert.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2e7d32")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#c8e6c9")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f1f8e9")]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_fert)
    story.append(Spacer(1, 6))

    # Section 5: Sources & Formal Disclaimer
    story.append(Paragraph(f"<b>Source Citations:</b> {timeline_data.get('source')} • ICAR-UPAg • State Agriculture Dept Package of Practices.", disclaimer_style))
    story.append(Paragraph(f"<b>Disclaimer:</b> {timeline_data.get('disclaimer')}", disclaimer_style))

    doc.build(story)
    return buffer.getvalue()
