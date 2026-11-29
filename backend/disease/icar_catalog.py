"""
Smart Agriculture - Comprehensive ICAR & Agricultural University Pathology Catalog
===================================================================================
Authoritative Indian Agricultural Council of Research (ICAR), IARI, and UAS Dharwad/Bangalore
diagnostic pathology profiles for major crops cultivated across Indian states:
- Cereals & Millets: Rice (Paddy), Wheat, Maize, Ragi, Sorghum (Jowar), Bajra
- Cash Crops: Cotton, Sugarcane, Tobacco
- Pulses & Legumes: Chickpea (Gram), Pigeonpea (Tur), Soybean, Green Gram, Black Gram
- Oilseeds: Groundnut, Mustard, Sunflower
- Vegetables: Tomato, Potato, Chili, Onion, Brinjal, Okra, Cabbage, Cauliflower, Ginger, Turmeric
- Fruits: Banana, Mango, Pomegranate, Grapes, Citrus, Papaya, Guava, Apple
- Plantation & Spices: Coffee, Tea, Arecanut, Cardamom, Black Pepper
- Commercial Flowers: Rose, Marigold
"""

ICAR_CATALOG = {
    # ---------------- CEREALS & MILLETS ----------------
    "rice": {
        "category": "Cereals & Millets",
        "common_name": "Rice (Paddy)",
        "kannada_name": "ಭತ್ತ (Paddy / Rice)",
        "diseases": {
            "blast": {
                "condition": "Rice Leaf Blast",
                "kannada": "ಭತ್ತದ ಬೆಂಕಿ ರೋಗ (Leaf Blast)",
                "scientific_name": "Magnaporthe oryzae (Couch)",
                "symptoms": [
                    "Spindle-shaped (eye-shaped) lesions with ash-grey center and dark reddish-brown margins on leaf lamina.",
                    "Neck blast infection causes blackening of node beneath panicle, leading to chaffy white ears and lodging.",
                    "Rapid coalescing of spots under cloudy weather leading to complete leaf scorch."
                ],
                "cause": "Airborne fungal spore germination of Magnaporthe oryzae under high humidity (>90%), intermittent rains, night temp 20-24°C, and excessive nitrogen fertilizer application.",
                "chemical_treatment": "Spray Tricyclazole 75% WP @ 0.6 g/litre or Isoprothiolane 40% EC @ 1.5 ml/litre or Kasugamycin 3% SL @ 2 ml/litre at initial symptom appearance.",
                "organic_treatment": "Seed treatment with Pseudomonas fluorescens @ 10 g/kg seed; foliar spray of Trichoderma harzianum @ 5 g/litre or 10% Cow urine extract.",
                "cultural_prevention": "Avoid excessive split doses of urea; maintain balanced potash nutrition; destroy infected stubbles; cultivate blast-resistant varieties like RNR-15048 or BPT-5204.",
                "sample_image": "images/diseases/rice_blast.jpg"
            },
            "bacterial_blight": {
                "condition": "Rice Bacterial Leaf Blight",
                "kannada": "ಬ್ಯಾಕ್ಟೀರಿಯಲ್ ಎಲೆ ಕರಕಲು ರೋಗ (Bacterial Blight)",
                "scientific_name": "Xanthomonas oryzae pv. oryzae",
                "symptoms": [
                    "Water-soaked translucent stripes starting from leaf margins progressing into yellow-orange wavy margins.",
                    "Milky bacterial ooze droplets visible on young lesions during early morning hours.",
                    "Severe kresek (seedling wilt) stage causing complete drying of tillers."
                ],
                "cause": "Seed-borne and irrigation-borne vascular bacterium entering through hydathodes or wounds, triggered by heavy monsoon winds, typhoons, and waterlogged fields.",
                "chemical_treatment": "Spray Copper Oxychloride 50% WP @ 2.5 g/litre + Streptocycline @ 0.1 g/litre (1 g in 10 L water) twice at 10-day interval.",
                "organic_treatment": "Spray fresh Cow dung extract (20 g/L strained through muslin cloth) or foliar application of Pseudomonas fluorescens @ 5 g/litre.",
                "cultural_prevention": "Ensure field drainage during heavy rains; avoid clipping of seedling tips during transplanting; use certified pathogen-free seeds.",
                "sample_image": "images/diseases/rice_bacterial_blight.jpg"
            },
            "brown_spot": {
                "condition": "Rice Brown Spot",
                "kannada": "ಭತ್ತದ ಕಂದು ಚುಕ್ಕೆ ರೋಗ (Brown Spot)",
                "scientific_name": "Bipolaris oryzae (Breda de Haan)",
                "symptoms": [
                    "Small circular to oval sesame-seed shaped dark brown spots uniformly distributed over leaf blades.",
                    "Larger spots develop light yellow chlorotic halos around dark necrotic centers.",
                    "Infected glumes show dark discolored patches leading to poor grain filling."
                ],
                "cause": "Fungus Bipolaris oryzae flourishing in nutrient-deficient, sandy or water-stressed soils with low potassium and zinc levels.",
                "chemical_treatment": "Foliar spray of Mancozeb 75% WP @ 2.5 g/litre or Propiconazole 25% EC @ 1 ml/litre or Carbendazim 12% + Mancozeb 63% WP @ 2 g/litre.",
                "organic_treatment": "Foliar spray of Neem seed kernel extract (NSKE 5%) or Vermiwash 10% supplemented with zinc sulfate.",
                "cultural_prevention": "Apply balanced N-P-K along with Zinc Sulfate @ 25 kg/ha; maintain optimum soil moisture; avoid dry soil periods.",
                "sample_image": "images/diseases/rice_brown_spot.jpg"
            },
            "healthy": {
                "condition": "Healthy Rice Crop",
                "kannada": "ಆರೋಗ್ಯಕರ ಭತ್ತದ ಬೆಳೆ (Healthy Rice)",
                "scientific_name": "Oryza sativa L. (Healthy)",
                "symptoms": ["Vibrant green upright tillers, intact photosynthetic leaf lamina, and well-developed grain panicles."],
                "cause": "Optimal photosynthetic vigor, balanced soil fertility, and effective prophylactic plant protection.",
                "chemical_treatment": "No chemical fungicides required for healthy paddy crops.",
                "organic_treatment": "Apply Jeevamrutha or Panchagavya (3%) at 21-day intervals to sustain soil microbial health.",
                "cultural_prevention": "System of Rice Intensification (SRI) spacing, periodic weed management, and intermittent wetting and drying.",
                "sample_image": "images/diseases/rice_healthy.jpg"
            }
        }
    },

    "wheat": {
        "category": "Cereals & Millets",
        "common_name": "Wheat",
        "kannada_name": "ಗೋಧಿ (Wheat)",
        "diseases": {
            "yellow_rust": {
                "condition": "Wheat Yellow / Stripe Rust",
                "kannada": "ಗೋಧಿ ಹಳದಿ ತುಕ್ಕು ರೋಗ (Yellow Stripe Rust)",
                "scientific_name": "Puccinia striiformis f. sp. tritici",
                "symptoms": [
                    "Bright yellow to orange-yellow powdery uredinial pustules arranged in long parallel narrow stripes on leaves.",
                    "Leaves turn chlorotic yellow and dry prematurely from top to bottom.",
                    "Shriveled grain formation with significant test weight reduction."
                ],
                "cause": "Airborne fungal pathogen carried from Himalayan/sub-mountainous foothills under cool humid weather (10-15°C) with persistent winter morning dews.",
                "chemical_treatment": "Prophylactic or early foliar spray of Propiconazole 25% EC @ 1 ml/litre (Tilt) or Tebuconazole 25.9% EC @ 1 ml/litre in 200 L water/acre.",
                "organic_treatment": "Spray Trichoderma viride @ 5 g/litre with 1% jaggery sticker at earliest cloudiness.",
                "cultural_prevention": "Sow rust-resistant varieties like HD-2967, HD-3086, DBW-187; timely sowing before mid-November; avoid late irrigation.",
                "sample_image": "images/diseases/wheat_yellow_rust.jpg"
            },
            "leaf_blight": {
                "condition": "Wheat Foliar Leaf Blight",
                "kannada": "ಗೋಧಿ ಎಲೆ ಕರಕಲು ರೋಗ (Spot Blight)",
                "scientific_name": "Bipolaris sorokiniana (Sacc.)",
                "symptoms": [
                    "Small, light brown oblong to elliptical spots surrounded by bright yellow halos expanding across leaf blades.",
                    "In severe attack, spots merge causing complete blighting and drying of the flag leaf."
                ],
                "cause": "Fungal pathogen surviving on crop residue and soil, favored by warm humid post-winter temperatures (22-28°C).",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Azoxystrobin + Difenoconazole @ 1 ml/litre at dough stage.",
                "organic_treatment": "Seed treatment with Trichoderma viride @ 4 g/kg seed; foliar spray of Neem oil (3 ml/L).",
                "cultural_prevention": "Deep summer ploughing; crop rotation with non-host crops like chickpea or mustard; balanced fertilizer use.",
                "sample_image": "images/diseases/wheat_leaf_blight.jpg"
            },
            "healthy": {
                "condition": "Healthy Wheat Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಗೋಧಿ (Healthy Wheat)",
                "scientific_name": "Triticum aestivum L. (Healthy)",
                "symptoms": ["Clean green leaf blades, sturdy tillering stems, and fully emerged dense spikelets."],
                "cause": "Proper crown root initiation moisture, balanced nutrient uptake, and absence of rust inoculum.",
                "chemical_treatment": "No fungicide spray required.",
                "organic_treatment": "Maintain soil organic carbon with well-decomposed FYM.",
                "cultural_prevention": "Timely irrigations at CRI, tillering, jointing, flowering, and grain filling stages.",
                "sample_image": "images/diseases/wheat_healthy.jpg"
            }
        }
    },

    "maize": {
        "category": "Cereals & Millets",
        "common_name": "Maize (Corn)",
        "kannada_name": "ಮೆಕ್ಕೆಜೋಳ (Maize / Corn)",
        "diseases": {
            "turcicum_blight": {
                "condition": "Maize Turcicum Leaf Blight",
                "kannada": "ಮೆಕ್ಕೆಜೋಳದ ಟರ್ಸಿಕಂ ಎಲೆ ಕರಕಲು (Turcicum Blight)",
                "scientific_name": "Exserohilum turcicum (Pass.)",
                "symptoms": [
                    "Long, elliptical, spindle-shaped greyish-green to tan lesions (cigar-shaped) expanding up to 15 cm on lower leaves.",
                    "Lesions merge under cloudy weather causing extensive scorched appearance across canopy."
                ],
                "cause": "Fungus favored by moderate temperatures (18-27°C) with prolonged leaf wetness, heavy dews, and high rainfall.",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1 ml/litre at 15-day intervals.",
                "organic_treatment": "Foliar application of Pseudomonas fluorescens @ 5 g/litre or NSKE 5%.",
                "cultural_prevention": "Plant resistant hybrids (e.g. DHM-117, CP-818); destroy post-harvest stubbles; maintain plant density.",
                "sample_image": "images/diseases/maize_turcicum_blight.jpg"
            },
            "common_rust": {
                "condition": "Maize Common Rust",
                "kannada": "ಮೆಕ್ಕೆಜೋಳದ ತುಕ್ಕು ರೋಗ (Common Rust)",
                "scientific_name": "Puccinia sorghi Schwein.",
                "symptoms": [
                    "Small circular to elongated golden-brown powdery pustules rupturing upper and lower epidermis.",
                    "Pustules turn dark brownish-black late in the season as teliospores develop."
                ],
                "cause": "Airborne spores favored by cool, moist conditions (16-23°C) and high relative humidity (>95%).",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Propiconazole 25% EC @ 1 ml/litre at onset of pustules.",
                "organic_treatment": "Foliar spray of Cow urine extract (10%) or Bordeaux mixture (1%).",
                "cultural_prevention": "Timely planting; balanced N-P-K nutrition; avoid late rabi sowings in rust-prone areas.",
                "sample_image": "images/diseases/maize_common_rust.jpg"
            },
            "healthy": {
                "condition": "Healthy Maize Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಮೆಕ್ಕೆಜೋಳ (Healthy Maize)",
                "scientific_name": "Zea mays L. (Healthy)",
                "symptoms": ["Broad deep green photosynthetic leaves, robust brace roots, and vigorous cob filling."],
                "cause": "Optimum sunlight interception, balanced soil micronutrients (Zinc), and absence of foliar pathogens.",
                "chemical_treatment": "No chemical treatment needed.",
                "organic_treatment": "Apply liquid bio-fertilizers (Azospirillum & PSB).",
                "cultural_prevention": "Proper earthing up and drainage during heavy vegetative growth.",
                "sample_image": "images/diseases/maize_healthy.jpg"
            }
        }
    },

    # ---------------- CASH CROPS ----------------
    "cotton": {
        "category": "Cash Crops",
        "common_name": "Cotton",
        "kannada_name": "ಹತ್ತಿ (Cotton)",
        "diseases": {
            "bacterial_blight": {
                "condition": "Cotton Bacterial Blight (Angular Leaf Spot)",
                "kannada": "ಹತ್ತಿಯ ಕಪ್ಪು ತೋಳು / ಬ್ಯಾಕ್ಟೀರಿಯಲ್ ರೋಗ (Angular Leaf Spot)",
                "scientific_name": "Xanthomonas citri pv. malvacearum",
                "symptoms": [
                    "Angular water-soaked spots bounded by leaf veinlets turning dark brown or black on both surfaces.",
                    "Black arm symptoms on stems causing dieback and boll rot with sunken circular black lesions."
                ],
                "cause": "Seed-borne and rain-splashed bacterium proliferating in warm, humid weather (28-34°C) with driving rains.",
                "chemical_treatment": "Foliar spray of Copper Oxychloride 50% WP @ 2.5 g/litre + Streptocycline @ 0.1 g/litre at 12-day intervals.",
                "organic_treatment": "Seed treatment with Pseudomonas fluorescens @ 10 g/kg seed; foliar spray of vermiwash (10%).",
                "cultural_prevention": "Use acid-delinted certified seeds; destroy crop residue after harvest; practice 2-year crop rotation.",
                "sample_image": "images/diseases/cotton_bacterial_blight.jpg"
            },
            "leaf_curl": {
                "condition": "Cotton Leaf Curl Virus (CLCuV)",
                "kannada": "ಹತ್ತಿ ಎಲೆ ಮುರುಟು ರೋಗ (Cotton Leaf Curl Virus)",
                "scientific_name": "Cotton leaf curl virus (Geminiviridae)",
                "symptoms": [
                    "Upward or downward cupping and curling of leaves with prominent thickening of veins.",
                    "Enation (small cup-like leaf outgrowths) on the underside of main veins.",
                    "Severe stunting of bushes with drastically reduced square and boll formation."
                ],
                "cause": "Whitefly (Bemisia tabaci) vector transmission during hot, humid vegetative periods.",
                "chemical_treatment": "Control whitefly vector: Spray Diafenthiuron 50% WP @ 1.2 g/litre or Afidopyropen 50 g/L @ 2 ml/litre or Spiromesifen 22.9% SC @ 1 ml/litre.",
                "organic_treatment": "Install yellow sticky traps (15-20 traps/acre); spray Neem oil 10,000 ppm @ 2 ml/litre or Verticillium lecanii @ 5 g/litre.",
                "cultural_prevention": "Grow resistant Bt cotton hybrids; eradicate alternative weed hosts like Abutilon indicum; avoid excess nitrogen.",
                "sample_image": "images/diseases/cotton_leaf_curl.jpg"
            },
            "grey_mildew": {
                "condition": "Cotton Grey Mildew (Dahiya Disease)",
                "kannada": "ಹತ್ತಿ ಬೂದಿ ರೋಗ (Grey Mildew / Dahiya)",
                "scientific_name": "Ramularia areola Atk.",
                "symptoms": [
                    "Angular pale translucent spots on upper leaf surface with powdery whitish-grey frosty growth beneath.",
                    "Premature defoliation resulting in smaller bolls and severe lint yield drop."
                ],
                "cause": "Airborne fungus Ramularia areola favored by prolonged cloudy monsoon days, intermittent rains, and high canopy density.",
                "chemical_treatment": "Spray Carbendazim 50% WP @ 1 g/litre or Propiconazole 25% EC @ 1 ml/litre or Kresoxim-methyl 44.3% SC @ 1 ml/litre.",
                "organic_treatment": "Foliar application of Neem Seed Kernel Extract (NSKE 5%) or Trichoderma viride @ 5 g/L.",
                "cultural_prevention": "Ensure optimum plant spacing for airflow; avoid excessive canopy density.",
                "sample_image": "images/diseases/cotton_grey_mildew.jpg"
            },
            "healthy": {
                "condition": "Healthy Cotton Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಹತ್ತಿ (Healthy Cotton)",
                "scientific_name": "Gossypium hirsutum L. (Healthy)",
                "symptoms": ["Broad deep green lobed leaves with clean lamina, sturdy squaring branches, and vigorous boll development."],
                "cause": "Adequate soil moisture, balanced nutrition, and robust plant immunity.",
                "chemical_treatment": "No chemical treatment required.",
                "organic_treatment": "Regular prophylactic monitoring and bio-fertilizer application.",
                "cultural_prevention": "Clean cultivation and proper weed management.",
                "sample_image": "images/diseases/cotton_healthy.jpg"
            }
        }
    },

    "sugarcane": {
        "category": "Cash Crops",
        "common_name": "Sugarcane",
        "kannada_name": "ಕಬ್ಬು (Sugarcane)",
        "diseases": {
            "red_rot": {
                "condition": "Sugarcane Red Rot",
                "kannada": "ಕಬ್ಬಿನ ಕೆಂಪು ಕೊಳೆ ರೋಗ (Red Rot)",
                "scientific_name": "Colletotrichum falcatum Went",
                "symptoms": [
                    "Longitudinal reddening of internal stalk pith tissue interrupted by distinct white transverse patches.",
                    "Red lesions with dark centers along midrib on the upper surface of leaves.",
                    "Alcoholic sour odor from split cane stalks with withered crowns."
                ],
                "cause": "Sett-borne fungal pathogen Colletotrichum falcatum spread through irrigation water, waterlogging, and infected setts.",
                "chemical_treatment": "Sett dip treatment in Carbendazim 50% WP @ 2 g/litre water before planting. Foliar spray of Thiophanate-methyl 70% WP @ 1.5 g/litre.",
                "organic_treatment": "Sett treatment with Trichoderma harzianum @ 10 g/litre; application of enriched compost with Pseudomonas fluorescens.",
                "cultural_prevention": "Use certified disease-free setts; practice hot water treatment (52°C for 30 min); avoid ratoon cropping in infected plots.",
                "sample_image": "images/diseases/sugarcane_red_rot.jpg"
            },
            "rust": {
                "condition": "Sugarcane Rust",
                "kannada": "ಕಬ್ಬಿನ ತುಕ್ಕು ರೋಗ (Sugarcane Rust)",
                "scientific_name": "Puccinia melanocephala H. Syd. & P. Syd.",
                "symptoms": [
                    "Small, elongated yellowish spots on both surfaces enlarging into brown to reddish-brown powdery pustules.",
                    "Surrounding leaf tissue dries out, giving fields a burnt reddish appearance."
                ],
                "cause": "Airborne fungal spores favored by high relative humidity (above 85%) and moderate temperatures (20-26°C).",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Pyraclostrobin 20% WG @ 1 g/litre at 15-day intervals.",
                "organic_treatment": "Foliar spray of cow urine (10%) or wettable sulfur (2.5 g/L).",
                "cultural_prevention": "Plant rust-resistant varieties like Co-86032; avoid excess nitrogen; improve drainage.",
                "sample_image": "images/diseases/sugarcane_rust.jpg"
            },
            "healthy": {
                "condition": "Healthy Sugarcane Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಕಬ್ಬು (Healthy Sugarcane)",
                "scientific_name": "Saccharum officinarum L. (Healthy)",
                "symptoms": ["Erect broad green leaf blades, thick solid internodes, and uniform vigorous tillering."],
                "cause": "Optimum irrigation scheduling, balanced N-P-K and micronutrients (Fe, Zn), and clean setts.",
                "chemical_treatment": "No treatment required.",
                "organic_treatment": "Trash mulching and application of vermicompost.",
                "cultural_prevention": "Proper earthing up and drainage.",
                "sample_image": "images/diseases/sugarcane_healthy.jpg"
            }
        }
    },

    # ---------------- PULSES & OILSEEDS ----------------
    "groundnut": {
        "category": "Pulses & Oilseeds",
        "common_name": "Groundnut (Peanut)",
        "kannada_name": "ಕಡಲೆಕಾಯಿ (Groundnut / Peanut)",
        "diseases": {
            "tikka_leaf_spot": {
                "condition": "Groundnut Tikka Disease (Early & Late Leaf Spot)",
                "kannada": "ಕಡಲೆಕಾಯಿ ತಿಕ್ಕಾ ರೋಗ (Tikka Leaf Spot)",
                "scientific_name": "Cercospora arachidicola & Phaeoisariopsis personata",
                "symptoms": [
                    "Circular dark brown to black spots with prominent bright yellow chlorotic halos on upper leaf lamina.",
                    "Late leaf spots are nearly black without yellow halos, leading to severe defoliation and weak pod filling."
                ],
                "cause": "Soil-borne and wind-borne spores thriving under prolonged cloudiness, warm temperatures (25-30°C), and high humidity.",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Hexaconazole 5% EC @ 2 ml/litre or Tebuconazole 25.9% EC @ 1 ml/litre at 35-40 days after sowing.",
                "organic_treatment": "Foliar spray of NSKE (5%) or Pseudomonas fluorescens @ 5 g/litre or Cow urine extract (10%).",
                "cultural_prevention": "Seed treatment with Trichoderma viride @ 4 g/kg seed; crop rotation with cereals; deep ploughing.",
                "sample_image": "images/diseases/groundnut_tikka_leaf_spot.jpg"
            },
            "rust": {
                "condition": "Groundnut Foliar Rust",
                "kannada": "ಕಡಲೆಕಾಯಿ ತುಕ್ಕು ರೋಗ (Groundnut Rust)",
                "scientific_name": "Puccinia arachidis Speg.",
                "symptoms": [
                    "Orange-brown circular pustules primarily on lower leaf surface rupturing the epidermis.",
                    "Severely infected leaves curl, dry, and remain attached to the plant giving a scorched appearance."
                ],
                "cause": "Airborne urediniospores favored by humid, rainy weather and temperatures between 20-25°C.",
                "chemical_treatment": "Spray Chlorothalonil 75% WP @ 2 g/litre or Hexaconazole 5% EC @ 2 ml/litre at initial appearance.",
                "organic_treatment": "Foliar spray of Wettable sulfur @ 2.5 g/litre or fermented butter milk (5%).",
                "cultural_prevention": "Use resistant varieties like ICGV-91114; intercrop with pearl millet or sorghum.",
                "sample_image": "images/diseases/groundnut_rust.jpg"
            },
            "healthy": {
                "condition": "Healthy Groundnut Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಕಡಲೆಕಾಯಿ (Healthy Groundnut)",
                "scientific_name": "Arachis hypogaea L. (Healthy)",
                "symptoms": ["Lush green four-foliolate leaves, active pegging, and sturdy root nodulation."],
                "cause": "Adequate soil calcium (Gypsum), balanced rhizobium activity, and prophylactic disease protection.",
                "chemical_treatment": "No fungicides needed.",
                "organic_treatment": "Apply Gypsum @ 200 kg/acre at 40-45 DAS.",
                "cultural_prevention": "Timely weeding and earthing up.",
                "sample_image": "images/diseases/groundnut_healthy.jpg"
            }
        }
    },

    # ---------------- VEGETABLES ----------------
    "potato": {
        "category": "Vegetables",
        "common_name": "Potato",
        "kannada_name": "ಆಲೂಗಡ್ಡೆ (Potato)",
        "diseases": {
            "late_blight": {
                "condition": "Potato Late Blight",
                "kannada": "ಆಲೂಗಡ್ಡೆ ತಡವಾದ ಕರಕಲು ರೋಗ (Late Blight)",
                "scientific_name": "Phytophthora infestans (Mont.) de Bary",
                "symptoms": [
                    "Water-soaked dark brownish-black lesions rapidly spreading from leaf tips and margins.",
                    "White cottony fungal down on underside of blighted leaves in humid weather.",
                    "Purplish-brown sunken dry rot on tubers extending internally."
                ],
                "cause": "Oomycete pathogen exploding during cool, moist weather (12-20°C) with persistent fog or rain.",
                "chemical_treatment": "Spray Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/litre or Cymoxanil 8% + Mancozeb 64% @ 2 g/litre or Dimethomorph @ 1 g/litre.",
                "organic_treatment": "Foliar spray of 1% Bordeaux mixture or Copper Oxychloride 50% WP @ 3 g/litre as prophylactic shield.",
                "cultural_prevention": "Use certified disease-free seed tubers; high earthing-up to prevent tuber infection; destroy haulms 10 days before harvest.",
                "sample_image": "images/diseases/potato_late_blight.jpg"
            },
            "healthy": {
                "condition": "Healthy Potato Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಆಲೂಗಡ್ಡೆ (Healthy Potato)",
                "scientific_name": "Solanum tuberosum L. (Healthy)",
                "symptoms": ["Lush dark green compound leaves, sturdy erect haulms, and uniform tuber bulking."],
                "cause": "Balanced N-P-K nutrition, optimum soil moisture, and prophylactic disease protection.",
                "chemical_treatment": "No fungicide required.",
                "organic_treatment": "Apply well-decomposed FYM and bio-fertilizers.",
                "cultural_prevention": "Earthing up at 30 and 45 days after planting.",
                "sample_image": "images/diseases/potato_healthy.jpg"
            }
        }
    },

    "turmeric": {
        "category": "Plantation & Spices",
        "common_name": "Turmeric",
        "kannada_name": "ಅರಿಶಿನ (Turmeric)",
        "diseases": {
            "leaf_blotch": {
                "condition": "Turmeric Leaf Blotch",
                "kannada": "ಅರಿಶಿನ ಎಲೆ ಕಪ್ಪು ಚುಕ್ಕೆ ರೋಗ (Leaf Blotch)",
                "scientific_name": "Taphrina maculans Butler",
                "symptoms": [
                    "Numerous small, rectangular to oblong dirty yellow to dark reddish-brown spots on upper surface.",
                    "Spots coalesce causing extensive blighting and premature drying of leaves, reducing rhizome yield."
                ],
                "cause": "Airborne fungus favored by warm, humid monsoon conditions (25-30°C) and heavy dews.",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Azoxystrobin 23% SC @ 1 ml/litre at 15-day intervals.",
                "organic_treatment": "Spray 1% Bordeaux mixture or Neem oil (3 ml/L).",
                "cultural_prevention": "Collect and destroy blighted foliage; use disease-free rhizomes.",
                "sample_image": "images/diseases/turmeric_leaf_blotch.jpg"
            },
            "healthy": {
                "condition": "Healthy Turmeric Crop",
                "kannada": "ಆರೋಗ್ಯಕರ ಅರಿಶಿನ (Healthy Turmeric)",
                "scientific_name": "Curcuma longa L. (Healthy)",
                "symptoms": ["Broad erect dark green leaves, clean pseudostem collars, and vigorous rhizome fingers."],
                "cause": "Proper raised bed drainage, organic mulching, and absence of foliar leaf blotch.",
                "chemical_treatment": "No fungicide needed.",
                "organic_treatment": "Mulch with green leaves @ 10-12 tonnes/ha.",
                "cultural_prevention": "Clean cultivation and solarization of seed beds.",
                "sample_image": "images/diseases/turmeric_leaf_blotch.jpg"
            }
        }
    },
    "tomato": {
        "category": "Vegetables",
        "common_name": "Tomato",
        "kannada_name": "ಟೊಮ್ಯಾಟೋ (Tomato)",
        "diseases": {
            "early_blight": {
                "condition": "Tomato Early Blight",
                "kannada": "ಟೊಮ್ಯಾಟೋ ಆರಂಭಿಕ ಕರಕಲು ರೋಗ (Early Blight)",
                "scientific_name": "Alternaria solani Sorauer",
                "symptoms": [
                    "Concentric dark brown circular spots (target board rings) surrounded by bright yellow chlorotic halos on older leaves.",
                    "Stem collar rot and sunken dark leathery spots at stem-end of fruits.",
                    "Premature leaf drop exposing fruits to sunscald."
                ],
                "cause": "Soil-borne and wind-splashed fungus Alternaria solani thriving under alternating wet and dry periods with warm temperatures (24-30°C).",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Azoxystrobin 23% SC @ 1 ml/litre or Difenoconazole 25% EC @ 0.5 ml/litre.",
                "organic_treatment": "Foliar spray of Trichoderma harzianum @ 5 g/litre or Copper Hydroxide @ 2 g/litre or Neem oil (3 ml/L).",
                "cultural_prevention": "Crop rotation with non-solanaceous crops; staking of plants to prevent soil contact; drip irrigation.",
                "sample_image": "images/diseases/tomato_early_blight.jpg"
            },
            "late_blight": {
                "condition": "Tomato Late Blight",
                "kannada": "ಟೊಮ್ಯಾಟೋ ತಡವಾದ ಕರಕಲು ರೋಗ (Late Blight)",
                "scientific_name": "Phytophthora infestans (Mont.) de Bary",
                "symptoms": [
                    "Large, irregular water-soaked dark brownish-black lesions rapidly spreading from leaf tips.",
                    "White cottony fungal down on underside of lesions during humid morning hours.",
                    "Firm, dark brown greasy rot on fruits with foul odor."
                ],
                "cause": "Oomycete pathogen exploding under cold, foggy, wet weather (12-22°C) with continuous high humidity (>90%).",
                "chemical_treatment": "Spray Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/litre or Dimethomorph 50% WP @ 1 g/litre or Cymoxanil 8% + Mancozeb 64% WP @ 2 g/litre.",
                "organic_treatment": "Bordeaux mixture (1%) or Copper Oxychloride 50% WP @ 3 g/litre as prophylactic shield.",
                "cultural_prevention": "Destroy blighted crop debris; ensure excellent field drainage; avoid overhead irrigation.",
                "sample_image": "images/diseases/tomato_late_blight.jpg"
            },
            "leaf_curl": {
                "condition": "Tomato Leaf Curl Virus (ToLCV)",
                "kannada": "ಟೊಮ್ಯಾಟೋ ಎಲೆ ಮುರುಟು ರೋಗ (Tomato Leaf Curl Virus)",
                "scientific_name": "Tomato leaf curl New Delhi virus (Begomovirus)",
                "symptoms": [
                    "Severe curling, puckering, crinkling, and reduction of leaf lamina size.",
                    "Pronounced interveinal yellowing (chlorosis) with stunted, bushy plant architecture.",
                    "Complete failure of flower drop and fruit setting."
                ],
                "cause": "Whitefly (Bemisia tabaci) vector transmission during dry, warm sunny days.",
                "chemical_treatment": "Vector management: Spray Cyantraniliprole 10.26% OD @ 1.8 ml/litre or Acetamiprid 20% SP @ 0.5 g/litre.",
                "organic_treatment": "Erect 20 yellow sticky traps/acre; spray NSKE 5% or Beauveria bassiana @ 5 g/litre.",
                "cultural_prevention": "Grow border crop of 2-3 rows of maize or sorghum; install 40-mesh insect-proof nylon nets in nursery.",
                "sample_image": "images/diseases/tomato_leaf_curl.jpg"
            },
            "healthy": {
                "condition": "Healthy Tomato Plant",
                "kannada": "ಆರೋಗ್ಯಕರ ಟೊಮ್ಯಾಟೋ (Healthy Tomato)",
                "scientific_name": "Solanum lycopersicum L. (Healthy)",
                "symptoms": ["Deep green compound leaflets, sturdy pubescent stems, bright yellow flowers, and firm glossy fruit set."],
                "cause": "Optimal calcium and boron balance, regular irrigation, and absence of fungal or viral infection.",
                "chemical_treatment": "No fungicides required.",
                "organic_treatment": "Apply calcium nitrate and boron foliar spray to prevent blossom end rot.",
                "cultural_prevention": "Proper staking, pruning of sucker branches, and weed-free beds.",
                "sample_image": "images/diseases/tomato_healthy.jpg"
            }
        }
    },

    "chili": {
        "category": "Vegetables",
        "common_name": "Chili (Pepper)",
        "kannada_name": "ಮೆಣಸಿನಕಾಯಿ (Chili / Pepper)",
        "diseases": {
            "anthracnose": {
                "condition": "Chili Anthracnose / Fruit Rot / Dieback",
                "kannada": "ಮೆಣಸಿನಕಾಯಿ ಕೊಳೆ ಮತ್ತು ಒಣಗು ರೋಗ (Anthracnose / Dieback)",
                "scientific_name": "Colletotrichum capsici (Syd.) Butler & Bisby",
                "symptoms": [
                    "Sunken circular or oblong dark lesions on ripening fruits with concentric rings of black acervuli.",
                    "Dieback of tender branches starting from twig tips progressing downwards, turning twigs straw-colored."
                ],
                "cause": "Seed-borne and air-borne fungal pathogen flourishing under warm, rainy weather (28-30°C) with high humidity (>80%).",
                "chemical_treatment": "Spray Azoxystrobin 23% SC @ 1 ml/litre or Difenoconazole 25% EC @ 0.5 ml/litre or Propiconazole 25% EC @ 1 ml/litre.",
                "organic_treatment": "Seed treatment with Trichoderma viride @ 4 g/kg seed; spray Pseudomonas fluorescens @ 5 g/litre.",
                "cultural_prevention": "Collect and burn infected twigs and mummified fruits; use seeds from disease-free pods; avoid overhead sprinkler watering.",
                "sample_image": "images/diseases/chili_anthracnose.jpg"
            },
            "leaf_curl": {
                "condition": "Chili Leaf Curl Virus",
                "kannada": "ಮೆಣಸಿನಕಾಯಿ ಎಲೆ ಮುರುಟು ರೋಗ (Chili Leaf Curl Virus)",
                "scientific_name": "Chilli leaf curl virus (Begomovirus)",
                "symptoms": [
                    "Upward curling, puckering, and reduction in leaf size accompanied by vein clearing.",
                    "Shortened internodes leading to severe dwarfing and bushy appearance with deformed fruits."
                ],
                "cause": "Whitefly (Bemisia tabaci) and thrips infestation during sunny, warm weather.",
                "chemical_treatment": "Vector spray: Fipronil 5% SC @ 2 ml/litre or Thiamethoxam 25% WG @ 0.4 g/litre or Diafenthiuron 50% WP @ 1.2 g/litre.",
                "organic_treatment": "Spray Neem oil (3 ml/L) or Pongamia oil (3 ml/L) + yellow sticky traps (15-20/acre).",
                "cultural_prevention": "Raise nursery under 40-mesh insect net; plant barrier crops like maize; rogue out infected plants early.",
                "sample_image": "images/diseases/chili_leaf_curl.jpg"
            },
            "healthy": {
                "condition": "Healthy Chili Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಮೆಣಸಿನಕಾಯಿ (Healthy Chili)",
                "scientific_name": "Capsicum annuum L. (Healthy)",
                "symptoms": ["Vibrant glossy green leaves with smooth lamina, healthy white floral buds, and vigorous pod elongation."],
                "cause": "Balanced nutrition, proper micro-irrigation, and proactive sucking pest management.",
                "chemical_treatment": "No fungicide required.",
                "organic_treatment": "Periodic spray of Panchagavya (3%) or seaweed extract.",
                "cultural_prevention": "Raised bed planting with silver-black plastic mulch.",
                "sample_image": "images/diseases/chili_healthy.jpg"
            }
        }
    },

    "onion": {
        "category": "Vegetables",
        "common_name": "Onion",
        "kannada_name": "ಈರುಳ್ಳಿ (Onion)",
        "diseases": {
            "purple_blotch": {
                "condition": "Onion Purple Blotch",
                "kannada": "ಈರುಳ್ಳಿ ನೇರಳೆ ಮಚ್ಚೆ ರೋಗ (Purple Blotch)",
                "scientific_name": "Alternaria porri (Ellis) Cif.",
                "symptoms": [
                    "Small, sunken, water-soaked oval spots with characteristic purple or dark violet centers.",
                    "Spots enlarge, coalesce, and girdle the tubular leaves, causing leaves to break and fall over prematurely.",
                    "Severely hampers bulb bulking and post-harvest storage life."
                ],
                "cause": "Airborne fungus Alternaria porri triggered by warm humid weather (24-30°C) with frequent showers or heavy dews.",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Tebuconazole 25.9% EC @ 1 ml/litre or Iprodione 50% WP @ 2 g/litre with a sticker.",
                "organic_treatment": "Foliar spray of Trichoderma harzianum @ 5 g/litre or Copper Oxychloride @ 2.5 g/litre.",
                "cultural_prevention": "Follow 3-year crop rotation; maintain good field drainage; use sticker/spreader like Sandovit or Teepol in spray.",
                "sample_image": "images/diseases/onion_purple_blotch.jpg"
            },
            "healthy": {
                "condition": "Healthy Onion Crop",
                "kannada": "ಆರೋಗ್ಯಕರ ಈರುಳ್ಳಿ (Healthy Onion)",
                "scientific_name": "Allium cepa L. (Healthy)",
                "symptoms": ["Erect dark green hollow tubular leaves, clean pseudostem neck, and firm bulb expansion."],
                "cause": "Balanced sulfur and potash nutrition, proper irrigation intervals, and weed-free beds.",
                "chemical_treatment": "No fungicide required.",
                "organic_treatment": "Apply neem cake and mycorrhiza bio-fertilizer.",
                "cultural_prevention": "Raised bed method and withhold irrigation 15 days before harvest.",
                "sample_image": "images/diseases/onion_healthy.jpg"
            }
        }
    },

    "okra": {
        "category": "Vegetables",
        "common_name": "Okra (Bhendi)",
        "kannada_name": "ಬೆಂಡೆಕಾಯಿ (Okra / Bhendi)",
        "diseases": {
            "yellow_vein_mosaic": {
                "condition": "Okra Yellow Vein Mosaic Virus (YVMV)",
                "kannada": "ಬೆಂಡೆ ಹಳದಿ ನರ ರೋಗ (Yellow Vein Mosaic Virus)",
                "scientific_name": "Bhendi yellow vein mosaic virus (Begomovirus)",
                "symptoms": [
                    "Homogenous network of bright yellow veins contrasting sharply with green leaf tissue.",
                    "In severe infections, entire leaves turn golden yellow, accompanied by stunted growth.",
                    "Fruits become small, hard, yellowish-white, and unmarketable."
                ],
                "cause": "Whitefly (Bemisia tabaci) vector transmission during warm summer and monsoon seasons.",
                "chemical_treatment": "Vector suppression: Spray Thiamethoxam 25% WG @ 0.4 g/litre or Acetamiprid 20% SP @ 0.5 g/litre or Flonicamid 50% WG @ 0.3 g/litre.",
                "organic_treatment": "Install yellow sticky traps; foliar spray of Neem oil 10,000 ppm @ 2 ml/litre.",
                "cultural_prevention": "Plant resistant hybrid varieties (e.g. Arka Anamika, Parbhani Kranti); rogue out infected seedlings.",
                "sample_image": "images/diseases/okra_yellow_vein_mosaic.jpg"
            },
            "healthy": {
                "condition": "Healthy Okra Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಬೆಂಡೆ (Healthy Okra)",
                "scientific_name": "Abelmoschus esculentus (L.) Moench (Healthy)",
                "symptoms": ["Large deep green palmately lobed leaves, continuous tender fruit formation, and absence of vein chlorosis."],
                "cause": "Adequate soil organic matter, balanced fertilization, and effective whitefly control.",
                "chemical_treatment": "No fungicides needed.",
                "organic_treatment": "Apply liquid bio-fertilizers and vermicompost.",
                "cultural_prevention": "Regular picking and clean weed-free cultivation.",
                "sample_image": "images/diseases/okra_healthy.jpg"
            }
        }
    },

    # ---------------- FRUITS ----------------
    "banana": {
        "category": "Fruits",
        "common_name": "Banana",
        "kannada_name": "ಬಾಳೆ (Banana)",
        "diseases": {
            "sigatoka": {
                "condition": "Banana Sigatoka Leaf Spot",
                "kannada": "ಬಾಳೆ ಸಿಗಾಟೋಕ ಎಲೆ ಚುಕ್ಕೆ ರೋಗ (Sigatoka Leaf Spot)",
                "scientific_name": "Pseudocercospora musae / fijiensis",
                "symptoms": [
                    "Small spindle-shaped dark brown to black linear streaks running parallel to leaf veins.",
                    "Streaks enlarge with sunken grey center surrounded by yellow halos, causing extensive leaf blade necrosis.",
                    "Premature ripening and uneven filling of banana fingers."
                ],
                "cause": "Airborne and water-splashed fungus favored by high temperatures (25-30°C) and continuous humidity (>85%).",
                "chemical_treatment": "Foliar spray of Propiconazole 25% EC @ 1 ml/litre or Carbendazim 50% WP @ 1 g/litre or Mineral oil @ 10 ml/L at monthly intervals.",
                "organic_treatment": "Foliar spray of Pseudomonas fluorescens @ 5 g/litre or 1% Bordeaux mixture.",
                "cultural_prevention": "De-leafing of infected leaves and burning outside field; ensure good drainage and weed sanitation.",
                "sample_image": "images/diseases/banana_sigatoka.jpg"
            },
            "panama_wilt": {
                "condition": "Banana Panama Wilt",
                "kannada": "ಬಾಳೆ ಪನಾಮ ಸೊರಗು ರೋಗ (Panama Wilt)",
                "scientific_name": "Fusarium oxysporum f. sp. cubense",
                "symptoms": [
                    "Yellowing of lower leaf margins progressing inward along leaf petiole toward midrib.",
                    "Leaves buckle at petiole base and hang down skirt-like around pseudostem.",
                    "Internal vascular discoloration (reddish-brown streaks) inside corm and pseudostem."
                ],
                "cause": "Persistent soil-borne vascular fungus invading through roots, favored by poorly drained acid soils.",
                "chemical_treatment": "Soil drenching around root zone with Carbendazim 50% WP @ 2 g/litre or Thiophanate-methyl @ 2 g/litre.",
                "organic_treatment": "Soil application of Trichoderma viride @ 50 g/plant mixed with 5 kg FYM and neem cake at planting.",
                "cultural_prevention": "Grow resistant cultivars like Grand Naine or Cavendish; avoid flood irrigation from infected plots; crop rotation with paddy.",
                "sample_image": "images/diseases/banana_panama_wilt.jpg"
            },
            "healthy": {
                "condition": "Healthy Banana Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಬಾಳೆ (Healthy Banana)",
                "scientific_name": "Musa acuminata Colla (Healthy)",
                "symptoms": ["Magnificent broad vibrant green leaf canopy, robust pseudostem girth, and healthy bunch development."],
                "cause": "Abundant organic nutrition, balanced potassium supplementation, and proactive nematode/wilt prevention.",
                "chemical_treatment": "No fungicide required.",
                "organic_treatment": "Apply Neem cake @ 250 g and Arka Microbial Consortium @ 20 g/plant.",
                "cultural_prevention": "Drip fertigation and regular de-suckering leaving only one follower sucker.",
                "sample_image": "images/diseases/banana_healthy.jpg"
            }
        }
    },

    "mango": {
        "category": "Fruits",
        "common_name": "Mango",
        "kannada_name": "ಮಾವಿನ ಹಣ್ಣು (Mango)",
        "diseases": {
            "anthracnose": {
                "condition": "Mango Anthracnose & Blossom Blight",
                "kannada": "ಮಾವಿನ ಆಂಥ್ರಾಕ್ನೋಸ್ ಮತ್ತು ಹೂಗೊಂಚಲು ರೋಗ (Anthracnose)",
                "scientific_name": "Colletotrichum gloeosporioides (Penz.) Penz. & Sacc.",
                "symptoms": [
                    "Irregular dark brown necrotic spots on leaves merging into large blighted areas, causing shot holes.",
                    "Blackening and drop of panicle blossoms (blossom blight) resulting in severe fruit set failure.",
                    "Tear-stain black lesions on developing fruits leading to post-harvest fruit rot."
                ],
                "cause": "Fungal pathogen surviving on twigs and fallen leaves, spread by splashing raindrops during rainy or cloudy bloom periods.",
                "chemical_treatment": "Foliar spray of Azoxystrobin 23% SC @ 1 ml/litre or Carbendazim 50% WP @ 1 g/litre or Copper Oxychloride 50% WP @ 2.5 g/litre.",
                "organic_treatment": "Spray 1% Bordeaux mixture before flowering; apply Trichoderma harzianum @ 5 g/litre.",
                "cultural_prevention": "Prune dead diseased twigs and spray tree canopy post-harvest; maintain orchard hygiene.",
                "sample_image": "images/diseases/mango_anthracnose.jpg"
            },
            "powdery_mildew": {
                "condition": "Mango Powdery Mildew",
                "kannada": "ಮಾವಿನ ಬೂದಿ ರೋಗ (Powdery Mildew)",
                "scientific_name": "Oidium mangiferae Berthet",
                "symptoms": [
                    "White powdery superficial fungal coating on inflorescence panicles, tender leaves, and young marble-sized fruits.",
                    "Infected flower buds fail to open and drop prematurely, causing up to 80% crop loss."
                ],
                "cause": "Airborne spores favored by cloudy weather, high humidity (60-80%), and cool dry nights (10-15°C) during flowering.",
                "chemical_treatment": "Spray Wettable Sulfur 80% WP @ 2.5 g/litre or Hexaconazole 5% EC @ 1 ml/litre or Dinocap 48% EC @ 1 ml/litre at panicle emergence.",
                "organic_treatment": "Foliar spray of Potassium Bicarbonate (5 g/L) or Neem oil (3 ml/L).",
                "cultural_prevention": "Ensure good sunlight penetration by pruning inner criss-cross branches; timely preventive sprays.",
                "sample_image": "images/diseases/mango_powdery_mildew.jpg"
            },
            "healthy": {
                "condition": "Healthy Mango Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಮಾವು (Healthy Mango)",
                "scientific_name": "Mangifera indica L. (Healthy)",
                "symptoms": ["Lustrous dark green lanceolate leaves, vigorous panicle emergence, and clean developing fruitlets."],
                "cause": "Adequate tree spacing, balanced post-harvest nutrition, and effective pest/disease management.",
                "chemical_treatment": "No chemical treatment needed.",
                "organic_treatment": "Apply bone meal, neem cake, and bio-fertilizers in tree basin.",
                "cultural_prevention": "Centre opening of tree canopy to maximize sunlight penetration.",
                "sample_image": "images/diseases/mango_healthy.jpg"
            }
        }
    },

    "pomegranate": {
        "category": "Fruits",
        "common_name": "Pomegranate",
        "kannada_name": "ದಾಳಿಂಬೆ (Pomegranate)",
        "diseases": {
            "bacterial_blight": {
                "condition": "Pomegranate Bacterial Blight (Telya Disease)",
                "kannada": "ದಾಳಿಂಬೆ ತೇಲ್ಯ ರೋಗ (Bacterial Blight / Telya)",
                "scientific_name": "Xanthomonas axonopodis pv. punicae",
                "symptoms": [
                    "Small, water-soaked dark brown to black oily spots surrounded by prominent yellow chlorotic halos on leaves.",
                    "Prominent black star-shaped or 'L' and 'Y' shaped cracking lesions on fruit rind with oily margins.",
                    "Black nodal cankers on twigs causing dieback and stem breakage."
                ],
                "cause": "Bacterium entering through stomata and wounds, proliferating rapidly during cloudy rainy monsoon weather (28-34°C).",
                "chemical_treatment": "Spray Copper Oxychloride 50% WP @ 2.5 g/litre + Streptocycline @ 0.5 g/litre or 2-Bromo-2-nitropropane-1,3-diol (Bacteramycin) @ 0.5 g/litre at 10-day intervals.",
                "organic_treatment": "Spray 1% Bordeaux mixture; root application of Pseudomonas fluorescens @ 20 g/plant.",
                "cultural_prevention": "Strict orchard sanitation: prune and burn infected twigs and fruits; paste stem cuts with Bordeaux paste (10%); sanitize secateurs with Dettol.",
                "sample_image": "images/diseases/pomegranate_bacterial_blight.jpg"
            },
            "anthracnose": {
                "condition": "Pomegranate Anthracnose",
                "kannada": "ದಾಳಿಂಬೆ ಕಪ್ಪು ಚುಕ್ಕೆ ರೋಗ (Anthracnose)",
                "scientific_name": "Colletotrichum gloeosporioides",
                "symptoms": [
                    "Circular reddish-brown to dark spots on leaves and fruits.",
                    "Spots on fruits turn sunken and leathery, causing premature fruit drop."
                ],
                "cause": "Fungal pathogen favored by high humidity, warm temperature, and rain splash.",
                "chemical_treatment": "Spray Difenoconazole 25% EC @ 1 ml/litre or Propiconazole 25% EC @ 1 ml/litre or Azoxystrobin @ 1 ml/litre.",
                "organic_treatment": "Foliar spray of Neem oil (3 ml/L) or Trichoderma harzianum @ 5 g/litre.",
                "cultural_prevention": "Collect and destroy mummified fruits; prune inner dense foliage.",
                "sample_image": "images/diseases/pomegranate_anthracnose.jpg"
            },
            "healthy": {
                "condition": "Healthy Pomegranate Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ದಾಳಿಂಬೆ (Healthy Pomegranate)",
                "scientific_name": "Punica granatum L. (Healthy)",
                "symptoms": ["Glossy elliptical deep green leaves, vibrant scarlet flowers, and smooth unblemished developing fruit rinds."],
                "cause": "Optimum orchard hygiene, drip fertigation with micronutrients (Zinc, Boron), and zero pathogen presence.",
                "chemical_treatment": "No fungicide required.",
                "organic_treatment": "Basal application of neem cake and bio-consortium.",
                "cultural_prevention": "Timely Bahar treatment regulation and strict sanitation.",
                "sample_image": "images/diseases/pomegranate_healthy.jpg"
            }
        }
    },

    "grapes": {
        "category": "Fruits",
        "common_name": "Grapes",
        "kannada_name": "ದ್ರಾಕ್ಷಿ (Grapes)",
        "diseases": {
            "downy_mildew": {
                "condition": "Grapevine Downy Mildew",
                "kannada": "ದ್ರಾಕ್ಷಿ ಡೌನಿ ಮಿಲ್ಡ್ಯೂ ರೋಗ (Downy Mildew)",
                "scientific_name": "Plasmopara viticola (Berk. & M.A. Curtis) Berl. & De Toni",
                "symptoms": [
                    "Yellowish-green translucent 'oil spots' on upper surface of leaves.",
                    "Dense delicate white cottony down on corresponding lower leaf surface during high humidity.",
                    "Infected flower clusters and young berries turn brown, wither, and drop."
                ],
                "cause": "Water-mold oomycete favored by rainy periods with temperatures 20-25°C and continuous leaf wetness.",
                "chemical_treatment": "Spray Dimethomorph 50% WP @ 1 g/litre or Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/litre or Cymoxanil + Mancozeb @ 2 g/litre.",
                "organic_treatment": "Prophylactic spray of 1% Bordeaux mixture or Potassium Phosphite @ 3 ml/litre.",
                "cultural_prevention": "Canopy management to ensure airflow; prune bottom leaves near ground; avoid water accumulation.",
                "sample_image": "images/diseases/grapes_downy_mildew.jpg"
            },
            "powdery_mildew": {
                "condition": "Grapevine Powdery Mildew",
                "kannada": "ದ್ರಾಕ್ಷಿ ಬೂದಿ ರೋಗ (Powdery Mildew)",
                "scientific_name": "Uncinula necator (Schwein.) Burrill",
                "symptoms": [
                    "White to ash-grey powdery patches covering upper leaf surfaces, green shoots, and berries.",
                    "Infected berries crack open exposing seeds, fail to ripen, and become sour."
                ],
                "cause": "Airborne fungus flourishing in warm, dry weather (25-32°C) with moderate humidity and shaded canopies.",
                "chemical_treatment": "Spray Wettable Sulfur 80% WP @ 2 g/litre or Penconazole 10% EC @ 0.5 ml/litre or Tebuconazole @ 0.75 ml/litre.",
                "organic_treatment": "Spray Ampelomyces quisqualis bio-agent @ 5 g/litre or Baking Soda solution (5 g/L).",
                "cultural_prevention": "Thinning of bunches and shoot positioning to improve aeration and light penetration.",
                "sample_image": "images/diseases/grapes_powdery_mildew.jpg"
            },
            "healthy": {
                "condition": "Healthy Grapevine Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ದ್ರಾಕ್ಷಿ (Healthy Grapes)",
                "scientific_name": "Vitis vinifera L. (Healthy)",
                "symptoms": ["Lush palmately lobed green canopy, vigorous cane elongation, and uniform healthy berry bunch development."],
                "cause": "Optimal canopy trellising, balanced fertigation, and proactive disease forecasting.",
                "chemical_treatment": "No fungicide required.",
                "organic_treatment": "Apply balanced micronutrient foliar spray.",
                "cultural_prevention": "Timely foundation and forward pruning schedules.",
                "sample_image": "images/diseases/grapes_healthy.jpg"
            }
        }
    },

    "citrus": {
        "category": "Fruits",
        "common_name": "Citrus (Lemon / Orange / Mosambi)",
        "kannada_name": "ನಿಂಬೆ / ಕಿತ್ತಳೆ (Citrus / Lemon)",
        "diseases": {
            "canker": {
                "condition": "Citrus Canker",
                "kannada": "ನಿಂಬೆ ಕ್ಯಾಂಕರ್ ರೋಗ (Citrus Canker)",
                "scientific_name": "Xanthomonas citri subsp. citri",
                "symptoms": [
                    "Raised corky, rough brownish eruptions (crater-like pustules) with oily margins and bright yellow halos on leaves and twigs.",
                    "Corky rough eruptions on fruit rind reducing market grade and value."
                ],
                "cause": "Bacterial pathogen spread by wind-driven rain and citrus leaf miner larval damage.",
                "chemical_treatment": "Foliar spray of Copper Oxychloride 50% WP @ 2.5 g/litre + Streptocycline @ 0.1 g/litre at 15-day intervals.",
                "organic_treatment": "Spray 1% Bordeaux mixture or NSKE 5% to manage citrus leaf miner vector.",
                "cultural_prevention": "Prune and burn canker-infected twigs before monsoon; install windbreaks around orchards.",
                "sample_image": "images/diseases/citrus_canker.jpg"
            },
            "greening": {
                "condition": "Citrus Greening (Huanglongbing)",
                "kannada": "ಸಿಟ್ರಸ್ ಗ್ರೀನಿಂಗ್ ರೋಗ (Citrus Greening / HLB)",
                "scientific_name": "Candidatus Liberibacter asiaticus",
                "symptoms": [
                    "Asymmetric blotchy mottle chlorosis across leaf blade veins (yellow islands in green tissue).",
                    "Upright small chlorotic leaves (zinc deficiency like), twig dieback, and lopsided bitter fruits."
                ],
                "cause": "Phloem-limited fastidious bacterium transmitted by Asian citrus psyllid (Diaphorina citri).",
                "chemical_treatment": "Control psyllid vector: Spray Imidacloprid 17.8% SL @ 0.5 ml/litre or Thiamethoxam 25% WG @ 0.3 g/litre.",
                "organic_treatment": "Foliar spray of zinc sulfate + ferrous sulfate + lime; apply neem oil (3 ml/L).",
                "cultural_prevention": "Plant certified disease-free budded saplings; rogue out severely infected trees.",
                "sample_image": "images/diseases/citrus_greening.jpg"
            },
            "healthy": {
                "condition": "Healthy Citrus Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ನಿಂಬೆ (Healthy Citrus)",
                "scientific_name": "Citrus limon / aurantifolia (Healthy)",
                "symptoms": ["Lustrous deep green oval leaves, vigorous flushing, fragrant white blossoms, and clean smooth fruit set."],
                "cause": "Balanced micronutrient management, proper basin irrigation, and pest-free orchard.",
                "chemical_treatment": "No fungicide needed.",
                "organic_treatment": "Apply compost and bio-fertilizers in tree root basin.",
                "cultural_prevention": "Avoid waterlogging around main tree collar.",
                "sample_image": "images/diseases/citrus_healthy.jpg"
            }
        }
    },

    # ---------------- PLANTATION & SPICES ----------------
    "coffee": {
        "category": "Plantation & Spices",
        "common_name": "Coffee",
        "kannada_name": "ಕಾಫಿ (Coffee)",
        "diseases": {
            "leaf_rust": {
                "condition": "Coffee Leaf Rust",
                "kannada": "ಕಾಫಿ ಎಲೆ ತುಕ್ಕು ರೋಗ (Coffee Leaf Rust)",
                "scientific_name": "Hemileia vastatrix Berk. & Broome",
                "symptoms": [
                    "Circular powdery orange-yellow spots on the underside of leaves corresponding to chlorotic spots on upper side.",
                    "Spots coalesce, turn dark brown, and lead to massive premature defoliation and severe berry yield collapse."
                ],
                "cause": "Airborne and rain-splashed obligate fungus flourishing in warm, shaded, humid weather (22-26°C) with leaf wetness.",
                "chemical_treatment": "Spray 0.5% neutral Bordeaux mixture before southwest monsoon (May-June) and post-monsoon (September-October), or Triadimefon 25% WP @ 0.5 g/litre or Hexaconazole 5% EC @ 1 ml/litre.",
                "organic_treatment": "Apply 1% Bordeaux mixture; spray Trichoderma viride @ 5 g/litre with jaggery.",
                "cultural_prevention": "Prune shade trees to ensure 40-50% filtered sunlight; cultivate tolerant selection lines like Sln-7.9, Chandragiri, or Sln-9.",
                "sample_image": "images/diseases/coffee_leaf_rust.jpg"
            },
            "healthy": {
                "condition": "Healthy Coffee Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಕಾಫಿ (Healthy Coffee)",
                "scientific_name": "Coffea arabica / canephora (Healthy)",
                "symptoms": ["Glossy dark green coriaceous leaves with wavy margins, sturdy lateral branches, and dense clusters of green berries."],
                "cause": "Optimum two-tier shade management, balanced organic manuring, and prophylactic Bordeaux sprays.",
                "chemical_treatment": "No chemical fungicides needed.",
                "organic_treatment": "Apply well-decomposed cattle manure, bone meal, and neem cake.",
                "cultural_prevention": "Timely handling and centering pruning post-harvest.",
                "sample_image": "images/diseases/coffee_healthy.jpg"
            }
        }
    },

    "arecanut": {
        "category": "Plantation & Spices",
        "common_name": "Arecanut (Betel Nut)",
        "kannada_name": "ಅಡಿಕೆ (Arecanut / Supari)",
        "diseases": {
            "koleroga": {
                "condition": "Arecanut Koleroga / Fruit Rot (Mahali)",
                "kannada": "ಅಡಿಕೆ ಕೊಳೆ ರೋಗ / ಮಹಾಲಿ (Koleroga / Fruit Rot)",
                "scientific_name": "Phytophthora meadii McRae",
                "symptoms": [
                    "Water-soaked dark lesions on the surface of developing green arecanut buttons and nuts.",
                    "White felty fungal mycelium covers infected nuts, causing massive premature nut drop (Mahali).",
                    "Crown rot in advanced stages leading to complete toppling of the palm head."
                ],
                "cause": "Fungal-like oomycete spreading aggressively during heavy torrential southwest monsoon rains with continuous cloudiness and 100% humidity.",
                "chemical_treatment": "Prophylactic canopy spray of 1% Bordeaux mixture with rosin soap/adhesive sticker before onset of monsoon rains, repeated 40-45 days later. Or spray Metalaxyl + Mancozeb @ 2.5 g/litre.",
                "organic_treatment": "Apply 1% Bordeaux mixture thoroughly covering bunches; tie polybag covers over bunches.",
                "cultural_prevention": "Tie polythene covers over arecanut bunches before monsoon onset; collect and burn fallen dropped nuts; clear drainage trenches in garden.",
                "sample_image": "images/diseases/arecanut_koleroga.jpg"
            },
            "healthy": {
                "condition": "Healthy Arecanut Palm",
                "kannada": "ಆರೋಗ್ಯಕರ ಅಡಿಕೆ (Healthy Arecanut)",
                "scientific_name": "Areca catechu L. (Healthy)",
                "symptoms": ["Graceful deep green crown of pinnate fronds, sturdy erect trunk, and heavy dense bunches of nuts."],
                "cause": "Proper deep trench drainage in coastal/malnad regions, balanced N-P-K and organic mulch.",
                "chemical_treatment": "No chemical treatment needed.",
                "organic_treatment": "Apply green manure, neem cake, and bio-consortium in palm basins.",
                "cultural_prevention": "Ensure good drainage trenches to prevent rainwater stagnation during monsoons.",
                "sample_image": "images/diseases/arecanut_healthy.jpg"
            }
        }
    },

    "ginger": {
        "category": "Plantation & Spices",
        "common_name": "Ginger / Turmeric",
        "kannada_name": "ಶುಂಠಿ / ಅರಿಶಿನ (Ginger / Turmeric)",
        "diseases": {
            "rhizome_rot": {
                "condition": "Ginger Rhizome Soft Rot",
                "kannada": "ಶುಂಠಿ ಗೆಡ್ಡೆ ಕೊಳೆ ರೋಗ (Rhizome Soft Rot)",
                "scientific_name": "Pythium aphanidermatum (Edson) Fitzp.",
                "symptoms": [
                    "Yellowing of lower leaves progressing upward along leaf margins with water-soaked pseudostem collar.",
                    "Pseudostem pulls out easily with foul decaying odor, and underground rhizomes turn soft and pulpy."
                ],
                "cause": "Soil-borne oomycete pathogen thriving in waterlogged, poorly drained soils during monsoon showers (25-30°C).",
                "chemical_treatment": "Rhizome seed dip and soil drenching with Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/litre or Copper Oxychloride 50% WP @ 3 g/litre.",
                "organic_treatment": "Rhizome treatment with Trichoderma harzianum @ 10 g/kg seed; drench with Pseudomonas fluorescens @ 10 g/litre.",
                "cultural_prevention": "Plant on raised broad beds (30 cm height); ensure excellent sub-surface drainage; use healthy seed rhizomes.",
                "sample_image": "images/diseases/ginger_rhizome_rot.jpg"
            },
            "leaf_blotch": {
                "condition": "Turmeric Leaf Blotch",
                "kannada": "ಅರಿಶಿನ ಎಲೆ ಕಪ್ಪು ಚುಕ್ಕೆ ರೋಗ (Leaf Blotch)",
                "scientific_name": "Taphrina maculans / Colletotrichum curcumae",
                "symptoms": [
                    "Numerous small, rectangular to oblong dirty yellow to dark brown spots on both surfaces of leaves.",
                    "Spots coalesce causing extensive premature drying of leaf blades."
                ],
                "cause": "Airborne fungus favored by warm, humid monsoon conditions.",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Azoxystrobin @ 1 ml/litre.",
                "organic_treatment": "Spray 1% Bordeaux mixture or NSKE 5%.",
                "cultural_prevention": "Collect and destroy blighted foliage; use disease-free rhizomes.",
                "sample_image": "images/diseases/turmeric_leaf_blotch.jpg"
            },
            "healthy": {
                "condition": "Healthy Ginger / Turmeric Crop",
                "kannada": "ಆರೋಗ್ಯಕರ ಶುಂಠಿ/ಅರಿಶಿನ (Healthy Ginger)",
                "scientific_name": "Zingiber officinale / Curcuma longa (Healthy)",
                "symptoms": ["Lush upright dark green shoots, clean firm rhizome collars, and vigorous tillering."],
                "cause": "Proper raised bed drainage, organic mulching, and absence of soil-borne Pythium.",
                "chemical_treatment": "No fungicide needed.",
                "organic_treatment": "Heavy mulching with green leaves (10-12 tonnes/ha) at planting and 45 DAS.",
                "cultural_prevention": "Clean cultivation and solarization of nursery beds.",
                "sample_image": "images/diseases/ginger_healthy.jpg"
            }
        }
    },

    # ---------------- COMMERCIAL FLOWERS ----------------
    "rose": {
        "category": "Commercial Flowers",
        "common_name": "Rose",
        "kannada_name": "ಗುಲಾಬಿ (Rose)",
        "diseases": {
            "powdery_mildew": {
                "condition": "Rose Powdery Mildew",
                "kannada": "ಗುಲಾಬಿ ಬೂದಿ ರೋಗ (Powdery Mildew)",
                "scientific_name": "Podosphaera pannosa (Wallr.: Fr.) de Bary",
                "symptoms": [
                    "White to light grey powdery fungal coating on flower buds, pedicels, and young tender leaves.",
                    "Unopened flower buds become distorted, turn brown, and fail to open normally.",
                    "Leaves curl upward, wrinkle, and exhibit severe chlorotic yellow patches beneath fungal coating."
                ],
                "cause": "Airborne fungus Podosphaera pannosa flourishing under high relative humidity (70-90%), warm dry daytime temperatures (18-28°C), and shaded canopy.",
                "chemical_treatment": "Spray Hexaconazole 5% EC @ 2 ml/litre or Wettable Sulfur 80% WP @ 2.5 g/litre or Myclobutanil 10% WP @ 1 g/litre at 10-14 day intervals.",
                "organic_treatment": "Spray Neem oil (3 ml/L with soap) or Potassium Bicarbonate / Baking Soda solution (5 g/L) or Trichoderma harzianum @ 5 g/litre.",
                "cultural_prevention": "Prune infected shoot tips; avoid late-evening overhead sprinkler irrigation; ensure adequate sunlight and bush spacing.",
                "sample_image": "images/diseases/rose_powdery_mildew.jpg"
            },
            "black_spot": {
                "condition": "Rose Black Spot",
                "kannada": "ಗುಲಾಬಿ ಕಪ್ಪು ಚುಕ್ಕೆ ರೋಗ (Black Spot)",
                "scientific_name": "Diplocarpon rosae (Fr.) F.A. Wolf",
                "symptoms": [
                    "Circular black spots with fringed, feathery margins on upper leaf surfaces.",
                    "Surrounding leaf tissue turns yellow (chlorosis), leading to extensive premature leaf drop.",
                    "Weakened stems with reduced flowering and stunted bush growth."
                ],
                "cause": "Fungal pathogen Diplocarpon rosae spread through splashing raindrops and overhead irrigation when leaves remain wet for 6+ hours.",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Chlorothalonil 75% WP @ 2 g/litre or Trifloxystrobin + Tebuconazole @ 0.5 g/litre.",
                "organic_treatment": "Apply Copper Hydroxide spray (2 g/litre) or Cow urine extract (10%) or Bordeaux mixture (1%) at 12-day intervals.",
                "cultural_prevention": "Collect and destroy fallen infected leaves; prune lower branches to avoid soil splash; irrigate only at base.",
                "sample_image": "images/diseases/rose_black_spot.jpg"
            },
            "healthy": {
                "condition": "Healthy Rose Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಗುಲಾಬಿ (Healthy Rose)",
                "scientific_name": "Rosa hybrida L. (Healthy)",
                "symptoms": ["Vibrant green leaves with intact margins, firm floral buds, and vigorous flowering."],
                "cause": "Optimal photosynthetic vigor, balanced soil nutrition, and absence of fungal or viral infection.",
                "chemical_treatment": "No chemical fungicides required for healthy rose plants.",
                "organic_treatment": "Apply compost tea or seaweed extract monthly to boost plant immunity.",
                "cultural_prevention": "Maintain balanced N-P-K fertilization, timely pruning, and well-drained soil.",
                "sample_image": "images/diseases/rose_healthy.jpg"
            }
        }
    },

    "apple": {
        "category": "Fruits",
        "common_name": "Apple",
        "kannada_name": "ಸೇಬು (Apple)",
        "diseases": {
            "scab": {
                "condition": "Apple Scab",
                "kannada": "ಸೇಬು ಸ್ಕ್ಯಾಬ್ ರೋಗ (Apple Scab)",
                "scientific_name": "Venturia inaequalis (Cooke) G. Winter",
                "symptoms": [
                    "Olive-green to dark brown velvety circular spots on leaves with indistinct margins.",
                    "Spots become raised, corky, and scab-like on fruit surface, causing misshapen and cracked fruits."
                ],
                "cause": "Fungus overwintering in fallen leaves, releasing ascospores during spring rain and cool moist weather (15-22°C).",
                "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Dodine 65% WP @ 1 g/litre or Difenoconazole 25% EC @ 0.5 ml/litre at petal fall.",
                "organic_treatment": "Foliar spray of 1% Bordeaux mixture or Lime sulfur @ 5 ml/litre.",
                "cultural_prevention": "Collect and destroy fallen leaf litter in autumn; ensure open tree canopy pruning.",
                "sample_image": "images/diseases/apple_scab.jpg"
            },
            "healthy": {
                "condition": "Healthy Apple Foliage",
                "kannada": "ಆರೋಗ್ಯಕರ ಸೇಬು (Healthy Apple)",
                "scientific_name": "Malus domestica Borkh. (Healthy)",
                "symptoms": ["Lush green serrated leaves, healthy floral clusters, and smooth expanding fruitlets."],
                "cause": "Proper winter chilling, balanced orchard nutrition, and timely prophylactic sprays.",
                "chemical_treatment": "No chemical treatment needed.",
                "organic_treatment": "Apply organic manure and bio-fertilizers in tree basin.",
                "cultural_prevention": "Proper winter pruning and orchard sanitation.",
                "sample_image": "images/diseases/apple_healthy.jpg"
            }
        }
    }
}


