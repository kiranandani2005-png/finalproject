"""
Extended ICAR & State Agricultural University Crop Varieties Dataset
====================================================================
Comprehensive scientific repository of verified Indian crop varieties,
sourced directly from ICAR institutes, AICRPs, and State Agricultural Universities
(UAS Bangalore, UAS Dharwad, TNAU, PAU Ludhiana, PJTSAU, ANGRAU, MPKV Rahuri, IIHR, IIPR).
"""

EXTENDED_CROP_VARIETIES = {
    "paddy": [
        {
            "id": "cr_dhan_310",
            "name": "CR Dhan 310 (High Protein)",
            "type": "Nutritionally Enhanced High Protein Rice",
            "source": "ICAR - National Rice Research Institute (NRRI) Cuttack",
            "duration_days": 125,
            "duration_text": "120 - 125 days (Medium Early)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 15"}
            ],
            "yield_potential": "45 - 50 quintals/ha",
            "recommended_soils": ["Clay Loam", "Alluvial Soil", "Black Soil"],
            "states": ["Odisha", "Madhya Pradesh", "Uttar Pradesh", "Bihar"],
            "key_traits": "Grain contains 10.3% protein (vs standard 7-8%), medium slender grain, tolerant to stem borer.",
            "spacing": "20 cm x 15 cm"
        },
        {
            "id": "rnr_15048",
            "name": "RNR 15048 (Telangana Sona)",
            "type": "Low Glycemic Index (GI 51.5) Superfine Grain",
            "source": "PJTSAU Hyderabad",
            "duration_days": 125,
            "duration_text": "120 - 125 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 25"},
                {"name": "Rabi Season", "months": [11, 12], "window": "Nov 15 - Dec 20"}
            ],
            "yield_potential": "60 - 65 quintals/ha",
            "recommended_soils": ["Clay Loam", "Red Sandy Loam", "Black Soil"],
            "states": ["Telangana", "Andhra Pradesh", "Karnataka", "Tamil Nadu", "Maharashtra"],
            "key_traits": "Documented Low GI (51.5) beneficial for diabetic diets, blast resistant, high market price.",
            "spacing": "15 cm x 15 cm"
        },
        {
            "id": "mtu_1010",
            "name": "MTU 1010 (Cottondora Sannalu)",
            "type": "Short Duration High-Yielding Commercial Rice",
            "source": "ANGRAU - Regional Agricultural Research Station Maruteru",
            "duration_days": 115,
            "duration_text": "110 - 115 days (Early Maturity)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 10 - Jul 15"},
                {"name": "Rabi Season", "months": [11, 12], "window": "Nov 15 - Dec 15"}
            ],
            "yield_potential": "55 - 65 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Clay Loam", "Delta Lowland"],
            "states": ["Andhra Pradesh", "Telangana", "Odisha", "West Bengal", "Chhattisgarh"],
            "key_traits": "Short bold lustrous grain, resistant to BPH (Brown Planthopper), very responsive to NPK.",
            "spacing": "15 cm x 15 cm"
        },
        {
            "id": "pusa_1718",
            "name": "Pusa Basmati 1718",
            "type": "Bacterial Blight Resistant Improved Basmati",
            "source": "ICAR - Indian Agricultural Research Institute (IARI) New Delhi",
            "duration_days": 138,
            "duration_text": "135 - 140 days",
            "sowing_windows": [
                {"name": "Kharif Nursery", "months": [6, 7], "window": "Jun 15 - Jul 05"}
            ],
            "yield_potential": "50 - 58 quintals/ha",
            "recommended_soils": ["Alluvial Loam", "Clay Loam"],
            "states": ["Punjab", "Haryana", "Western Uttar Pradesh", "Uttarakhand"],
            "key_traits": "Near-isogenic line of PB 1121 with Xa13 & xa21 genes; completely prevents Bacterial Leaf Blight; exceptional elongation on cooking.",
            "spacing": "20 cm x 15 cm"
        },
        {
            "id": "rajendra_kasturi",
            "name": "Rajendra Kasturi",
            "type": "Semi-Dwarf Aromatic Scented Rice",
            "source": "RPCAU Pusa Samastipur",
            "duration_days": 130,
            "duration_text": "125 - 130 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 10"}
            ],
            "yield_potential": "40 - 45 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil"],
            "states": ["Bihar", "Eastern Uttar Pradesh", "Jharkhand"],
            "key_traits": "Subtle rich aroma, non-lodging erect culms, resistant to gall midge and leaf blast.",
            "spacing": "20 cm x 15 cm"
        },
        {
            "id": "jyothi_ptb39",
            "name": "Jyothi (PTB 39)",
            "type": "Red Kernel High-Yielding Commercial Rice",
            "source": "Kerala Agricultural University (KAU) Pattambi",
            "duration_days": 120,
            "duration_text": "115 - 120 days",
            "sowing_windows": [
                {"name": "Virippu (Autumn)", "months": [4, 5], "window": "Apr 15 - May 31"},
                {"name": "Mundakan (Winter)", "months": [8, 9], "window": "Aug 15 - Sep 15"}
            ],
            "yield_potential": "50 - 55 quintals/ha",
            "recommended_soils": ["Laterite Soil", "Coastal Alluvium", "Red Sandy Loam"],
            "states": ["Kerala", "Karnataka (Coastal & Malnad)", "Goa"],
            "key_traits": "Red parboiled table rice benchmark, high iron, non-shattering panicles, tolerant to gall midge.",
            "spacing": "15 cm x 10 cm"
        }
    ],
    "wheat": [
        {
            "id": "dbw_222",
            "name": "DBW 222 (Karan Narendra)",
            "type": "High-Yielding Lodging-Resistant Wheat",
            "source": "ICAR - Indian Institute of Wheat and Barley Research (IIWBR) Karnal",
            "duration_days": 143,
            "duration_text": "140 - 145 days",
            "sowing_windows": [
                {"name": "Timely Sown Irrigated", "months": [10, 11], "window": "Oct 25 - Nov 15"}
            ],
            "yield_potential": "65 - 82 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Clay Loam", "Loamy Soil"],
            "states": ["Punjab", "Haryana", "Delhi", "Rajasthan", "Western Uttar Pradesh"],
            "key_traits": "Stout thick stems resistant to lodging; highly resistant to stripe rust and leaf rust; superior chapati quality score (7.5/10).",
            "spacing": "20 cm row-to-row"
        },
        {
            "id": "dbw_303",
            "name": "DBW 303 (Karan Vaishnavi)",
            "type": "Early Sown Super High Yield Potential Wheat",
            "source": "ICAR - IIWBR Karnal",
            "duration_days": 150,
            "duration_text": "145 - 152 days",
            "sowing_windows": [
                {"name": "Early Sown Irrigated", "months": [10, 11], "window": "Oct 20 - Nov 05"}
            ],
            "yield_potential": "70 - 85 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Deep Loamy Soil"],
            "states": ["Punjab", "Haryana", "Western UP", "Rajasthan", "Jammu"],
            "key_traits": "Record yield potential under early sowing; 12.1% protein content; high resistance to yellow rust and Karnal bunt.",
            "spacing": "20 cm row-to-row"
        },
        {
            "id": "sharbati_c306",
            "name": "Sharbati (C 306)",
            "type": "Traditional Premium Chapati Wheat (Rainfed Specialist)",
            "source": "ICAR - AICRP on Wheat & PAU",
            "duration_days": 135,
            "duration_text": "130 - 140 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [10, 11], "window": "Oct 15 - Nov 15"}
            ],
            "yield_potential": "35 - 45 quintals/ha (Rainfed / Limited Irrigation)",
            "recommended_soils": ["Black Soil (Vertisol)", "Sandy Loam", "Alluvial Soil"],
            "states": ["Madhya Pradesh", "Rajasthan", "Maharashtra", "Gujarat", "Haryana"],
            "key_traits": "National benchmark for soft sweet chapatis; amber lustrous bold grains; exceptionally deep root system for drought tolerance.",
            "spacing": "22.5 cm row-to-row"
        },
        {
            "id": "wh_147",
            "name": "WH 147",
            "type": "Bold Lustrous Grain Commercial Wheat",
            "source": "CCS Haryana Agricultural University (HAU) Hisar",
            "duration_days": 138,
            "duration_text": "135 - 142 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [11], "window": "Nov 01 - Nov 25"}
            ],
            "yield_potential": "55 - 65 quintals/ha",
            "recommended_soils": ["Loamy Soil", "Alluvial Soil"],
            "states": ["Haryana", "Rajasthan", "Madhya Pradesh", "Uttar Pradesh"],
            "key_traits": "Very bold grain (1000-grain weight 44g), amber shiny appearance, excellent market commanding price.",
            "spacing": "20 cm row-to-row"
        },
        {
            "id": "hd_3086",
            "name": "HD 3086 (Pusa Gautami)",
            "type": "Terminal Heat Tolerant Benchmark Wheat",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 142,
            "duration_text": "140 - 145 days",
            "sowing_windows": [
                {"name": "Timely Sown", "months": [10, 11], "window": "Oct 25 - Nov 15"}
            ],
            "yield_potential": "60 - 75 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Clay Loam"],
            "states": ["Punjab", "Haryana", "Uttar Pradesh", "Bihar", "Rajasthan"],
            "key_traits": "Maintains stay-green flag leaf under late heat stress during grain filling; high bread and chapati baking score.",
            "spacing": "20 cm row-to-row"
        }
    ],
    "maize": [
        {
            "id": "bio_9681",
            "name": "Bio 9681",
            "type": "Single Cross High Grain & Stover Hybrid",
            "source": "Bioseed / ICAR-IIMR Evaluated",
            "duration_days": 105,
            "duration_text": "100 - 110 days (Medium Maturity)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 15"},
                {"name": "Rabi Season", "months": [10, 11], "window": "Oct 15 - Nov 15"}
            ],
            "yield_potential": "75 - 90 quintals/ha",
            "recommended_soils": ["Black Soil", "Red Sandy Loam", "Clay Loam"],
            "states": ["Karnataka", "Andhra Pradesh", "Telangana", "Maharashtra", "Bihar"],
            "key_traits": "Heavy thick cobs filled to the tip, strong root lodging tolerance, bright orange-yellow semi-flint grain.",
            "spacing": "60 cm x 20 cm"
        },
        {
            "id": "nk_6240",
            "name": "NK 6240",
            "type": "High Starch Industrial & Feed Hybrid",
            "source": "Syngenta / ICAR-AICRP Coordinated",
            "duration_days": 102,
            "duration_text": "98 - 105 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 10 - Jul 20"},
                {"name": "Rabi Season", "months": [10, 11, 12], "window": "Oct 20 - Dec 10"}
            ],
            "yield_potential": "80 - 95 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Black Soil", "Loamy Soil"],
            "states": ["Karnataka (Davangere/Haveri)", "Andhra Pradesh", "Bihar", "Tamil Nadu", "Maharashtra"],
            "key_traits": "Top choice for feed mills and starch processing; uniform cob placement; high shelling percentage (83%).",
            "spacing": "60 cm x 20 cm"
        },
        {
            "id": "african_tall",
            "name": "African Tall (Fodder Composite)",
            "type": "High-Biomass Nutritious Green Fodder Maize",
            "source": "MPKV Rahuri & UAS Bangalore",
            "duration_days": 85,
            "duration_text": "80 - 90 days (65-75 days for green fodder cut)",
            "sowing_windows": [
                {"name": "Summer Fodder", "months": [3, 4], "window": "Mar 01 - Apr 15"},
                {"name": "Kharif Fodder", "months": [6, 7], "window": "Jun 15 - Jul 31"}
            ],
            "yield_potential": "400 - 500 quintals/ha green fodder",
            "recommended_soils": ["Loamy Soil", "Clay Loam", "Red Sandy Loam"],
            "states": ["Karnataka", "Maharashtra", "Tamil Nadu", "Punjab", "Haryana", "Gujarat"],
            "key_traits": "Grows 9-11 feet tall; succulent sweet broad leaves; digestible crude protein 9.8%; premier dairy forage crop.",
            "spacing": "30 cm x 15 cm dense planting"
        },
        {
            "id": "pusa_vivek_qpm9",
            "name": "Pusa Vivek QPM 9",
            "type": "Biofortified Quality Protein Maize (QPM)",
            "source": "ICAR - IARI & ICAR-VPKAS Almora",
            "duration_days": 90,
            "duration_text": "85 - 92 days (Early Maturity)",
            "sowing_windows": [
                {"name": "Kharif Sowing", "months": [6, 7], "window": "Jun 15 - Jul 10"}
            ],
            "yield_potential": "55 - 65 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Loamy Soil", "Alluvial Soil"],
            "states": ["Karnataka", "Rajasthan", "Madhya Pradesh", "Himachal Pradesh", "Uttarakhand"],
            "key_traits": "Doubled lysine (4.1%) and tryptophan (1.0%) essential amino acids; yellow flint grain; excellent for child and poultry nutrition.",
            "spacing": "60 cm x 20 cm"
        }
    ],
    "sugarcane": [
        {
            "id": "co_0118",
            "name": "Co 0118 (Karan 2)",
            "type": "Early Maturing High Sucrose Red-Rot Resistant",
            "source": "ICAR - Sugarcane Breeding Institute (Regional Centre Karnal)",
            "duration_days": 330,
            "duration_text": "10 - 11 months",
            "sowing_windows": [
                {"name": "Autumn Planting", "months": [10, 11], "window": "Oct 01 - Nov 15"},
                {"name": "Spring Planting", "months": [2, 3], "window": "Feb 15 - Mar 31"}
            ],
            "yield_potential": "85 - 100 tonnes/ha",
            "sucrose_pct": "18.8 - 19.8% (Early 13.2% CCS)",
            "recommended_soils": ["Alluvial Soil", "Clay Loam", "Loamy Soil"],
            "states": ["Uttar Pradesh", "Punjab", "Haryana", "Bihar"],
            "key_traits": "Key replacement for Co 0238 in Red-Rot affected zones; solid non-pithy canes; erect non-lodging habit.",
            "spacing": "90 cm to 120 cm row spacing"
        },
        {
            "id": "co_85019",
            "name": "Co 85019",
            "type": "Mid-Late High Biomass Heavy Ratoon Variety",
            "source": "ICAR - Sugarcane Breeding Institute Coimbatore",
            "duration_days": 360,
            "duration_text": "12 months (Eksali)",
            "sowing_windows": [
                {"name": "Eksali Season", "months": [1, 2, 3], "window": "Jan 15 - Mar 31"}
            ],
            "yield_potential": "100 - 120 tonnes/ha",
            "sucrose_pct": "18.5 - 19.2%",
            "recommended_soils": ["Black Soil", "Red Sandy Loam", "Clay Loam"],
            "states": ["Tamil Nadu", "Karnataka", "Andhra Pradesh", "Kerala"],
            "key_traits": "Thick reddish yellow canes; very high ratoon yields (90 t/ha); resistant to smut and wilt.",
            "spacing": "120 cm paired row"
        },
        {
            "id": "co_05011",
            "name": "Co 05011",
            "type": "Saline & Moisture Deficit Tolerant Peninsular Wonder",
            "source": "ICAR - Sugarcane Breeding Institute Coimbatore",
            "duration_days": 350,
            "duration_text": "11 - 12 months",
            "sowing_windows": [
                {"name": "Spring / Eksali", "months": [1, 2, 3], "window": "Jan 15 - Mar 15"}
            ],
            "yield_potential": "95 - 115 tonnes/ha",
            "sucrose_pct": "19.0 - 19.8%",
            "recommended_soils": ["Black Soil", "Saline / Sodic Loams"],
            "states": ["Karnataka", "Maharashtra", "Tamil Nadu", "Gujarat"],
            "key_traits": "Outstanding tolerance to saline soils and low-irrigation intervals; stay-green leaves during summer peak.",
            "spacing": "120 cm trench or furrow"
        }
    ],
    "cotton": [
        {
            "id": "mrc_7351",
            "name": "MRC 7351 BG II",
            "type": "Medium-Late Big Boll Bollgard II Hybrid",
            "source": "Mahyco / ICAR-CICR Evaluated",
            "duration_days": 165,
            "duration_text": "160 - 170 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [5, 6, 7], "window": "May 25 - Jul 10"}
            ],
            "yield_potential": "25 - 32 quintals seed cotton/ha",
            "recommended_soils": ["Deep Black Soil (Vertisol)", "Clay Loam"],
            "states": ["Maharashtra (Vidarbha)", "Gujarat", "Madhya Pradesh", "Karnataka"],
            "key_traits": "Heavy bolls (5.5 - 6.0 g); dual gene Cry1Ac + Cry2Ab protection against American and Pink bollworm.",
            "spacing": "90 cm x 60 cm"
        },
        {
            "id": "dch_32",
            "name": "DCH 32 (Jayalakshmi)",
            "type": "Extra-Long Staple (ELS) World Benchmark Hybrid",
            "source": "UAS Dharwad",
            "duration_days": 180,
            "duration_text": "175 - 185 days (Long Duration)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 15"}
            ],
            "yield_potential": "20 - 26 quintals seed cotton/ha",
            "recommended_soils": ["Deep Black Vertisol", "Loamy Soil"],
            "states": ["Karnataka", "Madhya Pradesh", "Maharashtra", "Tamil Nadu"],
            "key_traits": "Extra-long staple length (36 mm); fine spinning count up to 80s count yarn; commands highest lint price in Indian mandis.",
            "spacing": "120 cm x 60 cm"
        },
        {
            "id": "mallika_bt",
            "name": "Mallika Bt (NCS 207 BG II)",
            "type": "Bushy Heavy-Fruiting Peninsular Hybrid",
            "source": "Nuziveedu Seeds / ICAR-AICRP",
            "duration_days": 155,
            "duration_text": "150 - 160 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 10 - Jul 15"}
            ],
            "yield_potential": "26 - 34 quintals seed cotton/ha",
            "recommended_soils": ["Black Soil", "Red Sandy Loam"],
            "states": ["Telangana", "Andhra Pradesh", "Karnataka", "Maharashtra"],
            "key_traits": "Fast canopy closure; drought tolerance; high ginning outturn (36%); excellent second flush picking.",
            "spacing": "90 cm x 60 cm"
        },
        {
            "id": "nh_615",
            "name": "NH 615 (ICAR-CICR)",
            "type": "High Density Planting System (HDPS) Non-Bt Variety",
            "source": "ICAR - Central Institute for Cotton Research (CICR) Nagpur",
            "duration_days": 140,
            "duration_text": "135 - 145 days",
            "sowing_windows": [
                {"name": "Kharif Rainfed", "months": [6, 7], "window": "Jun 20 - Jul 15"}
            ],
            "yield_potential": "20 - 25 quintals/ha at high plant density (111,000 plants/ha)",
            "recommended_soils": ["Medium Black Soil", "Shallow Loam"],
            "states": ["Maharashtra", "Telangana", "Madhya Pradesh"],
            "key_traits": "Compact erect branching suited for mechanical picking and close HDPS planting (60 cm x 15 cm).",
            "spacing": "60 cm x 15 cm"
        }
    ],
    "groundnut": [
        {
            "id": "kadiri_9",
            "name": "Kadiri 9 (K 9)",
            "type": "Spanish Bunch High Shelling Drought Tolerant",
            "source": "ANGRAU - Agricultural Research Station Kadiri",
            "duration_days": 105,
            "duration_text": "100 - 105 days",
            "sowing_windows": [
                {"name": "Kharif Rainfed", "months": [6, 7], "window": "Jun 15 - Jul 25"},
                {"name": "Rabi / Summer", "months": [11, 12, 1], "window": "Nov 15 - Jan 15"}
            ],
            "yield_potential": "22 - 28 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Sandy Soil", "Light Alluvium"],
            "states": ["Andhra Pradesh (Rayalaseema)", "Karnataka", "Tamil Nadu", "Odisha"],
            "key_traits": "Drought hardy with high shelling outturn (73%); oil content 49%; resistant to collar rot and stem rot.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "girnar_5",
            "name": "Girnar 5 (High Oleic)",
            "type": "India's First High Oleic Acid Groundnut",
            "source": "ICAR - Directorate of Groundnut Research (DGR) Junagadh",
            "duration_days": 115,
            "duration_text": "112 - 118 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 15"}
            ],
            "yield_potential": "25 - 32 quintals/ha",
            "recommended_soils": ["Medium Black Vertisol", "Red Sandy Loam"],
            "states": ["Gujarat", "Rajasthan", "Karnataka", "Maharashtra", "Tamil Nadu"],
            "key_traits": "Oleic acid exceeds 78% (comparable to olive oil); extended shelf-life of kernel and oil up to 6 months without rancidity.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "dharani",
            "name": "Dharani (TCGS 1043)",
            "type": "Extra Bold Spanish Bunch Confectionery",
            "source": "ANGRAU - Regional Agricultural Research Station Tirupati",
            "duration_days": 105,
            "duration_text": "100 - 105 days",
            "sowing_windows": [
                {"name": "Kharif Rainfed", "months": [6, 7], "window": "Jun 20 - Jul 20"},
                {"name": "Rabi Irrigated", "months": [11, 12], "window": "Nov 15 - Dec 20"}
            ],
            "yield_potential": "28 - 35 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Laterite Soil"],
            "states": ["Andhra Pradesh", "Karnataka", "Tamil Nadu"],
            "key_traits": "Bold pink kernels (100-seed weight 48g), high oil 51%, resistant to thrips and leaf hopper.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "gpbd_4",
            "name": "GPBD 4",
            "type": "Rust & Late Leaf Spot (LLS) Resistant Cultivar",
            "source": "UAS Dharwad & ICRISAT",
            "duration_days": 110,
            "duration_text": "105 - 110 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 15"}
            ],
            "yield_potential": "26 - 32 quintals/ha",
            "recommended_soils": ["Medium Black Soil", "Red Sandy Loam"],
            "states": ["Karnataka", "Maharashtra", "Andhra Pradesh", "Tamil Nadu"],
            "key_traits": "Near immunity to foliar rust and tikka disease; high oil content (48%); stays green until harvest.",
            "spacing": "30 cm x 10 cm"
        }
    ],
    "soybean": [
        {
            "id": "js_9305",
            "name": "JS 93-05",
            "type": "Extra-Early Non-Lodging Soybean",
            "source": "JNKVV Jabalpur & ICAR-IISR Indore",
            "duration_days": 90,
            "duration_text": "88 - 92 days (Extra-Early)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 10"}
            ],
            "yield_potential": "20 - 25 quintals/ha",
            "recommended_soils": ["Black Soil (Vertisol)", "Clay Loam"],
            "states": ["Madhya Pradesh", "Maharashtra", "Rajasthan", "Karnataka"],
            "key_traits": "Vacates the field 15-20 days early for timely Rabi wheat sowing; resistant to pod shattering and stem fly.",
            "spacing": "45 cm x 5 cm"
        },
        {
            "id": "macs_1407",
            "name": "MACS 1407",
            "type": "High-Yielding Non-Shattering Variety",
            "source": "Agharkar Research Institute (ARI) Pune & ICAR",
            "duration_days": 104,
            "duration_text": "100 - 105 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 05"}
            ],
            "yield_potential": "30 - 35 quintals/ha",
            "recommended_soils": ["Medium to Deep Black Soil"],
            "states": ["Assam", "West Bengal", "Jharkhand", "Chhattisgarh", "North Eastern States"],
            "key_traits": "Thick pod walls prevent pod shattering up to 10 days after maturity; white flowers and yellow seeds.",
            "spacing": "45 cm x 5 cm"
        },
        {
            "id": "rvs_2001_4",
            "name": "RVS 2001-4 (Raj Vijay)",
            "type": "Broad-Spectrum Disease Resistant Soybean",
            "source": "RVSKVV Gwalior",
            "duration_days": 96,
            "duration_text": "94 - 98 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 10"}
            ],
            "yield_potential": "25 - 30 quintals/ha",
            "recommended_soils": ["Black Soil", "Loamy Soil"],
            "states": ["Madhya Pradesh", "Rajasthan", "Maharashtra", "Uttar Pradesh"],
            "key_traits": "Resistant to charcoal rot, yellow mosaic virus, and aerial blight; bold yellow seeds with light brown hilum.",
            "spacing": "45 cm x 5 cm"
        },
        {
            "id": "dsb_21",
            "name": "DSb 21",
            "type": "Pod Blight Tolerant Southern Plains Variety",
            "source": "UAS Dharwad",
            "duration_days": 98,
            "duration_text": "95 - 100 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 10 - Jul 15"}
            ],
            "yield_potential": "24 - 29 quintals/ha",
            "recommended_soils": ["Medium Black Soil", "Red Sandy Loam"],
            "states": ["Karnataka", "Tamil Nadu", "Telangana", "Andhra Pradesh"],
            "key_traits": "Resistant to rust and pod blight under high humidity; high germination viability of harvested seed.",
            "spacing": "30 cm x 7.5 cm"
        }
    ],
    "chickpea": [
        {
            "id": "radhey",
            "name": "Radhey",
            "type": "Bold Desi Wilt-Resistant Gram",
            "source": "CSAUAT Kanpur",
            "duration_days": 130,
            "duration_text": "125 - 132 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [10, 11], "window": "Oct 20 - Nov 15"}
            ],
            "yield_potential": "22 - 26 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Clay Loam"],
            "states": ["Uttar Pradesh", "Bihar", "West Bengal", "Madhya Pradesh"],
            "key_traits": "Deep yellowish-brown bold grains (100-grain wt 22g), strong root system immune to Fusarium wilt.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "phule_g12",
            "name": "Vishal (Phule G 12)",
            "type": "Extra-Bold Seeded Desi Variety",
            "source": "MPKV Rahuri",
            "duration_days": 110,
            "duration_text": "105 - 112 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [10, 11], "window": "Oct 15 - Nov 10"}
            ],
            "yield_potential": "25 - 30 quintals/ha",
            "recommended_soils": ["Medium to Deep Black Vertisol"],
            "states": ["Maharashtra", "Karnataka", "Madhya Pradesh", "Gujarat"],
            "key_traits": "Light yellowish-brown attractive grains (100-seed wt 28g); commands premium dal mill value.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "mnk_1",
            "name": "MNK 1",
            "type": "Extra-Bold Kabuli Gram Benchmark",
            "source": "UAS Raichur",
            "duration_days": 100,
            "duration_text": "95 - 105 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [10, 11], "window": "Oct 15 - Nov 05"}
            ],
            "yield_potential": "20 - 24 quintals/ha",
            "recommended_soils": ["Deep Black Vertisol", "Clay Loam"],
            "states": ["Karnataka", "Andhra Pradesh", "Telangana", "Maharashtra"],
            "key_traits": "Extra-large cream white seeds (100-seed weight 42-45g); premier export-quality Kabuli variety.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "pusa_362",
            "name": "Pusa 362",
            "type": "Semi-Erect High Podding Desi Chickpea",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 140,
            "duration_text": "135 - 145 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [10, 11], "window": "Oct 25 - Nov 15"}
            ],
            "yield_potential": "24 - 28 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil"],
            "states": ["Delhi", "Haryana", "Punjab", "Western UP", "Rajasthan"],
            "key_traits": "Semi-erect growth allows better sunlight penetration; heavy two-seeded pods; drought tolerant.",
            "spacing": "30 cm x 10 cm"
        }
    ],
    "tomato": [
        {
            "id": "arka_abhed",
            "name": "Arka Abhed (F1 Quadruple Resistant)",
            "type": "Quadruple Disease Resistant Miracle Hybrid",
            "source": "ICAR - Indian Institute of Horticultural Research (IIHR) Bengaluru",
            "duration_days": 145,
            "duration_text": "140 - 150 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 31"},
                {"name": "Rabi Season", "months": [10, 11], "window": "Oct 01 - Nov 15"}
            ],
            "yield_potential": "80 - 100 tonnes/ha",
            "recommended_soils": ["Red Sandy Loam", "Clay Loam", "Black Soil"],
            "states": ["Karnataka", "Tamil Nadu", "Andhra Pradesh", "Maharashtra", "Gujarat"],
            "key_traits": "First Indian hybrid with combined resistance to ToLCV (Ty2+Ty3), Bacterial Wilt, Early Blight, and Late Blight; firm fruits 90-100g.",
            "spacing": "90 cm x 60 cm on raised beds"
        },
        {
            "id": "abhinav",
            "name": "Abhinav (Syngenta)",
            "type": "Determinate Transport-Grade Commercial Hybrid",
            "source": "Syngenta / ICAR-AICRP Evaluated",
            "duration_days": 140,
            "duration_text": "135 - 145 days",
            "sowing_windows": [
                {"name": "Year Round", "months": [6, 7, 8, 9, 10, 11, 12, 1], "window": "Main: Jul - Nov"}
            ],
            "yield_potential": "75 - 90 tonnes/ha",
            "recommended_soils": ["Loamy Soil", "Black Soil", "Red Sandy Loam"],
            "states": ["Maharashtra (Nashik/Pune)", "Karnataka (Kolar)", "Andhra Pradesh", "Madhya Pradesh"],
            "key_traits": "Thick pericarp walls prevent transport bruising over 1,500 km; uniform deep red fruits (80-90g).",
            "spacing": "90 cm x 45 cm"
        },
        {
            "id": "pusa_rohini",
            "name": "Pusa Rohini",
            "type": "High Ambient Heat Tolerant Determinate Variety",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 125,
            "duration_text": "120 - 130 days",
            "sowing_windows": [
                {"name": "Spring-Summer", "months": [1, 2], "window": "Jan 15 - Feb 28"},
                {"name": "Autumn", "months": [9, 10], "window": "Sep 15 - Oct 25"}
            ],
            "yield_potential": "45 - 55 tonnes/ha",
            "recommended_soils": ["Alluvial Loam", "Sandy Loam"],
            "states": ["Delhi", "Haryana", "Uttar Pradesh", "Rajasthan"],
            "key_traits": "Sets fruit at temperatures up to 38°C; smooth glossy round red fruits; resistant to cracking.",
            "spacing": "60 cm x 45 cm"
        },
        {
            "id": "himsona",
            "name": "Himsona (Indeterminate)",
            "type": "Indeterminate Staking Long-Harvest Hybrid",
            "source": "ICAR - AICRP / Syngenta",
            "duration_days": 160,
            "duration_text": "150 - 170 days",
            "sowing_windows": [
                {"name": "Monsoon / Winter", "months": [7, 8, 9, 10], "window": "Jul 15 - Oct 15"}
            ],
            "yield_potential": "85 - 110 tonnes/ha (with trellis staking)",
            "recommended_soils": ["Loamy Soil", "Clay Loam"],
            "states": ["Himachal Pradesh", "Karnataka", "Maharashtra", "Uttarakhand"],
            "key_traits": "Prolonged harvest period (6-8 pickings); square-round firm fruits (90g); excellent under net-house staking.",
            "spacing": "100 cm x 50 cm with vertical trellising"
        }
    ],
    "potato": [
        {
            "id": "kufri_chipsona_3",
            "name": "Kufri Chipsona 3",
            "type": "Low Reducing Sugar Premium Industrial Chips",
            "source": "ICAR - Central Potato Research Institute (CPRI) Shimla",
            "duration_days": 105,
            "duration_text": "100 - 110 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [10, 11], "window": "Oct 15 - Nov 05"}
            ],
            "yield_potential": "320 - 380 quintals/ha",
            "recommended_soils": ["Sandy Loam", "Alluvial Soil", "Light Silt Loam"],
            "states": ["Uttar Pradesh", "Punjab", "Gujarat", "West Bengal", "Madhya Pradesh"],
            "key_traits": "High dry matter (>21%), reducing sugars < 0.1%; yields golden-white crispy potato wafers without browning.",
            "spacing": "60 cm x 20 cm ridge and furrow"
        },
        {
            "id": "kufri_frysona",
            "name": "Kufri Frysona",
            "type": "French Fry Benchmark Potato",
            "source": "ICAR - CPRI Shimla & Modipuram",
            "duration_days": 115,
            "duration_text": "110 - 120 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [10, 11], "window": "Oct 15 - Nov 10"}
            ],
            "yield_potential": "350 - 400 quintals/ha",
            "recommended_soils": ["Well-drained Sandy Loam", "Alluvial Loam"],
            "states": ["Gujarat", "Punjab", "Uttar Pradesh", "Haryana"],
            "key_traits": "Long-oval uniform tubers (>75 mm length); non-sweetening during cold storage; premier French fry variety.",
            "spacing": "67.5 cm x 25 cm"
        },
        {
            "id": "kufri_surya",
            "name": "Kufri Surya",
            "type": "High Temperature Heat-Tolerant Early Variety",
            "source": "ICAR - CPRI Shimla",
            "duration_days": 85,
            "duration_text": "75 - 90 days (Early Bulking)",
            "sowing_windows": [
                {"name": "Early Autumn", "months": [9, 10], "window": "Sep 20 - Oct 10"},
                {"name": "Winter Main", "months": [10, 11], "window": "Oct 15 - Nov 10"}
            ],
            "yield_potential": "300 - 350 quintals/ha",
            "recommended_soils": ["Sandy Loam", "Alluvial Soil"],
            "states": ["Karnataka (Hassan/Kolar)", "Maharashtra", "Punjab", "Uttar Pradesh"],
            "key_traits": "Tuberizes at night temperatures above 20°C; enables farmers to harvest early and fetch diwali festival premium prices.",
            "spacing": "60 cm x 20 cm"
        },
        {
            "id": "kufri_sindhuri",
            "name": "Kufri Sindhuri",
            "type": "Red-Skinned Late Maturing High Biomass Tuber",
            "source": "ICAR - CPRI Shimla",
            "duration_days": 120,
            "duration_text": "115 - 125 days",
            "sowing_windows": [
                {"name": "Rabi Main Season", "months": [10, 11], "window": "Oct 15 - Nov 15"}
            ],
            "yield_potential": "350 - 420 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Clay Loam"],
            "states": ["Uttar Pradesh", "Bihar", "West Bengal", "Madhya Pradesh"],
            "key_traits": "Round red tubers with deep eyes; pale yellow flesh; moderate resistance to early blight; excellent storage keeper.",
            "spacing": "60 cm x 20 cm"
        }
    ],
    "ragi": [
        {
            "id": "gpu_48",
            "name": "GPU 48",
            "type": "Blast Resistant Medium Duration Ragi",
            "source": "UAS Bangalore",
            "duration_days": 115,
            "duration_text": "110 - 120 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [7, 8], "window": "Jul 15 - Aug 15"}
            ],
            "yield_potential": "35 - 42 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Laterite Soil"],
            "states": ["Karnataka", "Tamil Nadu", "Andhra Pradesh", "Odisha"],
            "key_traits": "Immune to finger and neck blast; high calcium content (344 mg/100g); non-shattering earheads.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "gpu_67",
            "name": "GPU 67",
            "type": "Early Sowing Contingency Variety",
            "source": "UAS Bangalore",
            "duration_days": 100,
            "duration_text": "95 - 105 days (Early Maturity)",
            "sowing_windows": [
                {"name": "Late Kharif Contingency", "months": [8, 9], "window": "Aug 01 - Sep 05"}
            ],
            "yield_potential": "30 - 36 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Light Red Loam"],
            "states": ["Karnataka", "Tamil Nadu", "Maharashtra"],
            "key_traits": "Ideal for late monsoon arrivals; synchronized earhead maturity; high grain and fodder ratio.",
            "spacing": "25 cm x 10 cm"
        },
        {
            "id": "pr_202",
            "name": "PR 202",
            "type": "Heavy Tillering High Grain Yield Ragi",
            "source": "ANGRAU - Agricultural Research Station Perumallapalle",
            "duration_days": 120,
            "duration_text": "115 - 125 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 25"}
            ],
            "yield_potential": "36 - 45 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Clay Loam"],
            "states": ["Andhra Pradesh", "Telangana", "Karnataka", "Odisha"],
            "key_traits": "Open incurved earheads; heavy grains; drought hardy; broad dark green leaves.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "vl_149",
            "name": "VL 149",
            "type": "Cold & Hill Zone Adapted Finger Millet",
            "source": "ICAR - Vivekananda Parvatiya Krishi Anusandhan Sansthan (VPKAS) Almora",
            "duration_days": 110,
            "duration_text": "105 - 115 days",
            "sowing_windows": [
                {"name": "Kharif Rainfed", "months": [6, 7], "window": "Jun 01 - Jun 30"}
            ],
            "yield_potential": "25 - 32 quintals/ha",
            "recommended_soils": ["Terraced Gravelly Loam", "Hill Soils"],
            "states": ["Uttarakhand", "Himachal Pradesh", "Jammu & Kashmir", "North Eastern Hills"],
            "key_traits": "Withstands cold night temperatures during grain formation; excellent straw for mountain livestock.",
            "spacing": "22.5 cm x 10 cm"
        }
    ],
    "banana": [
        {
            "id": "dwarf_cavendish",
            "name": "Dwarf Cavendish (Basrai / Bhusawal)",
            "type": "Wind-Resistant High-Density Dessert Banana",
            "source": "ICAR - NRCB Tiruchirappalli",
            "duration_days": 350,
            "duration_text": "11 - 12 months",
            "sowing_windows": [
                {"name": "Pre-Monsoon Planting", "months": [5, 6, 7], "window": "May 15 - Jul 31"},
                {"name": "Post-Monsoon", "months": [9, 10], "window": "Sep 15 - Oct 31"}
            ],
            "yield_potential": "55 - 70 tonnes/ha",
            "recommended_soils": ["Clay Loam", "Alluvial Soil", "Medium Black Soil"],
            "states": ["Maharashtra (Jalgaon)", "Gujarat", "Madhya Pradesh", "Karnataka", "West Bengal"],
            "key_traits": "Dwarf stature (1.5 - 1.8 m) prevents storm lodging; heavy bunches with 8-10 hands; sweet creamy pulp.",
            "spacing": "1.5 m x 1.5 m (4,444 plants/ha)"
        },
        {
            "id": "elakki",
            "name": "Ney Poovan (Elakki Bale / Puttubale)",
            "type": "Small Fragrant Premium Dessert Banana",
            "source": "ICAR - NRCB & UAS Bangalore",
            "duration_days": 380,
            "duration_text": "12 - 13 months",
            "sowing_windows": [
                {"name": "Year Round", "months": [1,2,3,4,5,6,7,8,9,10,11,12], "window": "Year round with irrigation"}
            ],
            "yield_potential": "35 - 45 tonnes/ha",
            "recommended_soils": ["Red Sandy Loam", "Well-drained Clay Loam"],
            "states": ["Karnataka (Mysuru/Bengaluru)", "Kerala", "Tamil Nadu", "Andhra Pradesh"],
            "key_traits": "Slender small fingers, paper-thin yellow peel, firm highly aromatic sweet flesh; top commercial retail price.",
            "spacing": "2.1 m x 2.1 m"
        },
        {
            "id": "red_banana",
            "name": "Red Banana (Sevvaazhai / Chenkadali)",
            "type": "Carotenoid-Rich Nutritious Maroon Banana",
            "source": "ICAR - NRCB & TNAU",
            "duration_days": 420,
            "duration_text": "14 - 15 months",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7, 8], "window": "Jun 15 - Aug 31"}
            ],
            "yield_potential": "40 - 50 tonnes/ha",
            "recommended_soils": ["Alluvial Soil", "Red Sandy Loam", "Humus Rich Loam"],
            "states": ["Tamil Nadu (Kanyakumari)", "Kerala", "Karnataka (Coastal)", "Andhra Pradesh"],
            "key_traits": "Striking purplish-red peel; deep orange pulp rich in beta-carotene and potassium; distinct sweet berry flavor.",
            "spacing": "2.4 m x 2.4 m"
        },
        {
            "id": "nendran",
            "name": "Nendran (Plantain Chips Benchmark)",
            "type": "Dual Culinary & Commercial Processing Plantain",
            "source": "Kerala Agricultural University & ICAR-NRCB",
            "duration_days": 310,
            "duration_text": "10 - 11 months",
            "sowing_windows": [
                {"name": "Chingam (Onam Season)", "months": [8, 9], "window": "Aug 15 - Sep 30"},
                {"name": "Kumbham", "months": [2, 3], "window": "Feb 15 - Mar 31"}
            ],
            "yield_potential": "30 - 38 tonnes/ha",
            "recommended_soils": ["Alluvial Soil", "Laterite Soil", "Sandy Loam"],
            "states": ["Kerala", "Tamil Nadu (Tirunelveli/Coimbatore)", "Karnataka"],
            "key_traits": "Large curved angular fingers with firm golden yellow flesh; national standard for authentic Kerala banana chips.",
            "spacing": "2.0 m x 2.0 m"
        }
    ],
    "sunflower": [
        {
            "id": "kbsh_41",
            "name": "KBSH 41",
            "type": "National Benchmark High-Oil Single Cross Hybrid",
            "source": "UAS Bangalore & ICAR-IIOR",
            "duration_days": 90,
            "duration_text": "88 - 93 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 20"},
                {"name": "Rabi / Summer", "months": [11, 12, 1], "window": "Nov 15 - Jan 15"}
            ],
            "yield_potential": "18 - 24 quintals/ha",
            "recommended_soils": ["Black Soil", "Red Sandy Loam", "Clay Loam"],
            "states": ["Karnataka", "Maharashtra", "Andhra Pradesh", "Tamil Nadu"],
            "key_traits": "High oil content (40-42%); uniform head orientation; excellent seed filling right to center of disk.",
            "spacing": "60 cm x 30 cm"
        },
        {
            "id": "drsh_1",
            "name": "DRSH 1",
            "type": "Short Duration Drought Tolerant Hybrid",
            "source": "ICAR - Indian Institute of Oilseeds Research (IIOR) Hyderabad",
            "duration_days": 85,
            "duration_text": "80 - 88 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [7, 8], "window": "Jul 01 - Aug 10"}
            ],
            "yield_potential": "16 - 22 quintals/ha",
            "recommended_soils": ["Medium Black Soil", "Sandy Loam"],
            "states": ["Telangana", "Andhra Pradesh", "Karnataka", "Maharashtra"],
            "key_traits": "Fast maturity escapes late season terminal drought; oil content 39%; highly tolerant to rust.",
            "spacing": "60 cm x 30 cm"
        },
        {
            "id": "morden",
            "name": "Morden",
            "type": "Open Pollinated Short Dwarf Variety",
            "source": "ICAR - AICRP on Oilseeds",
            "duration_days": 80,
            "duration_text": "75 - 85 days",
            "sowing_windows": [
                {"name": "Year Round Contingency", "months": [6, 7, 8, 11, 12], "window": "Kharif & Rabi"}
            ],
            "yield_potential": "12 - 16 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Light Soil"],
            "states": ["All India"],
            "key_traits": "Dwarf plant (90-100 cm); low seed cost; farmers can save their own seeds; excellent for intercropping.",
            "spacing": "45 cm x 30 cm"
        }
    ],
    "coffee": [
        {
            "id": "sln_795",
            "name": "Selection 795 (Arabica)",
            "type": "Historic Benchmark Indian Arabica Coffee",
            "source": "Central Coffee Research Institute (CCRI) Balehonnur, Chikmagalur",
            "duration_days": 270,
            "duration_text": "9 months (Blossom to Berry Harvest)",
            "sowing_windows": [
                {"name": "South-West Monsoon Sapling Planting", "months": [6, 7, 8], "window": "Jun 15 - Aug 31"}
            ],
            "yield_potential": "1,200 - 1,600 kg clean coffee/ha",
            "recommended_soils": ["Forest Loam (Humus rich)", "Deep Lateritic Loam (pH 6.0-6.5)"],
            "states": ["Karnataka (Chikmagalur/Coorg/Hassan)", "Kerala (Wayanad)", "Tamil Nadu (Nilgiris/Yercaud)"],
            "key_traits": "World renowned cup profile; rich body, mocha chocolate undertones; tolerant to common leaf rust races.",
            "spacing": "2.0 m x 2.0 m or 2.5 m x 2.5 m under two-tier shade trees"
        },
        {
            "id": "cauvery",
            "name": "Cauvery (Catimor Arabica)",
            "type": "High-Density Planting Semi-Dwarf Arabica",
            "source": "CCRI Balehonnur",
            "duration_days": 260,
            "duration_text": "8 - 9 months",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7, 8], "window": "Jun 15 - Aug 15"}
            ],
            "yield_potential": "1,500 - 2,000 kg clean coffee/ha",
            "recommended_soils": ["Clay Loam", "Humus Forest Soil"],
            "states": ["Karnataka", "Tamil Nadu", "Andhra Pradesh (Araku Valley)"],
            "key_traits": "Compact bush allows high plant density (3,000 bushes/ha); immunity to Leaf Rust (Hemileia vastatrix); heavy early bearing.",
            "spacing": "1.8 m x 1.8 m"
        },
        {
            "id": "robusta_cxr",
            "name": "Robusta CxR (Congensis x Robusta)",
            "type": "High Yielding Premium Bold Bean Robusta",
            "source": "CCRI Balehonnur",
            "duration_days": 310,
            "duration_text": "10 - 11 months",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7, 8], "window": "Jun 15 - Aug 31"}
            ],
            "yield_potential": "1,800 - 2,400 kg clean coffee/ha",
            "recommended_soils": ["Deep Lateritic Clay Loam"],
            "states": ["Karnataka (Kodagu/Chikmagalur)", "Kerala (Wayanad)"],
            "key_traits": "Thick broad leaves, bold rounded beans with soft liquor; drought tolerant once established; thick espresso crema.",
            "spacing": "3.0 m x 3.0 m"
        }
    ],
    "coconut": [
        {
            "id": "west_coast_tall",
            "name": "West Coast Tall (WCT)",
            "type": "Classic Commercial Multipurpose Tall Palm",
            "source": "ICAR - Central Plantation Crops Research Institute (CPCRI) Kasaragod",
            "duration_days": 365,
            "duration_text": "12 months (Bunch harvest cycle; bearing starts in 6-7 years)",
            "sowing_windows": [
                {"name": "South-West Monsoon Seedling Planting", "months": [5, 6, 7, 8], "window": "May 15 - Aug 31"}
            ],
            "yield_potential": "80 - 100 nuts/palm/year (Copra: 165 g/nut)",
            "recommended_soils": ["Coastal Sand", "Alluvial Loam", "Red Sandy Loam", "Laterite Soil"],
            "states": ["Kerala", "Karnataka (Coastal & Southern)", "Tamil Nadu", "Goa", "Maharashtra", "Andhra Pradesh"],
            "key_traits": "Economic lifespan 60-80 years; copra oil content 68%; excellent coir fiber and sweet tender coconut water.",
            "spacing": "7.5 m x 7.5 m square planting (175 palms/ha)"
        },
        {
            "id": "chowghat_orange_dwarf",
            "name": "Chowghat Orange Dwarf (COD)",
            "type": "Sweet Tender Coconut Water Benchmark Dwarf",
            "source": "ICAR - CPCRI Kasaragod & KAU",
            "duration_days": 210,
            "duration_text": "7 months (for tender water harvest; bearing starts in 3-4 years)",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [5, 6, 7], "window": "May 25 - Jul 31"}
            ],
            "yield_potential": "110 - 130 nuts/palm/year",
            "recommended_soils": ["Well-drained Loam", "Red Sandy Loam with irrigation"],
            "states": ["Kerala", "Tamil Nadu", "Karnataka", "Andhra Pradesh"],
            "key_traits": "Vibrant orange fruits; 350-400 ml sweet tender water (TSS 6.0-6.5%); high commercial roadside tender coconut price.",
            "spacing": "6.5 m x 6.5 m (236 palms/ha)"
        },
        {
            "id": "kera_sankara",
            "name": "Kera Sankara (WCT x COD Hybrid)",
            "type": "High-Yielding Commercial Copra Hybrid",
            "source": "ICAR - CPCRI Kasaragod",
            "duration_days": 365,
            "duration_text": "12 months (Bearing commences in 4 years)",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7, 8], "window": "Jun 01 - Aug 15"}
            ],
            "yield_potential": "150 - 180 nuts/palm/year",
            "recommended_soils": ["Laterite Soil", "Red Sandy Loam", "Clay Loam"],
            "states": ["Karnataka", "Kerala", "Tamil Nadu", "Andhra Pradesh", "Maharashtra"],
            "key_traits": "Outstanding copra yield (2.5 - 3.2 tonnes copra/ha/year); semi-tall hybrid; highly responsive to NPK fertigation.",
            "spacing": "7.5 m x 7.5 m"
        }
    ],
    "arecanut": [
        {
            "id": "mangala",
            "name": "Mangala (Semi-Tall)",
            "type": "Early Bearing Semi-Tall Arecanut",
            "source": "ICAR - CPCRI Regional Station Vittal, Karnataka",
            "duration_days": 270,
            "duration_text": "9 months (Flowering to Chali Harvest; bearing in 4-5 years)",
            "sowing_windows": [
                {"name": "Monsoon Seedling Planting", "months": [6, 7, 8], "window": "Jun 15 - Aug 15"}
            ],
            "yield_potential": "2.8 - 3.2 kg dry chali per palm/year",
            "recommended_soils": ["Deep Well-Drained Clay Loam", "Laterite Soil", "Red Loam"],
            "states": ["Karnataka (Dakshina Kannada/Shimoga/Chikmagalur)", "Kerala", "Assam"],
            "key_traits": "Semi-tall habit (easier harvesting and pest spraying); crinkled dark green leaves; high nut setting percentage.",
            "spacing": "2.7 m x 2.7 m (1,370 palms/ha)"
        },
        {
            "id": "mohitnagar",
            "name": "Mohitnagar",
            "type": "Consistent Heavy-Bearing Large Nut Cultivar",
            "source": "ICAR - CPCRI & UBKV West Bengal",
            "duration_days": 280,
            "duration_text": "9 - 10 months",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7, 8], "window": "Jun 01 - Aug 31"}
            ],
            "yield_potential": "3.5 - 4.0 kg dry chali per palm/year",
            "recommended_soils": ["Alluvial Soil", "Laterite Soil", "Clay Loam"],
            "states": ["West Bengal", "Karnataka", "Assam", "Kerala"],
            "key_traits": "Large rounded deep orange nuts; loose bunch arrangement prevents fruit rot; high kernel weight.",
            "spacing": "2.7 m x 2.7 m"
        }
    ],
    "pomegranate": [
        {
            "id": "bhagawa",
            "name": "Bhagawa (Sindhuri / Kesar)",
            "type": "National Benchmark Soft-Seeded Dark Red Export Cultivar",
            "source": "MPKV Rahuri & ICAR - National Research Centre on Pomegranate (NRCP) Solapur",
            "duration_days": 165,
            "duration_text": "150 - 180 days (Flowering to harvest)",
            "sowing_windows": [
                {"name": "Mrug Bahar (June-July)", "months": [6, 7], "window": "Jun 01 - Jul 15"},
                {"name": "Hasta Bahar (Sept-Oct)", "months": [9, 10], "window": "Sep 15 - Oct 15"},
                {"name": "Ambe Bahar (Jan-Feb)", "months": [1, 2], "window": "Jan 15 - Feb 28"}
            ],
            "yield_potential": "15 - 20 tonnes/ha",
            "recommended_soils": ["Well-Drained Light to Medium Black Soil", "Loamy Soil", "Gravelly Loam"],
            "states": ["Maharashtra (Solapur/Nashik)", "Karnataka (Bagalkot/Vijayapura)", "Gujarat", "Andhra Pradesh"],
            "key_traits": "Thick glossy saffron-red rind; deep ruby-red soft edible seeds (arils); TSS 15-16° Brix; export king of India.",
            "spacing": "4.5 m x 3.0 m or 4.0 m x 3.0 m (800 plants/ha)"
        },
        {
            "id": "arakta",
            "name": "Arakta",
            "type": "Heavy Cropping Sweet Table Pomegranate",
            "source": "MPKV Rahuri",
            "duration_days": 150,
            "duration_text": "140 - 155 days",
            "sowing_windows": [
                {"name": "Mrug Bahar", "months": [6, 7], "window": "Jun 15 - Jul 31"}
            ],
            "yield_potential": "18 - 22 tonnes/ha",
            "recommended_soils": ["Medium Black Soil", "Red Sandy Loam"],
            "states": ["Maharashtra", "Karnataka", "Tamil Nadu"],
            "key_traits": "Dark red attractive skin, sweet blood-red arils, thin rind, high domestic fresh consumption demand.",
            "spacing": "4.5 m x 3.5 m"
        }
    ],
    "grapes": [
        {
            "id": "thompson_seedless",
            "name": "Thompson Seedless",
            "type": "Commercial Table & Raisin Benchmark",
            "source": "ICAR - National Research Centre for Grapes (NRCG) Pune",
            "duration_days": 140,
            "duration_text": "135 - 145 days (Forward pruning to harvest)",
            "sowing_windows": [
                {"name": "October Forward Pruning", "months": [10, 11], "window": "Oct 01 - Oct 31"}
            ],
            "yield_potential": "25 - 30 tonnes/ha",
            "recommended_soils": ["Medium Black Vertisol", "Clay Loam (Well Drained)"],
            "states": ["Maharashtra (Nashik/Sangli)", "Karnataka (Vijayapura/Bagalkot)", "Andhra Pradesh"],
            "key_traits": "Pale green elongated seedless berries, TSS 20-22° Brix; dual purpose table fruit and golden kismis raisin.",
            "spacing": "2.7 m x 1.8 m on Y-trellis or bower system"
        },
        {
            "id": "sharad_seedless",
            "name": "Sharad Seedless (Kishmish Chernyi)",
            "type": "Crisp Black Seedless Commercial Grape",
            "source": "ICAR - NRCG Pune",
            "duration_days": 130,
            "duration_text": "125 - 135 days",
            "sowing_windows": [
                {"name": "Autumn Forward Pruning", "months": [9, 10], "window": "Sep 20 - Oct 25"}
            ],
            "yield_potential": "22 - 28 tonnes/ha",
            "recommended_soils": ["Loamy Soil", "Black Soil"],
            "states": ["Maharashtra", "Karnataka", "Tamil Nadu"],
            "key_traits": "Deep bluish-black crisp berries, high sweetness (TSS 22° Brix), natural looseness in bunch prevents berry rot.",
            "spacing": "2.7 m x 1.8 m"
        }
    ],
    "papaya": [
        {
            "id": "red_lady_786",
            "name": "Red Lady 786",
            "type": "F1 Gynodioecious Heavy Yielding Red Flesh Standard",
            "source": "Known-You / ICAR-IIHR Evaluated",
            "duration_days": 270,
            "duration_text": "9 - 10 months (First harvest starts at 8-9 months)",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7, 8], "window": "Jun 15 - Aug 15"},
                {"name": "Spring Planting", "months": [2, 3], "window": "Feb 15 - Mar 31"}
            ],
            "yield_potential": "80 - 100 tonnes/ha",
            "recommended_soils": ["Well-Drained Sandy Loam", "Alluvial Soil", "Red Loam (strictly no waterlogging)"],
            "states": ["Karnataka", "Andhra Pradesh", "Gujarat", "Maharashtra", "Madhya Pradesh", "Tamil Nadu"],
            "key_traits": "Every plant bears fruits (no unproductive male trees); thick red flesh with 13% Brix sweetness; transport hardy.",
            "spacing": "2.1 m x 2.1 m or 1.8 m x 1.8 m (2,500 plants/ha)"
        },
        {
            "id": "pusa_nanha",
            "name": "Pusa Nanha",
            "type": "Extremely Dwarf High-Density Papaya",
            "source": "ICAR - IARI Regional Station Pusa, Bihar",
            "duration_days": 250,
            "duration_text": "8 - 9 months",
            "sowing_windows": [
                {"name": "Monsoon Season", "months": [6, 7], "window": "Jun 15 - Jul 31"}
            ],
            "yield_potential": "60 - 70 tonnes/ha (at 6,400 plants/ha)",
            "recommended_soils": ["Alluvial Loam", "Sandy Loam"],
            "states": ["Bihar", "Uttar Pradesh", "West Bengal", "Delhi"],
            "key_traits": "Dwarf plant (bearing starts at just 30 cm from ground); withstands high winds; perfect for close 1.25m x 1.25m planting.",
            "spacing": "1.25 m x 1.25 m"
        }
    ],
    "brinjal": [
        {
            "id": "pusa_purple_long",
            "name": "Pusa Purple Long",
            "type": "Glossy Long Purple Commercial Benchmark",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 130,
            "duration_text": "120 - 135 days (First picking at 60-65 days)",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 20"},
                {"name": "Rabi Season", "months": [10, 11], "window": "Oct 15 - Nov 15"}
            ],
            "yield_potential": "35 - 45 tonnes/ha",
            "recommended_soils": ["Sandy Loam", "Clay Loam", "Alluvial Soil"],
            "states": ["Delhi", "Punjab", "Uttar Pradesh", "Bihar", "Karnataka"],
            "key_traits": "Extra-long tender glossy deep purple fruits (20-25 cm); tender flesh with few seeds; continuous flushes.",
            "spacing": "60 cm x 45 cm"
        },
        {
            "id": "manjri_gota",
            "name": "Manjri Gota",
            "type": "Round Striped Traditional Culinary Eggplant",
            "source": "MPKV Rahuri & UAS Dharwad",
            "duration_days": 125,
            "duration_text": "120 - 130 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 31"}
            ],
            "yield_potential": "30 - 38 tonnes/ha",
            "recommended_soils": ["Medium Black Soil", "Red Sandy Loam"],
            "states": ["Maharashtra", "Karnataka", "Goa"],
            "key_traits": "Medium round purple fruits with white stripes; non-bitter tender pulp; quintessential variety for stuffed brinjal curry (Ennegayi).",
            "spacing": "60 cm x 60 cm"
        }
    ],
    "okra": [
        {
            "id": "arka_anamika",
            "name": "Arka Anamika",
            "type": "Yellow Vein Mosaic Virus (YVMV) Resistant Standard",
            "source": "ICAR - IIHR Bengaluru",
            "duration_days": 105,
            "duration_text": "100 - 110 days (Pickings from 45 DAS)",
            "sowing_windows": [
                {"name": "Summer Sowing", "months": [2, 3], "window": "Feb 15 - Mar 25"},
                {"name": "Kharif Sowing", "months": [6, 7], "window": "Jun 15 - Jul 20"}
            ],
            "yield_potential": "18 - 24 tonnes/ha",
            "recommended_soils": ["Red Sandy Loam", "Clay Loam", "Alluvial Soil"],
            "states": ["Karnataka", "Tamil Nadu", "Andhra Pradesh", "Maharashtra", "Gujarat"],
            "key_traits": "Complete resistance to YVMV; spine-free lush dark green 5-ridged tender fruits (12-15 cm); excellent shelf-life.",
            "spacing": "45 cm x 30 cm (or 60 cm x 30 cm in Kharif)"
        },
        {
            "id": "pusa_sawani",
            "name": "Pusa Sawani",
            "type": "Classic High-Fruiting National Variety",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 100,
            "duration_text": "95 - 105 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 10 - Jul 25"}
            ],
            "yield_potential": "14 - 18 tonnes/ha",
            "recommended_soils": ["Alluvial Loam", "Sandy Loam"],
            "states": ["Uttar Pradesh", "Bihar", "Punjab", "Haryana", "Madhya Pradesh"],
            "key_traits": "Smooth dark green five-ridged fruits; adapts well to a broad range of agro-climatic conditions.",
            "spacing": "45 cm x 30 cm"
        }
    ],
    "cabbage": [
        {
            "id": "golden_acre",
            "name": "Golden Acre",
            "type": "Early Compact Solid Head Benchmark",
            "source": "ICAR - IARI Regional Station Katrain, Kullu",
            "duration_days": 80,
            "duration_text": "75 - 85 days from transplanting",
            "sowing_windows": [
                {"name": "Autumn-Winter", "months": [9, 10, 11], "window": "Sep 15 - Nov 15"}
            ],
            "yield_potential": "30 - 40 tonnes/ha",
            "recommended_soils": ["Sandy Loam", "Alluvial Soil", "Clay Loam"],
            "states": ["Punjab", "Haryana", "Uttar Pradesh", "Karnataka (Belagavi)", "West Bengal"],
            "key_traits": "Round compact solid heads (1.0 - 1.5 kg); small core; crisp sweet leaves; ready 65 days after transplanting.",
            "spacing": "45 cm x 45 cm"
        },
        {
            "id": "pusa_mukta",
            "name": "Pusa Mukta (Black Rot Resistant)",
            "type": "Black Rot Resistant Medium-Early Variety",
            "source": "ICAR - IARI Katrain",
            "duration_days": 85,
            "duration_text": "80 - 90 days",
            "sowing_windows": [
                {"name": "Winter Sowing", "months": [10, 11], "window": "Oct 01 - Nov 10"}
            ],
            "yield_potential": "35 - 45 tonnes/ha",
            "recommended_soils": ["Clay Loam", "Sandy Loam"],
            "states": ["All India Cabbage Belts"],
            "key_traits": "High field resistance to Black Rot (Xanthomonas campestris); light green flattish-round firm heads (1.5-2.0 kg).",
            "spacing": "45 cm x 45 cm"
        }
    ],
    "cauliflower": [
        {
            "id": "pusa_deepali",
            "name": "Pusa Deepali (Early Season)",
            "type": "Early Tropical White Curd Cultivar",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 80,
            "duration_text": "75 - 85 days from transplanting",
            "sowing_windows": [
                {"name": "Early Kharif Sowing", "months": [6, 7], "window": "Jun 15 - Jul 15"}
            ],
            "yield_potential": "18 - 25 tonnes/ha",
            "recommended_soils": ["Well-Drained Loamy Soil", "Clay Loam"],
            "states": ["Punjab", "Haryana", "Delhi", "Uttar Pradesh", "Bihar"],
            "key_traits": "Forms snow-white compact curds during warm October days (25-30°C); commands premium early season bazaar prices.",
            "spacing": "45 cm x 30 cm"
        },
        {
            "id": "pusa_snowball_k1",
            "name": "Pusa Snowball K-1 (Late Winter)",
            "type": "Late Winter Snow-White Dense Curd Benchmark",
            "source": "ICAR - IARI Katrain",
            "duration_days": 105,
            "duration_text": "100 - 110 days",
            "sowing_windows": [
                {"name": "Late Winter Sowing", "months": [10, 11], "window": "Oct 15 - Nov 20"}
            ],
            "yield_potential": "30 - 38 tonnes/ha",
            "recommended_soils": ["Deep Rich Loamy Soil"],
            "states": ["Himachal Pradesh", "Punjab", "Haryana", "Uttar Pradesh", "Jammu"],
            "key_traits": "Curds completely self-blanched by inner leaves; pure dazzling snow-white; dense solid curd (1.2-1.8 kg).",
            "spacing": "60 cm x 45 cm"
        }
    ],
    "redgram": [
        {
            "id": "brg_1",
            "name": "BRG 1 (Bangalore Redgram 1)",
            "type": "Medium Duration Wilt-Tolerant Redgram",
            "source": "UAS Bangalore",
            "duration_days": 165,
            "duration_text": "160 - 170 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 25"}
            ],
            "yield_potential": "18 - 22 quintals/ha",
            "recommended_soils": ["Red Sandy Loam", "Clay Loam"],
            "states": ["Karnataka", "Andhra Pradesh", "Tamil Nadu"],
            "key_traits": "Bold reddish-brown seed; tolerant to sterility mosaic and pod borer; high dal recovery.",
            "spacing": "90 cm x 30 cm"
        },
        {
            "id": "asha_icpl87119",
            "name": "Asha (ICPL 87119)",
            "type": "National Flagship Fusarium Wilt & SMD Resistant",
            "source": "ICRISAT & ICAR-AICRP",
            "duration_days": 180,
            "duration_text": "170 - 190 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 10 - Jul 15"}
            ],
            "yield_potential": "20 - 26 quintals/ha",
            "recommended_soils": ["Medium to Deep Black Soil", "Red Loam"],
            "states": ["Maharashtra", "Karnataka", "Telangana", "Andhra Pradesh", "Madhya Pradesh"],
            "key_traits": "Most widely cultivated pigeonpea in peninsular India; dual resistance to wilt and sterility mosaic disease.",
            "spacing": "120 cm x 30 cm"
        },
        {
            "id": "maruti_icp8863",
            "name": "Maruti (ICP 8863)",
            "type": "Early Sowing Wilt Immune Benchmark",
            "source": "ICRISAT & UAS Dharwad",
            "duration_days": 155,
            "duration_text": "150 - 160 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 20"}
            ],
            "yield_potential": "16 - 20 quintals/ha",
            "recommended_soils": ["Medium Black Soil", "Red Sandy Loam"],
            "states": ["Karnataka (Gulbarga/Kalaburagi)", "Maharashtra", "Telangana"],
            "key_traits": "Transformed the Kalaburagi pulse bowl; complete field immunity to Fusarium udum wilt.",
            "spacing": "90 cm x 30 cm"
        }
    ],
    "greengram": [
        {
            "id": "pusa_vishal",
            "name": "Pusa Vishal",
            "type": "Extra Bold Shiny Green Seeded Moong",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 65,
            "duration_text": "60 - 68 days (Extra-Early)",
            "sowing_windows": [
                {"name": "Summer Sowing", "months": [3, 4], "window": "Mar 10 - Apr 10"},
                {"name": "Kharif Sowing", "months": [6, 7], "window": "Jun 20 - Jul 15"}
            ],
            "yield_potential": "12 - 16 quintals/ha",
            "recommended_soils": ["Sandy Loam", "Alluvial Soil", "Well-Drained Black Soil"],
            "states": ["Punjab", "Haryana", "Uttar Pradesh", "Bihar", "Rajasthan", "Karnataka"],
            "key_traits": "Extra bold shiny green seeds (100-seed wt 5.2g); synchronous maturity allows single mechanical harvesting.",
            "spacing": "30 cm x 10 cm"
        },
        {
            "id": "ipm_02_3",
            "name": "IPM 02-3",
            "type": "Mungbean Yellow Mosaic Virus (MYMV) Resistant",
            "source": "ICAR - Indian Institute of Pulses Research (IIPR) Kanpur",
            "duration_days": 68,
            "duration_text": "65 - 70 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 20"}
            ],
            "yield_potential": "14 - 18 quintals/ha",
            "recommended_soils": ["Alluvial Loam", "Medium Black Soil"],
            "states": ["Uttar Pradesh", "Madhya Pradesh", "Rajasthan", "Maharashtra", "Gujarat"],
            "key_traits": "Field resistance to MYMV and Cercospora leaf spot; high pod bearing at upper plant canopy.",
            "spacing": "30 cm x 10 cm"
        }
    ],
    "blackgram": [
        {
            "id": "lbg_752",
            "name": "LBG 752",
            "type": "High Yielding High Protein Rice-Fallow Urad",
            "source": "ANGRAU - Regional Agricultural Research Station Lam, Guntur",
            "duration_days": 75,
            "duration_text": "70 - 80 days",
            "sowing_windows": [
                {"name": "Rabi Rice-Fallows", "months": [11, 12, 1], "window": "Nov 15 - Jan 15"},
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 25"}
            ],
            "yield_potential": "15 - 20 quintals/ha",
            "recommended_soils": ["Black Vertisol (Delta)", "Clay Loam"],
            "states": ["Andhra Pradesh", "Telangana", "Tamil Nadu", "Karnataka"],
            "key_traits": "Superb performance in zero-till rice fallows; tolerant to powdery mildew; high dal recovery score.",
            "spacing": "30 cm x 10 cm (or broadcast in standing paddy)"
        },
        {
            "id": "ipu_02_43",
            "name": "IPU 02-43",
            "type": "MYMV Resistant National Urad Benchmark",
            "source": "ICAR - IIPR Kanpur",
            "duration_days": 78,
            "duration_text": "75 - 82 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 25 - Jul 20"}
            ],
            "yield_potential": "13 - 17 quintals/ha",
            "recommended_soils": ["Alluvial Soil", "Medium Black Soil"],
            "states": ["Uttar Pradesh", "Madhya Pradesh", "Rajasthan", "Bihar"],
            "key_traits": "Resistant to Yellow Mosaic Virus and leaf crinkle virus; bold black seeds with white oval hilum.",
            "spacing": "30 cm x 10 cm"
        }
    ],
    "black_pepper": [
        {
            "id": "panniyur_1",
            "name": "Panniyur 1",
            "type": "World's First Hybrid Black Pepper (Uthirankotta x Cheriyakaniakkadan)",
            "source": "Kerala Agricultural University (Pepper Research Station Panniyur)",
            "duration_days": 240,
            "duration_text": "8 months (May flowering to January harvest)",
            "sowing_windows": [
                {"name": "South-West Monsoon Vine Planting", "months": [5, 6, 7], "window": "May 25 - Jul 31"}
            ],
            "yield_potential": "1,200 - 1,800 kg dry black pepper/ha",
            "recommended_soils": ["Humus Forest Loam", "Well-Drained Laterite Soil (pH 5.5-6.5)"],
            "states": ["Kerala", "Karnataka (Kodagu/Hassan/Uttara Kannada)", "Tamil Nadu"],
            "key_traits": "Long spikes (15-18 cm) fully set with berries; piperine content 5.3%; thrives trailing on silver oak and arecanut standards.",
            "spacing": "3.0 m x 3.0 m trailing on living shade/arecanut standards"
        },
        {
            "id": "iisr_thevam",
            "name": "IISR Thevam",
            "type": "Phytophthora Foot Rot Tolerant Pepper",
            "source": "ICAR - Indian Institute of Spices Research (IISR) Kozhikode",
            "duration_days": 245,
            "duration_text": "8 months",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7], "window": "Jun 01 - Jul 31"}
            ],
            "yield_potential": "1,800 - 2,400 kg dry pepper/ha",
            "recommended_soils": ["Laterite Soil", "Clay Loam"],
            "states": ["Kerala", "Karnataka", "Goa"],
            "key_traits": "Field tolerance to devastating quick wilt (Phytophthora capsici); high bulk density (560 g/L).",
            "spacing": "3.0 m x 3.0 m"
        }
    ],
    "tea": [
        {
            "id": "upasi_3",
            "name": "UPASI 3",
            "type": "High-Yielding Quality Tea Clone",
            "source": "UPASI Tea Research Institute, Valparai",
            "duration_days": 90,
            "duration_text": "Perennial (Plucking rounds every 10-14 days)",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7, 8], "window": "Jun 15 - Aug 31"}
            ],
            "yield_potential": "4,500 - 5,500 kg made tea/ha/year",
            "recommended_soils": ["Acidic High-Altitude Forest Loam (pH 4.5-5.5)"],
            "states": ["Tamil Nadu (Nilgiris/Anamallais)", "Kerala (Munnar)", "Karnataka (Chikmagalur)"],
            "key_traits": "Broad succulent shoots, high plucker productivity, excellent copper infusion and brisk cup character.",
            "spacing": "1.2 m x 0.75 m contour hedge planting"
        },
        {
            "id": "upasi_9",
            "name": "UPASI 9",
            "type": "Drought Tolerant South Indian Tea Standard",
            "source": "UPASI Tea Research Institute",
            "duration_days": 90,
            "duration_text": "Perennial",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7, 8], "window": "Jun 15 - Aug 31"}
            ],
            "yield_potential": "4,000 - 5,000 kg made tea/ha/year",
            "recommended_soils": ["Lateritic Mountain Soil (pH 4.5-5.2)"],
            "states": ["Tamil Nadu", "Kerala", "Karnataka"],
            "key_traits": "Exceptional summer drought survival without leaf scorch; high polyphenol catechins.",
            "spacing": "1.2 m x 0.75 m"
        }
    ],
    "guava": [
        {
            "id": "allahabad_safeda",
            "name": "Allahabad Safeda",
            "type": "National Flagship Sweet White-Flesh Guava",
            "source": "ICAR - Central Institute for Subtropical Horticulture (CISH) Lucknow",
            "duration_days": 135,
            "duration_text": "130 - 140 days (Bloom to fruit maturity)",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7, 8], "window": "Jun 15 - Aug 15"}
            ],
            "yield_potential": "25 - 35 tonnes/ha",
            "recommended_soils": ["Alluvial Soil", "Loamy Soil", "Clay Loam"],
            "states": ["Uttar Pradesh (Prayagraj)", "Bihar", "Madhya Pradesh", "Karnataka", "Maharashtra"],
            "key_traits": "Round smooth fruits, snow-white soft melting pulp, pleasant fragrance, high vitamin C (260 mg/100g).",
            "spacing": "6.0 m x 6.0 m (or 3.0 m x 3.0 m meadow orchard)"
        },
        {
            "id": "lucknow_49",
            "name": "Sardar (Lucknow 49)",
            "type": "Heavy Cropping Creamy-Flesh Standard",
            "source": "ICAR - CISH & MPKV Rahuri",
            "duration_days": 130,
            "duration_text": "125 - 135 days",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7, 8], "window": "Jun 15 - Aug 15"}
            ],
            "yield_potential": "30 - 45 tonnes/ha",
            "recommended_soils": ["Medium Black Soil", "Sandy Loam", "Alluvial Soil"],
            "states": ["Maharashtra", "Karnataka", "Gujarat", "Andhra Pradesh", "Uttar Pradesh"],
            "key_traits": "Semi-dwarf bushy tree, rough greenish-yellow skin, creamy white sub-acid flesh, highly prolific bearer.",
            "spacing": "5.0 m x 5.0 m"
        }
    ],
    "watermelon": [
        {
            "id": "arka_manik",
            "name": "Arka Manik",
            "type": "Triple Disease Resistant Sweet Commercial Watermelon",
            "source": "ICAR - IIHR Bengaluru",
            "duration_days": 95,
            "duration_text": "90 - 100 days",
            "sowing_windows": [
                {"name": "Summer Sowing", "months": [1, 2, 3], "window": "Jan 15 - Mar 15"},
                {"name": "Late Kharif", "months": [6, 7], "window": "Jun 20 - Jul 25"}
            ],
            "yield_potential": "50 - 60 tonnes/ha",
            "recommended_soils": ["Sandy Riverbed Loam", "Red Sandy Loam", "Alluvial Soil"],
            "states": ["Karnataka", "Tamil Nadu", "Andhra Pradesh", "Maharashtra", "Odisha"],
            "key_traits": "Combined resistance to powdery mildew, downy mildew, and anthracnose; oval fruits with dark green stripes; 12% TSS deep crimson flesh.",
            "spacing": "2.5 m x 1.0 m in channels/furrows"
        },
        {
            "id": "sugar_baby",
            "name": "Sugar Baby",
            "type": "Dark Rind Icebox Sweet Watermelon",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 85,
            "duration_text": "80 - 90 days",
            "sowing_windows": [
                {"name": "Summer Sowing", "months": [1, 2], "window": "Jan 15 - Feb 28"}
            ],
            "yield_potential": "40 - 50 tonnes/ha",
            "recommended_soils": ["Sandy Loam", "Alluvial Loam"],
            "states": ["Punjab", "Haryana", "Rajasthan", "Uttar Pradesh", "West Bengal"],
            "key_traits": "Small round dark green fruits (4-6 kg); thin tough rind; fine-grained intense red sweet flesh with small brown seeds.",
            "spacing": "2.0 m x 1.0 m"
        }
    ],
    "carrot": [
        {
            "id": "pusa_rudhira",
            "name": "Pusa Rudhira",
            "type": "Self-Core Deep Red High Lycopene Carrot",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 90,
            "duration_text": "85 - 95 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [9, 10, 11], "window": "Sep 15 - Nov 15"}
            ],
            "yield_potential": "300 - 350 quintals/ha",
            "recommended_soils": ["Deep Friable Sandy Loam", "Light Silt Loam"],
            "states": ["Punjab", "Haryana", "Delhi", "Uttar Pradesh", "Rajasthan", "Karnataka"],
            "key_traits": "Uniform deep red core and cortex; rich in both lycopene (7.2 mg/100g) and beta-carotene; crisp sweet roots (20-25 cm).",
            "spacing": "30 cm x 10 cm on raised beds"
        },
        {
            "id": "pusa_kesar",
            "name": "Pusa Kesar",
            "type": "Tropical High Heat Tolerant Red Carrot",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 95,
            "duration_text": "90 - 100 days",
            "sowing_windows": [
                {"name": "Early Autumn Sowing", "months": [8, 9, 10], "window": "Aug 15 - Oct 15"}
            ],
            "yield_potential": "280 - 320 quintals/ha",
            "recommended_soils": ["Sandy Loam", "Alluvial Loam"],
            "states": ["All Northern & Central Plains"],
            "key_traits": "Grows vigorously under higher temperatures of August-September; dark bronze-green foliage; sweet deep orange-red roots.",
            "spacing": "30 cm x 10 cm"
        }
    ],
    "jowar": [
        {
            "id": "csh_25",
            "name": "CSH 25",
            "type": "High Grain & Stover Yielding Kharif Hybrid",
            "source": "ICAR - Indian Institute of Millets Research (IIMR) Hyderabad",
            "duration_days": 115,
            "duration_text": "110 - 118 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 10"}
            ],
            "yield_potential": "40 - 48 quintals grain/ha (110 q dry stover/ha)",
            "recommended_soils": ["Medium to Deep Black Vertisol", "Loamy Soil"],
            "states": ["Maharashtra", "Karnataka", "Telangana", "Andhra Pradesh", "Madhya Pradesh"],
            "key_traits": "Creamy white bold grain; stay-green succulent fodder stem; highly tolerant to grain mold and shoot fly.",
            "spacing": "45 cm x 15 cm"
        },
        {
            "id": "csv_15",
            "name": "CSV 15",
            "type": "Dual-Purpose Sweet Sorghum Cultivar",
            "source": "ICAR - IIMR Hyderabad",
            "duration_days": 120,
            "duration_text": "115 - 125 days",
            "sowing_windows": [
                {"name": "Kharif Sowing", "months": [6, 7], "window": "Jun 20 - Jul 15"}
            ],
            "yield_potential": "35 - 40 quintals grain/ha",
            "recommended_soils": ["Black Soil", "Red Sandy Loam"],
            "states": ["All India Sorghum Belts"],
            "key_traits": "Stalk juice contains 12-14% fermentable sugars; dual purpose for grain flour and cattle fodder syrup.",
            "spacing": "45 cm x 15 cm"
        },
        {
            "id": "phule_suchitra",
            "name": "Phule Suchitra",
            "type": "Rabi Season Drought Resistant White Jowar",
            "source": "MPKV Rahuri & UAS Dharwad",
            "duration_days": 125,
            "duration_text": "120 - 130 days",
            "sowing_windows": [
                {"name": "Rabi Sowing", "months": [9, 10], "window": "Sep 15 - Oct 15"}
            ],
            "yield_potential": "30 - 35 quintals/ha",
            "recommended_soils": ["Medium to Deep Black Soil with residual moisture"],
            "states": ["Maharashtra (Solapur/Ahmednagar)", "Karnataka (Vijayapura/Dharwad)"],
            "key_traits": "Pearly white lustrous bold grain; superior chapati (bhakri) making and puffing quality score.",
            "spacing": "45 cm x 15 cm"
        }
    ],
    "bajra": [
        {
            "id": "pusa_1201",
            "name": "Pusa 1201 (High Iron & Zinc)",
            "type": "Biofortified Nutri-Cereal Pearl Millet",
            "source": "ICAR - IARI New Delhi",
            "duration_days": 82,
            "duration_text": "80 - 85 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 20 - Jul 20"}
            ],
            "yield_potential": "32 - 38 quintals/ha",
            "recommended_soils": ["Sandy Loam", "Light Red Loam", "Arid Soils"],
            "states": ["Rajasthan", "Haryana", "Gujarat", "Uttar Pradesh", "Karnataka"],
            "key_traits": "Grain contains 71 ppm iron and 43 ppm zinc; excellent combatant against child and maternal anemia; downy mildew immune.",
            "spacing": "45 cm x 12 cm"
        },
        {
            "id": "mpmh_17",
            "name": "MPMH 17",
            "type": "National Flagship Dual-Purpose Bajra",
            "source": "ICAR - AICRP on Pearl Millet & SKNAU Jobner",
            "duration_days": 80,
            "duration_text": "78 - 83 days",
            "sowing_windows": [
                {"name": "Kharif Rainfed", "months": [6, 7], "window": "Jun 25 - Jul 25"}
            ],
            "yield_potential": "30 - 36 quintals/ha",
            "recommended_soils": ["Sandy Loam", "Arid Soils"],
            "states": ["Rajasthan", "Gujarat", "Haryana", "Madhya Pradesh"],
            "key_traits": "Thick compact cylindrical earheads; heavy grain tillering under scarce rainfall (< 350 mm).",
            "spacing": "45 cm x 15 cm"
        },
        {
            "id": "kaveri_boss",
            "name": "Kaveri Super Boss",
            "type": "High Commercial Shelling Pearl Millet Hybrid",
            "source": "Kaveri Seeds / ICAR-AICRP Coordinated",
            "duration_days": 85,
            "duration_text": "82 - 88 days",
            "sowing_windows": [
                {"name": "Kharif Season", "months": [6, 7], "window": "Jun 15 - Jul 20"},
                {"name": "Summer Season", "months": [2, 3], "window": "Feb 15 - Mar 15"}
            ],
            "yield_potential": "35 - 42 quintals/ha",
            "recommended_soils": ["Sandy Loam", "Medium Black Soil"],
            "states": ["Gujarat", "Rajasthan", "Maharashtra", "Karnataka", "Tamil Nadu"],
            "key_traits": "Long tightly packed earheads with grey bold grains; high tillering (4-5 productive tillers per plant).",
            "spacing": "45 cm x 15 cm"
        }
    ],
    "cardamom": [
        {
            "id": "iisr_suvasini",
            "name": "IISR Suvasini",
            "type": "High Essential Oil Malabar Type Cardamom",
            "source": "ICAR - Indian Institute of Spices Research (IISR) Kozhikode",
            "duration_days": 120,
            "duration_text": "Bearing starts in 3 years (Pickings: August to February)",
            "sowing_windows": [
                {"name": "South-West Monsoon Planting", "months": [6, 7], "window": "Jun 15 - Jul 31"}
            ],
            "yield_potential": "600 - 800 kg dry capsules/ha",
            "recommended_soils": ["Forest Loam rich in organic matter (pH 5.0 - 6.0)"],
            "states": ["Kerala (Idukki)", "Karnataka (Kodagu/Hassan)", "Tamil Nadu"],
            "key_traits": "Bold dark green capsules (70% > 7mm); 8.7% essential oil; high cineole and terpinyl acetate aroma.",
            "spacing": "2.0 m x 2.0 m under evergreen forest canopy"
        },
        {
            "id": "iisr_avinash",
            "name": "IISR Avinash",
            "type": "Rhizome Rot Tolerant Mysore Type Cardamom",
            "source": "ICAR - IISR Kozhikode & Cardamom Research Station Appangala, Madikeri",
            "duration_days": 120,
            "duration_text": "Bearing in 3 years",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7], "window": "Jun 01 - Jul 25"}
            ],
            "yield_potential": "700 - 900 kg dry capsules/ha",
            "recommended_soils": ["Humus Forest Loam", "Lateritic Loam"],
            "states": ["Karnataka (Kodagu)", "Kerala (Wayanad/Idukki)"],
            "key_traits": "Field tolerance to dreaded 'Azhukal' disease (rhizome/capsule rot); erect panicles; bold green fruits.",
            "spacing": "2.0 m x 2.0 m"
        },
        {
            "id": "njallani",
            "name": "Njallani Green Gold",
            "type": "Revolutionary High-Yielding Small Cardamom",
            "source": "Spices Board of India & National Innovation Foundation (NIF)",
            "duration_days": 120,
            "duration_text": "Continuous pickings from Aug to Jan",
            "sowing_windows": [
                {"name": "Monsoon Planting", "months": [6, 7], "window": "Jun 10 - Jul 31"}
            ],
            "yield_potential": "1,000 - 1,500 kg dry capsules/ha",
            "recommended_soils": ["Deep Forest Loam"],
            "states": ["Kerala", "Karnataka", "Tamil Nadu"],
            "key_traits": "Tripled Indian cardamom productivity; 3-cone branched panicles bearing up to 150 capsules per panicle.",
            "spacing": "2.5 m x 2.5 m"
        }
    ]
}
