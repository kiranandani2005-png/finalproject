import sys
sys.stdout.reconfigure(encoding='utf-8')

# ICAR & Agricultural Extension Verified Crop Pathology Profiles
CROP_PATHOLOGY_PROFILES = {
    "rose": {
        "powdery_mildew": {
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
        "black_spot": {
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
    }
}

print("ICAR profiles defined successfully.")