def get_icar_profile(user_crop: str, opencv: dict = None) -> dict:
    """Diagnose specific disease for user crop using OpenCV pathology indicators."""
    if not user_crop:
        return None

    c_low = user_crop.strip().lower()

    # Crop alias resolution
    aliases = {
        "paddy": "rice", "wheat": "wheat", "corn": "maize", "makka": "maize",
        "cotton": "cotton", "kapas": "cotton", "sugarcane": "sugarcane", "cane": "sugarcane",
        "peanut": "groundnut", "groundnut": "groundnut", "chilli": "chili", "chili": "chili",
        "pepper": "chili", "mirchi": "chili", "tomato": "tomato", "potato": "potato",
        "onion": "onion", "garlic": "onion", "okra": "okra", "bhendi": "okra", "ladyfinger": "okra",
        "banana": "banana", "kela": "banana", "mango": "mango", "aam": "mango",
        "pomegranate": "pomegranate", "anar": "pomegranate", "grapes": "grapes", "grape": "grapes",
        "citrus": "citrus", "lemon": "citrus", "orange": "citrus", "mosambi": "citrus",
        "coffee": "coffee", "arecanut": "arecanut", "supari": "arecanut", "betelnut": "arecanut",
        "ginger": "ginger", "turmeric": "ginger", "rose": "rose", "apple": "apple"
    }

    matched_key = None
    for alias, standard in aliases.items():
        if alias in c_low or c_low in alias:
            matched_key = standard
            break

    if not matched_key:
        for k in ICAR_CATALOG:
            if k in c_low or c_low in k:
                matched_key = k
                break

    if not matched_key or matched_key not in ICAR_CATALOG:
        return None

    crop_entry = ICAR_CATALOG[matched_key]
    disease_dict = crop_entry.get("diseases", {})

    opencv = opencv or {}
    necrotic_ratio = float(opencv.get("necrotic_ratio", 0.0))
    yellow_ratio = float(opencv.get("yellow_ratio", 0.0))
    lesion_count = int(opencv.get("lesion_count", 0))
    has_mildew = bool(opencv.get("has_mildew", False))
    opencv_healthy = bool(opencv.get("healthy", False))

    selected_disease = None

    # 1. Healthy check: if OpenCV diagnosed healthy or foliage has minimal necrotic/yellow and no lesions
    if opencv_healthy or (necrotic_ratio < 2.0 and yellow_ratio < 5.0 and lesion_count < 2 and not has_mildew):
        if "healthy" in disease_dict:
            ret = dict(disease_dict["healthy"])
            ret["status"] = "healthy"
            ret["confidence"] = 0.96
            ret["crop"] = crop_entry.get("common_name", matched_key.title())
            return ret

    # 2. Mildew matching
    if has_mildew:
        for d_key in ["powdery_mildew", "downy_mildew", "grey_mildew", "mildew"]:
            if d_key in disease_dict:
                selected_disease = disease_dict[d_key]
                break

    # 3. Rust matching (high yellowing/pustule characteristics)
    if not selected_disease and yellow_ratio >= 8.0 and necrotic_ratio >= 1.5:
        for d_key in ["yellow_rust", "rust", "tikka_leaf_spot"]:
            if d_key in disease_dict:
                selected_disease = disease_dict[d_key]
                break

    # 4. Blight / Spot / Rot / Canker matching (genuine necrotic spots & lesions)
    if not selected_disease and (necrotic_ratio >= 2.0 or lesion_count >= 2):
        for d_key in ["blast", "bacterial_blight", "early_blight", "late_blight", "anthracnose",
                      "red_rot", "sigatoka", "purple_blotch", "canker", "scab", "black_spot",
                      "koleroga", "leaf_blight", "brown_spot", "turcicum_blight", "rhizome_rot", "leaf_blotch"]:
            if d_key in disease_dict:
                selected_disease = disease_dict[d_key]
                break

    # 5. Chlorosis / Virus mosaic matching
    if not selected_disease and yellow_ratio >= 10.0:
        for d_key in ["leaf_curl", "yellow_vein_mosaic", "panama_wilt", "greening"]:
            if d_key in disease_dict:
                selected_disease = disease_dict[d_key]
                break

    # 6. If symptoms exist but no specific condition matched, pick first disease in crop
    if not selected_disease and (necrotic_ratio >= 2.5 or yellow_ratio >= 8.0 or lesion_count >= 2):
        for d_key, prof in disease_dict.items():
            if d_key != "healthy":
                selected_disease = prof
                break

    # 7. Fallback to healthy if no disease symptoms
    if not selected_disease and "healthy" in disease_dict:
        selected_disease = disease_dict["healthy"]
        ret = dict(selected_disease)
        ret["status"] = "healthy"
        ret["confidence"] = 0.96
        ret["crop"] = crop_entry.get("common_name", matched_key.title())
        return ret

    if selected_disease:
        ret = dict(selected_disease)
        ret["status"] = "identified"
        ret["confidence"] = min(0.96, round(0.85 + (necrotic_ratio + yellow_ratio) / 100.0, 2))
        ret["crop"] = crop_entry.get("common_name", matched_key.title())
        return ret

    return None


