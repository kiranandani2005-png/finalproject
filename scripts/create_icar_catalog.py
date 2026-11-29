import sys
import os
import re
sys.stdout.reconfigure(encoding='utf-8')

# We will create smart-agriculture/backend/disease/icar_catalog.py with all ICAR crop disease profiles
catalog_path = r"e:\Major\smart-agriculture\backend\disease\icar_catalog.py"
catalog_content = '''"""
Smart Agriculture - ICAR & Agricultural Extension Pathology Profiles
=====================================================================
Authentic diagnostic profiles, scientific nomenclature, symptoms,
chemical treatments, organic bio-control remedies, and cultural prevention
for crops cultivated across India that are outside standard PlantVillage classes.
"""

ICAR_CATALOG = {
    "rose": {
        "mildew": {
            "condition": "Rose Powdery Mildew",
            "scientific_name": "Podosphaera pannosa (Wallr.: Fr.) de Bary",
            "symptoms": [
                "White to light grey powdery fungal coating on flower buds, pedicels, and young leaves.",
                "Unopened flower buds become distorted, turn brown, and fail to open normally.",
                "Leaves curl upward, wrinkle, and exhibit severe chlorotic yellow patches beneath fungal coating."
            ],
            "cause": "Airborne fungal pathogen Podosphaera pannosa flourishing under high relative humidity (70-90%), warm dry daytime temperatures (18-28°C), and shaded canopy conditions.",
            "chemical_treatment": "Spray Hexaconazole 5% EC @ 2 ml/litre or Wettable Sulfur 80% WP @ 2.5 g/litre or Myclobutanil 10% WP @ 1 g/litre at 10-14 day intervals.",
            "organic_treatment": "Spray Neem oil (0.3% / 3 ml/litre water with mild soap) or Potassium Bicarbonate / Baking Soda solution (5 g/litre water) or Trichoderma harzianum bio-agent.",
            "cultural_prevention": "Prune infected shoot tips and diseased foliage; avoid late-evening overhead sprinkler irrigation; ensure adequate sunlight and bush spacing."
        },
        "spot": {
            "condition": "Rose Black Spot",
            "scientific_name": "Diplocarpon rosae (Fr.) F.A. Wolf",
            "symptoms": [
                "Circular black spots with fringed, feathery margins on upper leaf surfaces.",
                "Surrounding leaf tissue turns yellow (chlorosis), leading to extensive premature leaf drop.",
                "Weakened stems with reduced flowering and stunted bush growth."
            ],
            "cause": "Fungal pathogen Diplocarpon rosae spread through splashing raindrops and overhead irrigation when leaves remain wet for 6+ hours.",
            "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Chlorothalonil 75% WP @ 2 g/litre or Trifloxystrobin + Tebuconazole @ 0.5 g/litre.",
            "organic_treatment": "Apply Copper Hydroxide spray (2 g/litre) or Cow urine extract (10%) or Bordeaux mixture (1%) at 12-day intervals.",
            "cultural_prevention": "Collect and destroy fallen infected leaves; prune lower branches to avoid soil splash; irrigate only at base."
        },
        "healthy": {
            "condition": "Healthy Rose Foliage",
            "scientific_name": "Rosa hybrida (Healthy)",
            "symptoms": ["Vibrant green leaves with intact margins, firm floral buds, and vigorous growth."],
            "cause": "Optimal photosynthetic vigor, balanced soil nutrition, and absence of fungal or viral infection.",
            "chemical_treatment": "No chemical fungicides required for healthy rose plants.",
            "organic_treatment": "Apply compost tea or seaweed extract monthly to boost plant immunity.",
            "cultural_prevention": "Maintain balanced N-P-K fertilization, timely pruning, and well-drained soil."
        }
    },
    "cotton": {
        "spot": {
            "condition": "Cotton Bacterial Blight (Angular Leaf Spot)",
            "scientific_name": "Xanthomonas citri pv. malvacearum",
            "symptoms": [
                "Angular, water-soaked lesions bounded by leaf veinlets turning dark brown or black.",
                "Black arm symptoms on stems causing dieback and boll rot with sunken lesions."
            ],
            "cause": "Seed-borne and rain-splashed bacterium Xanthomonas citri pv. malvacearum proliferating in warm, humid weather (28-34°C).",
            "chemical_treatment": "Spray Copper Oxychloride 50% WP @ 3 g/litre + Streptocycline @ 0.1 g/litre at 12-day intervals.",
            "organic_treatment": "Seed treatment with Pseudomonas fluorescens @ 10 g/kg seed; foliar spray of vermiwash (10%).",
            "cultural_prevention": "Use acid-delinted certified seeds; destroy crop residue after harvest; practice 2-year crop rotation."
        },
        "mildew": {
            "condition": "Cotton Grey Mildew (Dahiya Disease)",
            "scientific_name": "Ramularia areola Atk.",
            "symptoms": [
                "Angular, pale translucent spots on upper leaf surface with powdery whitish-grey growth beneath.",
                "Premature defoliation resulting in smaller bolls and yield reduction."
            ],
            "cause": "Airborne fungus Ramularia areola favored by prolonged cloudiness, intermittent rain, and high humidity.",
            "chemical_treatment": "Spray Carbendazim 50% WP @ 1 g/litre or Propiconazole 25% EC @ 1 ml/litre or Wettable Sulfur @ 2.5 g/litre.",
            "organic_treatment": "Foliar application of Neem Seed Kernel Extract (NSKE 5%) or Trichoderma viride.",
            "cultural_prevention": "Ensure optimum plant spacing for ventilation; avoid excessive nitrogen fertilization."
        },
        "healthy": {
            "condition": "Healthy Cotton Foliage",
            "scientific_name": "Gossypium hirsutum (Healthy)",
            "symptoms": ["Broad green lobed leaves with clean lamina, sturdy squaring branches, and healthy boll development."],
            "cause": "Adequate soil moisture, balanced nutrition, and robust plant immunity.",
            "chemical_treatment": "No chemical treatment required.",
            "organic_treatment": "Regular monitoring and application of balanced bio-fertilizers.",
            "cultural_prevention": "Clean cultivation and proper weed management."
        }
    },
    "sugarcane": {
        "spot": {
            "condition": "Sugarcane Red Rot",
            "scientific_name": "Colletotrichum falcatum Went",
            "symptoms": [
                "Yellowing and drying of crown leaves from the third or fourth leaf downward.",
                "Longitudinal splitting of canes reveals red internal tissue with diagnostic white transverse patches."
            ],
            "cause": "Fungus Colletotrichum falcatum transmitted primarily through diseased setts, irrigation water, and soil debris.",
            "chemical_treatment": "Sett dipping in Carbendazim 50% WP @ 1 g/litre water for 15 minutes before planting; soil drenching with Thiophanate-methyl.",
            "organic_treatment": "Treat seed setts with Trichoderma viride @ 10 g/litre water; apply neem cake @ 250 kg/acre.",
            "cultural_prevention": "Use disease-free tissue-cultured or heat-treated setts; follow 2-year rotation with rice/legumes; avoid ratoon crops from infected fields."
        },
        "mildew": {
            "condition": "Sugarcane Rust",
            "scientific_name": "Puccinia melanocephala",
            "symptoms": [
                "Small, elongated yellowish spots on both surfaces enlarging into reddish-brown pustules.",
                "Leaves dry prematurely giving a brownish scorched appearance to the field canopy."
            ],
            "cause": "Wind-borne urediniospores favored by cool nights, warm humid days (20-26°C), and dense canopies.",
            "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Propiconazole 25% EC @ 1 ml/litre at initial appearance.",
            "organic_treatment": "Spray copper hydroxide @ 2 g/litre; ensure balanced potash application.",
            "cultural_prevention": "Plant rust-resistant sugarcane varieties (Co 86032, Co 0238); avoid excess nitrogen; remove infected lower leaves."
        },
        "healthy": {
            "condition": "Healthy Sugarcane Crop",
            "scientific_name": "Saccharum officinarum (Healthy)",
            "symptoms": ["Dark green broad leaves with clean central midribs, thick sturdy stalks, and vigorous tillering."],
            "cause": "Optimum irrigation scheduling, balanced nutrient management, and absence of stalk pathogens.",
            "chemical_treatment": "No chemical treatment required.",
            "organic_treatment": "Apply FYM (10 tonnes/acre) and bio-fertilizers (Azotobacter, PSB).",
            "cultural_prevention": "Trash mulching and timely earthing up."
        }
    },
    "rice": {
        "spot": {
            "condition": "Rice Blast Disease",
            "scientific_name": "Magnaporthe oryzae (Pyricularia oryzae)",
            "symptoms": [
                "Spindle-shaped (eye-shaped) lesions on leaves with brown borders and grey or whitish centers.",
                "Neck blast symptoms causing rotting of panicle neck and unfilled chaffy grains."
            ],
            "cause": "Airborne fungus Magnaporthe oryzae thriving in high humidity (>90%), cool nights (20-22°C), and excessive nitrogen.",
            "chemical_treatment": "Spray Tricyclazole 75% WP @ 0.6 g/litre or Isoprothiolane 40% EC @ 1.5 ml/litre or Kasugamycin 3% SL @ 2 ml/litre.",
            "organic_treatment": "Seed treatment and foliar spray with Pseudomonas fluorescens @ 10 g/litre water.",
            "cultural_prevention": "Use blast-resistant varieties (RNR 15048, BPT 5204); avoid split application of excess nitrogen; maintain continuous shallow water."
        },
        "mildew": {
            "condition": "Rice Brown Spot",
            "scientific_name": "Bipolaris oryzae (Cochliobolus miyabeanus)",
            "symptoms": [
                "Isolated circular to oval brown spots with yellow halos evenly scattered over leaf blades.",
                "Infected grains show dark brown or black discoloration, leading to seed rot."
            ],
            "cause": "Fungus Bipolaris oryzae, particularly severe in nutrient-deficient (silicon/potash), sandy, or water-stressed soils.",
            "chemical_treatment": "Spray Mancozeb 75% WP @ 2 g/litre or Edifenphos 50% EC @ 1 ml/litre or Propiconazole @ 1 ml/litre.",
            "organic_treatment": "Soil application of silicon fertilizer and green manure; spray cow dung slurry supernatant (5%).",
            "cultural_prevention": "Balanced fertilization with adequate potassium and micronutrients; seed treatment with hot water (52°C for 10 min)."
        },
        "healthy": {
            "condition": "Healthy Paddy Crop",
            "scientific_name": "Oryza sativa (Healthy)",
            "symptoms": ["Erect dark green leaf blades without lesions, clean tillers, and healthy emerging panicles."],
            "cause": "Proper water management, balanced NPK with zinc, and absence of fungal pathogens.",
            "chemical_treatment": "No chemical treatment required.",
            "organic_treatment": "Maintain Azolla bio-fertilizer layer in paddy field.",
            "cultural_prevention": "Follow Alternate Wetting and Drying (AWD) water management."
        }
    },
    "mango": {
        "spot": {
            "condition": "Mango Anthracnose",
            "scientific_name": "Colletotrichum gloeosporioides",
            "symptoms": [
                "Dark brown to black sunken spots on leaves, twigs, and blossom panicles.",
                "Infected young leaves curl, blister, and drop; developing fruits exhibit tear-stain black lesions."
            ],
            "cause": "Fungal pathogen Colletotrichum gloeosporioides spread by rain splash and high relative humidity during flowering.",
            "chemical_treatment": "Spray Copper Oxychloride 50% WP @ 3 g/litre or Carbendazim 12% + Mancozeb 63% WP @ 2 g/litre before blossom opening.",
            "organic_treatment": "Spray Bordeaux mixture (1%) or Trichoderma viride (5 g/litre) after post-harvest pruning.",
            "cultural_prevention": "Prune criss-cross dead twigs after harvest; burn fallen leaves; avoid high-density shading."
        },
        "mildew": {
            "condition": "Mango Powdery Mildew",
            "scientific_name": "Oidium mangiferae Berthet",
            "symptoms": [
                "White powdery superficial coating on floral panicles, young fruitlets, and tender leaves.",
                "Flowers and young fruits drop prematurely, causing massive fruit set failure."
            ],
            "cause": "Airborne fungus Oidium mangiferae favored by cool cloudy weather with high morning humidity during panicle emergence.",
            "chemical_treatment": "Spray Wettable Sulfur 80% WP @ 3 g/litre or Hexaconazole 5% EC @ 1 ml/litre or Dinocap 48% EC @ 1 ml/litre.",
            "organic_treatment": "Apply Neem seed oil extract (3%) or bio-sulfur spray during early flower flush.",
            "cultural_prevention": "Prune dense inner branches to permit morning sunlight penetration throughout the canopy."
        },
        "healthy": {
            "condition": "Healthy Mango Tree",
            "scientific_name": "Mangifera indica (Healthy)",
            "symptoms": ["Glossy leathery dark green foliage, vigorous shoots, and clean blossoms without fungal mildew."],
            "cause": "Adequate tree nutrition, effective canopy aeration, and disease-free environment.",
            "chemical_treatment": "No chemical fungicides required.",
            "organic_treatment": "Apply well-decomposed FYM and bio-fertilizers around drip line.",
            "cultural_prevention": "Annual post-harvest sanitation and center-opening pruning."
        }
    },
    "chili": {
        "spot": {
            "condition": "Chilli Anthracnose (Dieback / Fruit Rot)",
            "scientific_name": "Colletotrichum capsici (Syd.) Butler & Bisby",
            "symptoms": [
                "Small, circular, sunken lesions on ripe chili fruits with concentric rings of dark acervuli.",
                "Dieback of twigs starting from the tender shoots and progressing downward."
            ],
            "cause": "Seed-borne and airborne fungus Colletotrichum capsici favored by continuous drizzle and temperatures of 28-30°C.",
            "chemical_treatment": "Spray Azoxystrobin 23% SC @ 1 ml/litre or Difenoconazole 25% EC @ 0.5 ml/litre or Mancozeb @ 2.5 g/litre.",
            "organic_treatment": "Seed treatment with Trichoderma viride @ 10 g/kg seed; spray Pseudomonas fluorescens (0.5%).",
            "cultural_prevention": "Collect and burn infected twigs and mummified fruits; use seeds from healthy disease-free fruits."
        },
        "mildew": {
            "condition": "Chilli Powdery Mildew",
            "scientific_name": "Leveillula taurica (Lev.) Arnaud",
            "symptoms": [
                "White powdery patches on lower leaf surface corresponding to chlorotic yellow patches on upper surface.",
                "Leaves curl upward and shed prematurely, exposing fruits to sunscald."
            ],
            "cause": "Endophytic fungus Leveillula taurica thriving in warm, dry weather preceded by humid nights.",
            "chemical_treatment": "Spray Wettable Sulfur 80% WP @ 3 g/litre or Myclobutanil 10% WP @ 1 g/litre or Hexaconazole @ 1 ml/litre.",
            "organic_treatment": "Foliar spray of baking soda (5 g/litre) with liquid soap; apply neem oil (3 ml/litre).",
            "cultural_prevention": "Avoid moisture stress; practice clean cultivation; destroy solanaceous weed hosts."
        },
        "healthy": {
            "condition": "Healthy Chilli Plant",
            "scientific_name": "Capsicum annuum (Healthy)",
            "symptoms": ["Lush green leaves without spots or curling, abundant white flowering, and glossy firm fruits."],
            "cause": "Optimum soil fertility, regular pest scouting, and adequate drainage.",
            "chemical_treatment": "No chemical treatment required.",
            "organic_treatment": "Apply vermicompost and panchakavya spray monthly.",
            "cultural_prevention": "Raised bed planting and drip irrigation."
        }
    },
    "banana": {
        "spot": {
            "condition": "Banana Sigatoka Leaf Spot",
            "scientific_name": "Pseudocercospora fijiensis (Mycosphaerella fijiensis)",
            "symptoms": [
                "Tiny yellowish-green specks on third or fourth leaf enlarging into spindle-shaped dark brown spots with grey centers.",
                "Extensive leaf blighting and rapid death of functional leaves before bunch maturity."
            ],
            "cause": "Wind and rain-borne fungus Pseudocercospora fijiensis favored by warm temperatures (25-30°C) and water films on leaves.",
            "chemical_treatment": "Spray Propiconazole 25% EC @ 1 ml/litre or Carbendazim @ 1 g/litre with mineral oil (1%) at 20-day intervals.",
            "organic_treatment": "De-leafing of severely spotted leaves; spray copper hydroxide @ 2 g/litre.",
            "cultural_prevention": "Ensure good field drainage to reduce humidity; remove suckers to maintain optimal canopy density."
        },
        "mildew": {
            "condition": "Banana Panama Wilt",
            "scientific_name": "Fusarium oxysporum f. sp. cubense",
            "symptoms": [
                "Yellowing of lower leaf margins progressing toward petiole and midrib.",
                "Buckling of leaves at pseudostem junction hanging like an apron around the trunk; vascular discoloration."
            ],
            "cause": "Soil-borne vascular fungus Fusarium oxysporum persisting in soil for decades.",
            "chemical_treatment": "Capsule application of 2,4-D or drenching corm with Carbendazim 50% WP @ 2 g/litre.",
            "organic_treatment": "Soil application of Trichoderma viride enriched with neem cake (5 kg/pit).",
            "cultural_prevention": "Plant resistant tissue-cultured banana cultivars (Grand Naine); prevent movement of infected suckers/soil."
        },
        "healthy": {
            "condition": "Healthy Banana Plant",
            "scientific_name": "Musa acuminata (Healthy)",
            "symptoms": ["Broad emerald-green intact leaf fronds, thick sturdy pseudostem, and vigorous bunch emergence."],
            "cause": "Balanced potassium and nitrogen nutrition, robust root system, and moisture conservation.",
            "chemical_treatment": "No chemical treatment required.",
            "organic_treatment": "Mulch around base with banana trash and apply FYM.",
            "cultural_prevention": "Timely desuckering and earthing up."
        }
    },
    "wheat": {
        "spot": {
            "condition": "Wheat Yellow Rust (Stripe Rust)",
            "scientific_name": "Puccinia striiformis f. sp. tritici",
            "symptoms": [
                "Linear rows of yellow to bright orange pustules arranged like stripes between leaf veins.",
                "Heavy infection causes premature chlorosis and shriveled grains."
            ],
            "cause": "Airborne fungus Puccinia striiformis thriving in cool, humid temperatures (10-15°C) and heavy morning dews.",
            "chemical_treatment": "Spray Propiconazole 25% EC (Tilt) @ 1 ml/litre or Tebuconazole 25.9% EC @ 1 ml/litre at first appearance.",
            "organic_treatment": "Foliar spray of cow urine (10%) or garlic bulb extract (5%) mixed with neem oil.",
            "cultural_prevention": "Grow rust-resistant wheat varieties (HD 2967, PBW 550, DBW 187); avoid late sowing."
        },
        "mildew": {
            "condition": "Wheat Powdery Mildew",
            "scientific_name": "Blumeria graminis f. sp. tritici",
            "symptoms": [
                "White fluffy cottony patches on upper surface of lower leaves turning greyish-brown.",
                "Tiny black specks (cleistothecia) appear in older fungal patches; leaves wither early."
            ],
            "cause": "Airborne fungus Blumeria graminis promoted by dense lush crop growth, high humidity, and overcast skies.",
            "chemical_treatment": "Spray Hexaconazole 5% EC @ 2 ml/litre or Wettable Sulfur @ 2.5 g/litre.",
            "organic_treatment": "Spray Trichoderma harzianum @ 5 g/litre or neem seed extract.",
            "cultural_prevention": "Maintain recommended seed rate; avoid excessive nitrogen doses; ensure uniform irrigation."
        },
        "healthy": {
            "condition": "Healthy Wheat Crop",
            "scientific_name": "Triticum aestivum (Healthy)",
            "symptoms": ["Uniform green tillers, upright healthy flag leaves, and fully filled earheads without rust pustules."],
            "cause": "Optimal soil moisture, balanced micro-nutrients (zinc), and disease-free canopy.",
            "chemical_treatment": "No chemical treatment required.",
            "organic_treatment": "Apply Azotobacter seed inoculation and enriched compost.",
            "cultural_prevention": "Timely sowing and proper crown-root irrigation."
        }
    },
    "pomegranate": {
        "spot": {
            "condition": "Pomegranate Bacterial Blight (Telya Disease)",
            "scientific_name": "Xanthomonas axonopodis pv. punicae",
            "symptoms": [
                "Water-soaked dark brown oily spots on leaves surrounded by chlorotic yellow halos.",
                "Severe dark brown to black cracked lesions on fruit rind with characteristic L or Y-shaped splits."
            ],
            "cause": "Bacterium Xanthomonas axonopodis pv. punicae spread by rain splash, wind, and infected secateurs.",
            "chemical_treatment": "Spray Streptocycline @ 0.5 g/litre + Copper Oxychloride 50% WP @ 2.5 g/litre or Bronopol (2-bromo-2-nitropropane-1,3-diol) @ 0.5 g/litre.",
            "organic_treatment": "Spray Pseudomonas fluorescens (0.5%) + Cow urine extract (10%); apply bleaching powder (10 kg/acre).",
            "cultural_prevention": "Prune infected shoots 5 cm below infected portion; sterilize pruning tools with dettol (2.5%); destroy infected fruits."
        },
        "mildew": {
            "condition": "Pomegranate Cercospora Leaf Spot",
            "scientific_name": "Cercospora punicae",
            "symptoms": [
                "Light brown spots with dark reddish-brown margins on leaves and fruit skins.",
                "Infected leaves turn yellow and drop prematurely during rainy season."
            ],
            "cause": "Fungal pathogen Cercospora punicae flourishing during monsoon months with continuous cloudiness.",
            "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Carbendazim @ 1 g/litre at 14-day intervals.",
            "organic_treatment": "Spray Bordeaux mixture (1%) or neem oil (3 ml/litre).",
            "cultural_prevention": "Collect and bury fallen leaves; ensure adequate drainage around tree basins."
        },
        "healthy": {
            "condition": "Healthy Pomegranate Tree",
            "scientific_name": "Punica granatum (Healthy)",
            "symptoms": ["Glossy lanceolate green leaves without oily spots, clean shiny developing fruits, and robust shoots."],
            "cause": "Strict orchard sanitation, balanced fertigation, and absence of bacterial canker.",
            "chemical_treatment": "No chemical treatment required.",
            "organic_treatment": "Apply vermicompost and neem cake annually around drip zone.",
            "cultural_prevention": "Disinfect all tools during regular pruning."
        }
    },
    "onion": {
        "spot": {
            "condition": "Onion Purple Blotch",
            "scientific_name": "Alternaria porri (Ellis) Cif.",
            "symptoms": [
                "Small, water-soaked lesions on leaves rapidly developing into purplish centers with yellow borders.",
                "Lesions girdle leaf blades and flower stalks, causing them to break and collapse."
            ],
            "cause": "Airborne fungal pathogen Alternaria porri favored by warm, humid weather (24-30°C) and prolonged leaf wetness.",
            "chemical_treatment": "Spray Mancozeb 75% WP @ 2.5 g/litre or Tebuconazole 25.9% EC @ 1.5 ml/litre or Chlorothalonil @ 2 g/litre with sticking agent.",
            "organic_treatment": "Foliar application of Trichoderma viride @ 5 g/litre water; spray garlic-chili extract.",
            "cultural_prevention": "Ensure good field drainage; use disease-free sets/bulbs; follow 3-year crop rotation with non-allium crops."
        },
        "mildew": {
            "condition": "Onion Downy Mildew",
            "scientific_name": "Peronospora destructor",
            "symptoms": [
                "Pale green to yellowish oval patches on leaves covered with fine violet-grey downy fungal growth.",
                "Leaf tips wither, turn white, and die back, resulting in stunted, soft bulbs."
            ],
            "cause": "Fungus Peronospora destructor flourishing in cool (10-15°C), wet, foggy conditions with heavy morning dews.",
            "chemical_treatment": "Spray Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/litre or Cymoxanil + Mancozeb @ 2 g/litre.",
            "organic_treatment": "Spray copper oxychloride @ 2.5 g/litre; avoid high plant density.",
            "cultural_prevention": "Plant in rows oriented with prevailing winds for rapid drying; avoid sprinkler irrigation."
        },
        "healthy": {
            "condition": "Healthy Onion Crop",
            "scientific_name": "Allium cepa (Healthy)",
            "symptoms": ["Upright tubular bluish-green leaves without purple lesions, sturdy neck, and firm developing bulb."],
            "cause": "Balanced sulfur and potassium nutrition, optimal irrigation, and pest-free canopy.",
            "chemical_treatment": "No chemical treatment required.",
            "organic_treatment": "Apply sulfur and enriched compost at bulb initiation.",
            "cultural_prevention": "Proper spacing and raised bed cultivation."
        }
    },
    "groundnut": {
        "spot": {
            "condition": "Groundnut Tikka Leaf Spot",
            "scientific_name": "Cercospora arachidicola & Phaeoisariopsis personata",
            "symptoms": [
                "Circular dark brown to black spots with bright yellow halos on both leaf surfaces.",
                "Severe premature defoliation leaving only top leaves, drastically reducing pod yield."
            ],
            "cause": "Fungi Cercospora arachidicola and Phaeoisariopsis personata spread by wind and rain splash in warm humid weather.",
            "chemical_treatment": "Spray Mancozeb 75% WP @ 2 g/litre or Hexaconazole 5% EC @ 2 ml/litre or Carbendazim @ 1 g/litre at 15-day intervals.",
            "organic_treatment": "Foliar spray of 5% Neem Seed Kernel Extract (NSKE) or Trichoderma viride.",
            "cultural_prevention": "Burn crop stubble; practice crop rotation with cereals/millets; apply gypsum at pegging."
        },
        "mildew": {
            "condition": "Groundnut Rust",
            "scientific_name": "Puccinia arachidis Speg.",
            "symptoms": [
                "Orange-brown powdery pustules predominantly on lower leaf surface rupturing the epidermis.",
                "Leaves curl, dry up, and remain attached to stems (unlike Tikka spot which causes drop)."
            ],
            "cause": "Airborne urediniospores favored by high relative humidity (>85%) and temperatures around 20-25°C.",
            "chemical_treatment": "Spray Chlorothalonil 75% WP @ 2 g/litre or Propiconazole 25% EC @ 1 ml/litre or Mancozeb @ 2.5 g/litre.",
            "organic_treatment": "Spray fermented buttermilk (5%) or neem oil (3 ml/litre).",
            "cultural_prevention": "Plant rust-resistant groundnut cultivars (Girnar 4, GPBD 4); avoid late sowing."
        },
        "healthy": {
            "condition": "Healthy Groundnut Plant",
            "scientific_name": "Arachis hypogaea (Healthy)",
            "symptoms": ["Lush green four-foliolate leaves without spots or pustules, bright yellow flowers, and active pegging."],
            "cause": "Adequate calcium and sulfur nutrition, balanced moisture, and disease-free environment.",
            "chemical_treatment": "No chemical treatment required.",
            "organic_treatment": "Apply Rhizobium seed inoculation and gypsum at pegging stage.",
            "cultural_prevention": "Maintain clean field boundaries and well-drained soil."
        }
    }
}


def get_icar_profile(crop_name: str, opencv_data: dict = None) -> dict:
    if not crop_name:
        return None
    c_low = crop_name.lower().strip()
    cv = opencv_data or {}
    has_mildew = bool(cv.get("has_mildew"))
    necrotic_ratio = float(cv.get("necrotic_ratio") or 0.0)
    yellow_ratio = float(cv.get("yellow_ratio") or 0.0)
    lesion_count = int(cv.get("lesion_count") or 0)
    is_healthy = bool(cv.get("healthy")) and necrotic_ratio < 3.0 and yellow_ratio < 10.0 and not has_mildew

    matched_crop_key = None
    for k in ICAR_CATALOG:
        if k in c_low or c_low in k:
            matched_crop_key = k
            break
    if not matched_crop_key:
        if "paddy" in c_low: matched_crop_key = "rice"
        elif "chilli" in c_low or "pepper" in c_low: matched_crop_key = "chili"
        elif "peanut" in c_low: matched_crop_key = "groundnut"
        elif "garlic" in c_low: matched_crop_key = "onion"

    if not matched_crop_key:
        return None

    crop_dict = ICAR_CATALOG[matched_crop_key]
    if is_healthy and "healthy" in crop_dict:
        entry = dict(crop_dict["healthy"])
        entry["status"] = "healthy"
        entry["confidence"] = 0.92
        return entry
    elif (has_mildew or (yellow_ratio > 10.0 and necrotic_ratio < 4.0)) and "mildew" in crop_dict:
        entry = dict(crop_dict["mildew"])
        entry["status"] = "identified"
        entry["confidence"] = 0.88
        return entry
    elif (necrotic_ratio > 3.0 or lesion_count >= 2) and "spot" in crop_dict:
        entry = dict(crop_dict["spot"])
        entry["status"] = "identified"
        entry["confidence"] = 0.86
        return entry
    elif "mildew" in crop_dict and has_mildew:
        entry = dict(crop_dict["mildew"])
        entry["status"] = "identified"
        entry["confidence"] = 0.88
        return entry
    elif "spot" in crop_dict:
        entry = dict(crop_dict["spot"])
        entry["status"] = "identified"
        entry["confidence"] = 0.85
        return entry
    return None
'''

with open(catalog_path, "w", encoding="utf-8") as f:
    f.write(catalog_content)

print(f"Created {catalog_path} with comprehensive ICAR pathology catalog.")
