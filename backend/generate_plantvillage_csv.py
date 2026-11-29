import os
import csv
import json
from pathlib import Path

BASE_DIR = Path(r"e:\Major\smart-agriculture\backend\disease\data\plantvillage dataset\color")
CSV_DEST1 = Path(r"e:\Major\smart-agriculture\backend\disease\data\plantvillage_kaggle_dataset.csv")
CSV_DEST2 = Path(r"e:\Major\smart-agriculture\backend\plantvillage_kaggle_dataset.csv")
JSON_DEST = Path(r"e:\Major\smart-agriculture\backend\disease\disease_reference.json")

CLASS_META = {
    "Apple___Apple_scab": {
        "crop": "Apple", "disease": "Apple Scab", "sci": "Venturia inaequalis (Fungus)", "healthy": False,
        "symptoms": "Olive-green to black velvety spots on leaves and scabby lesions on fruit.",
        "treatment": "Apply copper-based fungicides or Mancozeb at green-tip stage; prune infected twigs."
    },
    "Apple___Black_rot": {
        "crop": "Apple", "disease": "Black Rot", "sci": "Botryosphaeria obtusa (Fungus)", "healthy": False,
        "symptoms": "Circular brown leaf spots (frog-eye leaf spot) and black rotting fruit.",
        "treatment": "Prune dead wood and mummified fruit; apply captan or thiophanate-methyl fungicides."
    },
    "Apple___Cedar_apple_rust": {
        "crop": "Apple", "disease": "Cedar Apple Rust", "sci": "Gymnosporangium juniperi-virginianae", "healthy": False,
        "symptoms": "Yellow-orange spots on upper leaf surface with tube-like spore structures beneath.",
        "treatment": "Remove nearby red cedar trees; apply myclobutanil or copper fungicides."
    },
    "Apple___healthy": {
        "crop": "Apple", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Leaves are vibrant green with clean surfaces and normal vigor.",
        "treatment": "Continue balanced fertilization, proper pruning, and routine monitoring."
    },
    "Blueberry___healthy": {
        "crop": "Blueberry", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Healthy foliage without leaf spots, chlorosis, or wilting.",
        "treatment": "Maintain acidic soil pH (4.5-5.5) and regular drip irrigation."
    },
    "Cherry_(including_sour)___Powdery_mildew": {
        "crop": "Cherry", "disease": "Powdery Mildew", "sci": "Podosphaera clandestina (Fungus)", "healthy": False,
        "symptoms": "White powdery fungal growth on leaves and young shoots causing leaf curling.",
        "treatment": "Apply sulfur spray or potassium bicarbonate; prune canopy for air circulation."
    },
    "Cherry_(including_sour)___healthy": {
        "crop": "Cherry", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Dark green, smooth leaves with intact leaf margins.",
        "treatment": "Ensure adequate sunlight, balanced watering, and seasonal pruning."
    },
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "crop": "Corn (Maize)", "disease": "Gray Leaf Spot", "sci": "Cercospora zeae-maydis (Fungus)", "healthy": False,
        "symptoms": "Rectangular gray-to-tan lesions restricted by leaf veins.",
        "treatment": "Rotate crops; plant resistant corn hybrids; apply strobilurin fungicides."
    },
    "Corn_(maize)___Common_rust_": {
        "crop": "Corn (Maize)", "disease": "Common Rust", "sci": "Puccinia sorghi (Fungus)", "healthy": False,
        "symptoms": "Oval to elongated powdery reddish-brown pustules on both leaf surfaces.",
        "treatment": "Plant rust-resistant hybrids; apply foliar fungicides if severe before tasseling."
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "crop": "Corn (Maize)", "disease": "Northern Leaf Blight", "sci": "Exserohilum turcicum (Fungus)", "healthy": False,
        "symptoms": "Large long elliptical grayish-green or tan lesions on leaves.",
        "treatment": "Use resistant crop varieties, crop rotation, and foliar fungicide application."
    },
    "Corn_(maize)___healthy": {
        "crop": "Corn (Maize)", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Vibrant green stalks and broad clean leaves with no discoloration.",
        "treatment": "Maintain nitrogen management, weed control, and optimal planting density."
    },
    "Grape___Black_rot": {
        "crop": "Grape", "disease": "Black Rot", "sci": "Guignardia bidwellii (Fungus)", "healthy": False,
        "symptoms": "Small brown leaf spots and black shriveled mummy berries.",
        "treatment": "Apply mancozeb or ziram fungicides from bud break through bloom."
    },
    "Grape___Esca_(Black_Measles)": {
        "crop": "Grape", "disease": "Esca (Black Measles)", "sci": "Phaeoacremonium aleophilum (Fungus)", "healthy": False,
        "symptoms": "Tiger-stripe yellowing on leaves and dark spots on grape berries.",
        "treatment": "Prune infected vines during dormant season; destroy infected wood."
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "crop": "Grape", "disease": "Leaf Blight", "sci": "Pseudocercospora vitis (Fungus)", "healthy": False,
        "symptoms": "Irregular reddish-brown leaf spots with dark borders leading to defoliation.",
        "treatment": "Apply copper oxychloride or carbendazim fungicide."
    },
    "Grape___healthy": {
        "crop": "Grape", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Lush green grape leaves with uniform texture and healthy vines.",
        "treatment": "Maintain trellis support, balanced fertilization, and good airflow."
    },
    "Orange___Haunglongbing_(Citrus_greening)": {
        "crop": "Orange", "disease": "Citrus Greening (HLB)", "sci": "Candidatus Liberibacter asiaticus (Bacteria)", "healthy": False,
        "symptoms": "Asymmetrical yellow mottling on leaves, small bitter misshapen green fruit.",
        "treatment": "Control Asian citrus psyllid vector; remove severely infected trees."
    },
    "Peach___Bacterial_spot": {
        "crop": "Peach", "disease": "Bacterial Spot", "sci": "Xanthomonas arboricola pv. pruni", "healthy": False,
        "symptoms": "Small purple-black angular spots on leaves that drop out creating shot-hole effect.",
        "treatment": "Apply copper bactericides during dormancy; plant resistant cultivars."
    },
    "Peach___healthy": {
        "crop": "Peach", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Smooth green leaves without spots, shot-holes, or curling.",
        "treatment": "Provide full sun, well-draining soil, and routine orchard sanitation."
    },
    "Pepper,_bell___Bacterial_spot": {
        "crop": "Pepper (Bell)", "disease": "Bacterial Spot", "sci": "Xanthomonas euvesicatoria (Bacteria)", "healthy": False,
        "symptoms": "Water-soaked dark lesions on leaves that turn brown and necrotic.",
        "treatment": "Use certified disease-free seeds; apply copper hydroxide mixed with mancozeb."
    },
    "Pepper,_bell___healthy": {
        "crop": "Pepper (Bell)", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Dark green erect foliage and sturdy stems with clean leaf surfaces.",
        "treatment": "Maintain regular watering schedule and balanced NPK fertilizer."
    },
    "Potato___Early_blight": {
        "crop": "Potato", "disease": "Early Blight", "sci": "Alternaria solani (Fungus)", "healthy": False,
        "symptoms": "Concentric ring ('target-board') dark brown spots on older lower leaves.",
        "treatment": "Apply chlorothalonil or Mancozeb fungicide; practice 3-year crop rotation."
    },
    "Potato___Late_blight": {
        "crop": "Potato", "disease": "Late Blight", "sci": "Phytophthora infestans (Oomycete)", "healthy": False,
        "symptoms": "Large dark water-soaked leaf lesions with white mold on underside in humid conditions.",
        "treatment": "Spray systemic fungicides like metalaxyl or cymoxanil immediately; destroy infected plants."
    },
    "Potato___healthy": {
        "crop": "Potato", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Robust green canopy with uniform leaf structure.",
        "treatment": "Ensure good hilling, proper spacing, and avoid overhead irrigation."
    },
    "Raspberry___healthy": {
        "crop": "Raspberry", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Vibrant compound green leaves without discoloration or cane blights.",
        "treatment": "Prune old fruiting canes post-harvest; ensure well-drained soil."
    },
    "Soybean___healthy": {
        "crop": "Soybean", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Clean trifoliate green leaves with no pustules or chlorosis.",
        "treatment": "Use crop rotation and certified high-quality seed inoculants."
    },
    "Squash___Powdery_mildew": {
        "crop": "Squash", "disease": "Powdery Mildew", "sci": "Podosphaera xanthii (Fungus)", "healthy": False,
        "symptoms": "White powdery spots covering upper and lower leaf surfaces.",
        "treatment": "Spray neem oil, potassium bicarbonate, or sulfur-based fungicides."
    },
    "Strawberry___Leaf_scorch": {
        "crop": "Strawberry", "disease": "Leaf Scorch", "sci": "Diplocarpon earlianum (Fungus)", "healthy": False,
        "symptoms": "Purplish spots on upper leaf surface that enlarge and turn dark brown.",
        "treatment": "Prune old infected leaves; apply copper or thiram fungicides after harvest."
    },
    "Strawberry___healthy": {
        "crop": "Strawberry", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Lush green runners and foliage with no dark lesions or scorch.",
        "treatment": "Mulch with clean straw; ensure good drainage and weed control."
    },
    "Tomato___Bacterial_spot": {
        "crop": "Tomato", "disease": "Bacterial Spot", "sci": "Xanthomonas perforans (Bacteria)", "healthy": False,
        "symptoms": "Small dark water-soaked leaf spots with yellow halos; scab-like spots on fruit.",
        "treatment": "Apply copper-based bactericides combined with Mancozeb."
    },
    "Tomato___Early_blight": {
        "crop": "Tomato", "disease": "Early Blight", "sci": "Alternaria solani (Fungus)", "healthy": False,
        "symptoms": "Target-shaped brown lesions with yellow halos on lower leaves.",
        "treatment": "Apply copper fungicide or chlorothalonil; remove lower affected leaves."
    },
    "Tomato___Late_blight": {
        "crop": "Tomato", "disease": "Late Blight", "sci": "Phytophthora infestans (Oomycete)", "healthy": False,
        "symptoms": "Large dark brown greasy-looking water-soaked leaf spots; white mold under leaf.",
        "treatment": "Spray systemic fungicides (cymoxanil/mancozeb); remove infected foliage instantly."
    },
    "Tomato___Leaf_Mold": {
        "crop": "Tomato", "disease": "Leaf Mold", "sci": "Passalora fulva (Fungus)", "healthy": False,
        "symptoms": "Pale yellow leaf spots on upper surface with olive-green velvety mold underneath.",
        "treatment": "Improve greenhouse ventilation; lower humidity; apply copper fungicide."
    },
    "Tomato___Septoria_leaf_spot": {
        "crop": "Tomato", "disease": "Septoria Leaf Spot", "sci": "Septoria lycopersici (Fungus)", "healthy": False,
        "symptoms": "Numerous small round gray spots with dark borders and tiny black specks.",
        "treatment": "Remove affected lower leaves; apply chlorothalonil or copper fungicide."
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "crop": "Tomato", "disease": "Two-Spotted Spider Mite", "sci": "Tetranychus urticae (Mite)", "healthy": False,
        "symptoms": "Yellow stippling/speckling on leaves with fine webbing on undersides.",
        "treatment": "Spray insecticidal soap or neem oil; encourage predatory mites."
    },
    "Tomato___Target_Spot": {
        "crop": "Tomato", "disease": "Target Spot", "sci": "Corynespora cassiicola (Fungus)", "healthy": False,
        "symptoms": "Target-like brown leaf spots with light centers and dark concentric rings.",
        "treatment": "Apply fungicides like azoxystrobin or chlorothalonil; improve spacing."
    },
    "Tomato___Tomato_Spotted_Wilt_Virus": {
        "crop": "Tomato", "disease": "Tomato Spotted Wilt Virus", "sci": "Tospovirus (TSWV)", "healthy": False,
        "symptoms": "Bronzing of young leaves, dark spots, ring spots on fruit, severe stunting.",
        "treatment": "Control thrips vector with sticky traps/insecticides; remove infected plants."
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "crop": "Tomato", "disease": "Tomato Yellow Leaf Curl Virus", "sci": "Begomovirus (TYLCV)", "healthy": False,
        "symptoms": "Upward leaf curling, yellowing leaf margins, smaller leaves, flower drop.",
        "treatment": "Control whitefly vector using neem oil or insecticidal net; destroy infected plants."
    },
    "Tomato___Tomato_mosaic_virus": {
        "crop": "Tomato", "disease": "Tomato Mosaic Virus", "sci": "Tobamovirus (ToMV)", "healthy": False,
        "symptoms": "Mottled dark and light green mosaic pattern on leaves, leaf distortion.",
        "treatment": "Sanitize tools with 10% bleach; wash hands before handling plants; destroy infected plants."
    },
    "Tomato___healthy": {
        "crop": "Tomato", "disease": "Healthy", "sci": "N/A", "healthy": True,
        "symptoms": "Vibrant green leaves and sturdy growth without spots, curling, or chlorosis.",
        "treatment": "Provide consistent watering, stake plants, and maintain balanced nutrition."
    }
}