def get_indian_disease_catalog() -> dict:
    """Return structured catalog of all Indian crop diseases with sample images."""
    categories = {}
    crops_summary = []

    for crop_key, data in ICAR_CATALOG.items():
        cat = data.get("category", "General Crops")
        categories.setdefault(cat, []).append({
            "key": crop_key,
            "name": data.get("common_name", crop_key.title()),
            "kannada": data.get("kannada_name", ""),
            "disease_count": len([k for k in data.get("diseases", {}) if k != "healthy"]),
            "diseases": [
                {
                    "id": f"{crop_key}_{d_key}",
                    "crop_key": crop_key,
                    "crop_name": data.get("common_name", crop_key.title()),
                    "condition": info.get("condition", ""),
                    "kannada": info.get("kannada", ""),
                    "scientific_name": info.get("scientific_name", "N/A"),
                    "sample_image": info.get("sample_image", f"images/diseases/{crop_key}_disease.jpg"),
                    "sample_specimen": info.get("sample_image", f"images/diseases/{crop_key}_disease.jpg"),
                    "symptoms": info.get("symptoms", []),
                    "cause": info.get("cause", ""),
                    "chemical_treatment": info.get("chemical_treatment", ""),
                    "organic_treatment": info.get("organic_treatment", ""),
                    "cultural_prevention": info.get("cultural_prevention", ""),
                    "is_healthy": (d_key == "healthy")
                }
                for d_key, info in data.get("diseases", {}).items()
            ]
        })

    crops_dict = {}
    for cat_name, crop_items in categories.items():
        for c in crop_items:
            crops_dict[c["key"]] = {
                "display_name": c["name"],
                "kannada_name": c["kannada"],
                "category": cat_name,
                "diseases": c["diseases"]
            }

    return {
        "status": "success",
        "total_crops": len(ICAR_CATALOG),
        "total_diseases": sum(len([k for k in v.get("diseases", {}) if k != "healthy"]) for v in ICAR_CATALOG.values()),
        "categories": categories,
        "crops": crops_dict
    }