def generate():
    rows = []
    idx = 1
    
    # Save disease_reference.json
    ref_data = {}
    for cls, meta in CLASS_META.items():
        ref_data[cls] = {
            "crop": meta["crop"],
            "condition": meta["disease"],
            "scientific_name": meta["sci"],
            "is_healthy": meta["healthy"],
            "symptoms": meta["symptoms"],
            "treatment": meta["treatment"]
        }
    
    JSON_DEST.parent.mkdir(parents=True, exist_ok=True)
    with open(JSON_DEST, "w", encoding="utf-8") as f:
        json.dump(ref_data, f, indent=2)
    print(f"Wrote {len(ref_data)} entries to {JSON_DEST}")

    # Generate CSV from actual files
    if BASE_DIR.exists():
        for class_name in sorted(os.listdir(BASE_DIR)):
            class_path = BASE_DIR / class_name
            if not class_path.is_dir():
                continue
            meta = CLASS_META.get(class_name, {
                "crop": class_name.split("___")[0],
                "disease": class_name.split("___")[-1].replace("_", " "),
                "sci": "N/A", "healthy": "healthy" in class_name.lower(),
                "symptoms": "Leaf discoloration and spots.",
                "treatment": "Consult local agricultural extension officer."
            })
            for img_file in sorted(os.listdir(class_path)):
                if img_file.lower().endswith((".jpg", ".jpeg", ".png")):
                    img_id = f"KAGGLE_PV_{idx:05d}"
                    rel_path = f"plantvillage dataset/color/{class_name}/{img_file}"
                    rows.append({
                        "image_id": img_id,
                        "image_filename": img_file,
                        "relative_filepath": rel_path,
                        "class_label": class_name,
                        "crop_name": meta["crop"],
                        "disease_name": meta["disease"],
                        "scientific_name": meta["sci"],
                        "is_healthy": meta["healthy"],
                        "symptoms": meta["symptoms"],
                        "treatment": meta["treatment"],
                        "dataset_source": "Sharada P. Mohanty Official PlantVillage Kaggle Dataset"
                    })
                    idx += 1

    headers = [
        "image_id", "image_filename", "relative_filepath", "class_label",
        "crop_name", "disease_name", "scientific_name", "is_healthy",
        "symptoms", "treatment", "dataset_source"
    ]

    for dest in [CSV_DEST1, CSV_DEST2]:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with open(dest, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
        print(f"Wrote {len(rows)} rows to {dest}")

if __name__ == "__main__":
    generate()
