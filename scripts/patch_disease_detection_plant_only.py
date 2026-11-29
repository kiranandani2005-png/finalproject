import sys
import os

def patch_pipeline():
    path = "smart-agriculture/backend/disease/pipeline.py"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # Target the cascades and verify_plant_specimen
    old_cascade_block = """# Built-in OpenCV cascades for strict face & portrait filtering
FACE_CASCADE = None
PROFILE_CASCADE = None
try:
    if hasattr(cv2, "data") and hasattr(cv2.data, "haarcascades"):
        fc_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        pc_path = cv2.data.haarcascades + "haarcascade_profileface.xml"
        if Path(fc_path).exists():
            FACE_CASCADE = cv2.CascadeClassifier(fc_path)
        if Path(pc_path).exists():
            PROFILE_CASCADE = cv2.CascadeClassifier(pc_path)
except Exception:
    FACE_CASCADE = None
    PROFILE_CASCADE = None"""

    new_cascade_block = """# Built-in OpenCV cascades for strict face & portrait filtering
FACE_CASCADE = None
FACE_ALT_CASCADE = None
PROFILE_CASCADE = None
try:
    if hasattr(cv2, "data") and hasattr(cv2.data, "haarcascades"):
        fc_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        fa_path = cv2.data.haarcascades + "haarcascade_frontalface_alt2.xml"
        pc_path = cv2.data.haarcascades + "haarcascade_profileface.xml"
        if Path(fc_path).exists():
            FACE_CASCADE = cv2.CascadeClassifier(fc_path)
        if Path(fa_path).exists():
            FACE_ALT_CASCADE = cv2.CascadeClassifier(fa_path)
        if Path(pc_path).exists():
            PROFILE_CASCADE = cv2.CascadeClassifier(pc_path)
except Exception:
    FACE_CASCADE = None
    FACE_ALT_CASCADE = None
    PROFILE_CASCADE = None"""

    old_verify_func = """def verify_plant_specimen(image_bytes: bytes) -> tuple:
    \"\"\"Verify that the image is genuinely a crop or plant specimen.
    Strictly rejects photos of persons, human faces, animals, screenshots,
    documents, greeting cards, or non-botanical digital graphics.\"\"\"
    if not image_bytes:
        return False, "ಖಾಲಿ ಚಿತ್ರ (Empty image). ದಯವಿಟ್ಟು ಸ್ಪಷ್ಟವಾದ ಬೆಳೆಯ ಫೋಟೋ ನೀಡಿ."
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            return False, "ಚಿತ್ರವನ್ನು ಪ್ರಕ್ರಿಯೆಗೊಳಿಸಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ಪಷ್ಟ ಫೋಟೋ ನೀಡಿ (Could not process image)."

        h, w = img.shape[:2]
        total = h * w
        if total < 400:
            return False, "ಚಿತ್ರದ ಗಾತ್ರ ತೀರಾ ಕಡಿಮೆಯಾಗಿದೆ (Image resolution is too low)."

        # 1. Skin Tone Detection (YCrCb color space)
        ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
        skin_mask = cv2.inRange(ycrcb, np.array([0, 133, 77]), np.array([255, 173, 127]))
        skin_pixels = cv2.countNonZero(skin_mask)
        skin_ratio = skin_pixels / total

        # 2. Digital Document / Screenshot / White Paper / Chat Screen Detection
        # Digital screenshots and documents have massive pure white or near-white blocks
        white_mask = (img[:, :, 0] > 240) & (img[:, :, 1] > 240) & (img[:, :, 2] > 240)
        white_ratio = np.count_nonzero(white_mask) / total

        # 3. Botanical Foliage & Plant Features (HSV color space)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        # Green chlorophyll: H in [25, 95]
        green_mask = cv2.inRange(hsv, np.array([25, 20, 20]), np.array([95, 255, 255]))
        # Yellow chlorosis / drying leaf: H in [14, 25]
        yellow_mask = cv2.inRange(hsv, np.array([14, 25, 25]), np.array([25, 255, 255]))
        # Leaf brown necrotic lesions / agricultural soil: H in [0, 20], excluding skin
        brown_mask = cv2.inRange(hsv, np.array([0, 20, 20]), np.array([14, 255, 220]))
        brown_mask = cv2.bitwise_and(brown_mask, cv2.bitwise_not(skin_mask))
        # Agricultural fruits / flowers: H in [145, 180]
        fruit_mask = cv2.inRange(hsv, np.array([145, 25, 20]), np.array([180, 255, 220]))

        plant_mask = cv2.bitwise_or(green_mask, yellow_mask)
        plant_mask = cv2.bitwise_or(plant_mask, brown_mask)
        plant_mask = cv2.bitwise_or(plant_mask, fruit_mask)

        plant_pixels = cv2.countNonZero(plant_mask)
        plant_ratio = plant_pixels / total

        # 4. Digital Document / Screenshot / Greeting Card Rejection
        if white_ratio > 0.40 and plant_ratio < 0.35:
            return False, "ಡಿಜಿಟಲ್ ಚಿತ್ರ ಅಥವಾ ಸ್ಕ್ರೀನ್‌ಶಾಟ್ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ನೈಜ ಸಸ್ಯದ ಎಲೆ ಅಥವಾ ಬೆಳೆಯ ಫೋಟೋ ನೀಡಿ (Digital document / screenshot detected. Please upload clear photos of real crop leaves)."

        green_pixels_count = cv2.countNonZero(green_mask)
        # Flat digital graphic check (e.g. synthetic flat vector icons, WhatsApp bubbles with zero texture):
        if green_pixels_count > 500 and (green_pixels_count / total) < 0.40:
            green_bgr = img[green_mask > 0]
            if np.std(green_bgr) < 8.0:
                return False, "ಡಿಜಿಟಲ್ ಗ್ರಾಫಿಕ್ ಅಥವಾ ಸ್ಟಿಕ್ಕರ್ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ನೈಜ ಸಸ್ಯದ ಎಲೆಯ ಫೋಟೋ ತೆಗೆಯಿರಿ (Flat digital graphic / sticker detected. Please photograph real plant leaves)."

        # 5. Minimum Botanical Presence: Must have at least 5% plant pixels
        if plant_ratio < 0.05:
            return False, "ಫೋಟೋದಲ್ಲಿ ಯಾವುದೇ ಬೆಳೆ ಅಥವಾ ಸಸ್ಯದ ಭಾಗಗಳು ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಸಸ್ಯದ ಎಲೆ, ಕಾಂಡ ಅಥವಾ ಹಣ್ಣಿನ ಸ್ಪಷ್ಟ ಫೋಟೋ ನೀಡಿ (No plant or crop foliage detected. Please upload a clear photo of plant leaf, stem, or fruit)."

        # 6. Human Portrait / Skin Dominance Check
        if skin_ratio > 0.15 and plant_ratio < 0.15:
            return False, "ವ್ಯಕ್ತಿಯ ಭಾವಚಿತ್ರ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯದ ಫೋಟೋವನ್ನು ನೀಡಿ (Human portrait detected. Please upload only crop or plant photos)."

        # 7. Face & Profile Detection on Non-Dominant Plant Images (plant_ratio < 0.30)
        if plant_ratio < 0.30 and FACE_CASCADE is not None:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            min_face_size = (max(28, int(min(h, w) * 0.08)), max(28, int(min(h, w) * 0.08)))
            faces = FACE_CASCADE.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=min_face_size)
            if len(faces) == 0 and PROFILE_CASCADE is not None:
                faces = PROFILE_CASCADE.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=min_face_size)

            for (x, y, fw, fh) in faces:
                face_skin = cv2.countNonZero(skin_mask[y:y+fh, x:x+fw])
                face_skin_ratio = face_skin / (fw * fh)
                if face_skin_ratio > 0.12:
                    return False, "ವ್ಯಕ್ತಿಯ ಮುಖದ ಫೋಟೋ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯದ ಎಲೆ/ಕಾಂಡದ ಫೋಟೋವನ್ನು ನೀಡಿ (Human face / person detected. Please upload only crop or plant leaf photos)."

        return True, "Valid plant specimen"
    except Exception as exc:
        return True, f"Passed with exception fallback: {exc}\""""

    new_verify_func = """def verify_plant_specimen(image_bytes: bytes) -> tuple:
    \"\"\"Verify that the image is genuinely a crop or plant/vegetable specimen.
    Strictly rejects photos of persons, human faces, animals, screenshots,
    documents, greeting cards, or non-botanical digital graphics.\"\"\"
    if not image_bytes:
        return False, "ಖಾಲಿ ಚಿತ್ರ (Empty image). ದಯವಿಟ್ಟು ಸ್ಪಷ್ಟವಾದ ಬೆಳೆಯ ಫೋಟೋ ನೀಡಿ."
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            return False, "ಚಿತ್ರವನ್ನು ಪ್ರಕ್ರಿಯೆಗೊಳಿಸಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ಪಷ್ಟ ಫೋಟೋ ನೀಡಿ (Could not process image)."

        h, w = img.shape[:2]
        total = h * w
        if total < 400:
            return False, "ಚಿತ್ರದ ಗಾತ್ರ ತೀರಾ ಕಡಿಮೆಯಾಗಿದೆ (Image resolution is too low)."

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 1. ALWAYS RUN Human Face & Portrait Detection (Frontal & Profile)
        scale_w = min(400, w)
        scale_h = max(1, int(h * (scale_w / w)))
        small_gray = cv2.resize(gray, (scale_w, scale_h))

        faces = []
        if FACE_CASCADE is not None:
            faces = FACE_CASCADE.detectMultiScale(small_gray, scaleFactor=1.08, minNeighbors=3, minSize=(20, 20))
        if len(faces) == 0 and FACE_ALT_CASCADE is not None:
            faces = FACE_ALT_CASCADE.detectMultiScale(small_gray, scaleFactor=1.08, minNeighbors=3, minSize=(20, 20))
        if len(faces) == 0 and PROFILE_CASCADE is not None:
            faces = PROFILE_CASCADE.detectMultiScale(small_gray, scaleFactor=1.08, minNeighbors=3, minSize=(20, 20))

        if len(faces) > 0:
            return False, "ವ್ಯಕ್ತಿಯ ಮುಖದ ಫೋಟೋ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿಯ ಎಲೆ/ಕಾಂಡದ ಫೋಟೋ ನೀಡಿ (Human face detected. Please upload only crop or vegetable photos)."

        # 2. Human Skin Tone Detection (YCrCb + HSV combined for all Indian skin tones)
        ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        skin_ycrcb = cv2.inRange(ycrcb, np.array([0, 133, 77]), np.array([255, 173, 127]))
        skin_hsv = cv2.inRange(hsv, np.array([0, 30, 60]), np.array([25, 180, 255]))
        skin_mask = cv2.bitwise_or(skin_ycrcb, skin_hsv)
        skin_pixels = cv2.countNonZero(skin_mask)
        skin_ratio = skin_pixels / total

        if skin_ratio > 0.12:
            return False, "ವ್ಯಕ್ತಿಯ ಭಾವಚಿತ್ರ ಅಥವಾ ಚರ್ಮದ ಭಾಗಗಳು ಪತ್ತೆಯಾಗಿವೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿಯ ಫೋಟೋ ನೀಡಿ (Human person / skin detected. Please upload only crop or vegetable photos)."

        # 3. Digital Document / Screenshot / White Paper / Chat Screen Detection
        white_mask = (img[:, :, 0] > 240) & (img[:, :, 1] > 240) & (img[:, :, 2] > 240)
        white_ratio = np.count_nonzero(white_mask) / total
        if white_ratio > 0.40:
            return False, "ಡಿಜಿಟಲ್ ಚಿತ್ರ ಅಥವಾ ಸ್ಕ್ರೀನ್‌ಶಾಟ್ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ನೈಜ ಸಸ್ಯದ ಎಲೆ ಅಥವಾ ಬೆಳೆಯ ಫೋಟೋ ನೀಡಿ (Digital document / screenshot detected. Please upload clear photos of real crop leaves)."

        # 4. Botanical Foliage & Vegetable Produce Features
        # Green chlorophyll leaf tissue: H in [26, 92], S in [28, 255], V in [25, 255]
        green_mask = cv2.inRange(hsv, np.array([26, 28, 25]), np.array([92, 255, 255]))
        green_ratio = cv2.countNonZero(green_mask) / total

        # Real yellow chlorosis on leaf (vivid saturation, distinct from pale wall paint)
        yellow_mask = cv2.inRange(hsv, np.array([14, 45, 45]), np.array([27, 255, 255]))
        yellow_ratio = cv2.countNonZero(yellow_mask) / total

        # Leaf brown necrotic lesions (excluding skin)
        brown_mask = cv2.inRange(hsv, np.array([5, 45, 30]), np.array([14, 255, 200]))
        brown_mask = cv2.bitwise_and(brown_mask, cv2.bitwise_not(skin_mask))
        brown_ratio = cv2.countNonZero(brown_mask) / total

        # Vegetable produce: tomato/chili red, brinjal purple, carrot/citrus orange
        red1 = cv2.inRange(hsv, np.array([0, 60, 45]), np.array([12, 255, 255]))
        red2 = cv2.inRange(hsv, np.array([168, 60, 45]), np.array([180, 255, 255]))
        purple = cv2.inRange(hsv, np.array([125, 45, 35]), np.array([165, 255, 255]))
        veg_mask = cv2.bitwise_or(red1, red2)
        veg_mask = cv2.bitwise_or(veg_mask, purple)
        veg_ratio = cv2.countNonZero(veg_mask) / total

        total_plant_ratio = green_ratio + yellow_ratio + brown_ratio + veg_ratio

        # 5. Flat digital graphic / sticker check
        green_pixels_count = cv2.countNonZero(green_mask)
        if green_pixels_count > 500 and (green_pixels_count / total) < 0.40:
            green_bgr = img[green_mask > 0]
            if np.std(green_bgr) < 8.0:
                return False, "ಡಿಜಿಟಲ್ ಗ್ರಾಫಿಕ್ ಅಥವಾ ಸ್ಟಿಕ್ಕರ್ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ನೈಜ ಸಸ್ಯದ ಎಲೆಯ ಫೋಟೋ ತೆಗೆಯಿರಿ (Flat digital graphic / sticker detected. Please photograph real plant leaves)."

        # 6. Minimum Botanical & Vegetable Presence: Must have at least 5% plant or vegetable foliage
        if total_plant_ratio < 0.05:
            return False, "ಫೋಟೋದಲ್ಲಿ ಯಾವುದೇ ಬೆಳೆ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿ ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಸಸ್ಯದ ಎಲೆ, ಕಾಂಡ ಅಥವಾ ತರಕಾರಿಯ ಸ್ಪಷ್ಟ ಫೋಟೋ ನೀಡಿ (No plant or vegetable foliage detected. Please upload a clear photo of plant leaf, stem, or vegetable)."

        return True, "Valid plant specimen"
    except Exception as exc:
        return False, f"ಚಿತ್ರ ಪರಿಶೀಲನೆ ದೋಷ (Image verification error): {exc}\""""

    c_norm = content.replace("\r\n", "\n")
    old_cas_norm = old_cascade_block.replace("\r\n", "\n")
    new_cas_norm = new_cascade_block.replace("\r\n", "\n")
    old_ver_norm = old_verify_func.replace("\r\n", "\n")
    new_ver_norm = new_verify_func.replace("\r\n", "\n")

    if old_cas_norm in c_norm:
        c_norm = c_norm.replace(old_cas_norm, new_cas_norm, 1)
        print("1. Replaced cascade block in pipeline.py")
    else:
        print("1. FAILED to find cascade block in pipeline.py")
        sys.exit(1)

    if old_ver_norm in c_norm:
        c_norm = c_norm.replace(old_ver_norm, new_ver_norm, 1)
        print("2. Replaced verify_plant_specimen in pipeline.py")
    else:
        print("2. FAILED to find verify_plant_specimen in pipeline.py")
        sys.exit(1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(c_norm)
    print("pipeline.py updated successfully.")

def patch_fusion():
    path = "smart-agriculture/backend/disease/fusion.py"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # In fusion.py:
    # 1. Add urllib.parse import if missing
    if "import urllib.parse" not in content:
        content = "import urllib.parse\n" + content

    old_non_plant = """    # Check non-plant flag
    non_plant = [e for e in active_engines if e.get("uncertain") and "not_a_plant" in str(e.get("note", "")).lower()]
    if non_plant:
        return {
            "status": "unable_to_determine",
            "verification_status": "Non-Plant Image",
            "crop": user_crop or "Specimen",
            "condition": "Unsupported Image / Not a Plant",
            "scientific_name": "N/A",
            "cause": "The uploaded photo does not appear to show a crop leaf, fruit, or plant tissue.",
            "chemical_treatment": "", "organic_treatment": "", "cultural_prevention": "",
            "confidence": 0.0,
            "symptoms": [],
            "engines": engines,
            "reason": "The uploaded photo was evaluated as non-plant material.",
            "detail": "Please upload a clear, well-lit photograph of a crop leaf or affected plant part."
        }"""

    new_non_plant = """    # Strict non-plant detection check from Gemini, OpenAI or engines
    is_non_plant = False
    if gemini and (gemini.get("not_a_plant") or "not_a_plant" in str(gemini.get("note", "")).lower() or gemini.get("crop") in ("Non-Plant", "Human", "Person")):
        is_non_plant = True
    if openai and (openai.get("not_a_plant") or "not_a_plant" in str(openai.get("note", "")).lower() or openai.get("crop") in ("Non-Plant", "Human", "Person")):
        is_non_plant = True
    if any(e.get("uncertain") and "not_a_plant" in str(e.get("note", "")).lower() for e in active_engines):
        is_non_plant = True

    if is_non_plant:
        return {
            "status": "error",
            "error_type": "not_a_plant",
            "verification_status": "Non-Plant Image Rejected",
            "crop": "Non-Plant Specimen",
            "condition": "Rejected — Not a Plant",
            "scientific_name": "N/A",
            "cause": "The uploaded photo does not appear to show a crop leaf, fruit, or plant tissue.",
            "chemical_treatment": "", "organic_treatment": "", "cultural_prevention": "",
            "confidence": 0.0,
            "symptoms": ["Non-plant, person, animal, or object detected."],
            "engines": engines,
            "reason": "ಚಿತ್ರದಲ್ಲಿ ಯಾವುದೇ ಸಸ್ಯ ಅಥವಾ ಬೆಳೆ ಕಂಡುಬಂದಿಲ್ಲ. ಕೇವಲ ಬೆಳೆಯ ಫೋಟೋ ನೀಡಿ (The uploaded photo was evaluated as non-plant material).",
            "detail": "Please upload a clear, well-lit photograph of a crop leaf or vegetable."
        }"""

    old_verdict_block = """    if _healthy_name(final_cond) and final_conf >= 0.45:
        status = "healthy"
        reason = f"Analyzed across active models. Crop specimen appears healthy ({final_conf * 100:.1f}% confidence)."
    elif final_conf >= 0.50:
        status = "identified"
        reason = f"Diagnosed with {final_conf * 100:.1f}% confidence."
    elif final_conf >= 0.35:
        status = "low_confidence"
        verification_status = "ಮರುಪರಿಶೀಲನೆ ಅಗತ್ಯ (Low Confidence)"
        reason = f"ಕಡಿಮೆ ವಿಶ್ವಾಸಾರ್ಹತೆ ({final_conf * 100:.1f}%). ದಯವಿಟ್ಟು ನೈಜ ಸಸ್ಯದ ಎಲೆಯ ಇನ್ನಷ್ಟು ಸ್ಪಷ್ಟ ಫೋಟೋ ನೀಡಿ."
    else:
        status = "unable_to_determine"
        verification_status = "ತಜ್ಞರ ಸಲಹೆ ಅಗತ್ಯ (Unable to Determine)"
        reason = "ಚಿತ್ರದಲ್ಲಿ ಯಾವುದೇ ಸಸ್ಯ ರೋಗ ನಿಖರವಾಗಿ ಪತ್ತೆಯಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ನೈಜ ಸಸ್ಯದ ಎಲೆಯ ಸ್ಪಷ್ಟ, ಹತ್ತಿರದ ಫೋಟೋ ನೀಡಿ.\""""

    new_verdict_block = """    if _healthy_name(final_cond) and final_conf >= 0.45:
        status = "healthy"
        reason = f"Analyzed across active models. Crop specimen appears healthy ({final_conf * 100:.1f}% confidence)."
    elif final_conf >= 0.45:
        status = "identified"
        reason = f"Diagnosed with {final_conf * 100:.1f}% confidence."
    elif final_conf >= 0.35:
        status = "low_confidence"
        verification_status = "ಮರುಪರಿಶೀಲನೆ ಅಗತ್ಯ (Low Confidence)"
        reason = f"ಕಡಿಮೆ ವಿಶ್ವಾಸಾರ್ಹತೆ ({final_conf * 100:.1f}%). ದಯವಿಟ್ಟು ನೈಜ ಸಸ್ಯದ ಎಲೆಯ ಇನ್ನಷ್ಟು ಸ್ಪಷ್ಟ ಫೋಟೋ ನೀಡಿ."
    else:
        status = "unable_to_determine"
        verification_status = "ತಜ್ಞರ ಸಲಹೆ ಅಗತ್ಯ (Unable to Determine)"
        final_cond = "ಅನಿರ್ದಿಷ್ಟ ಸಸ್ಯ ಲಕ್ಷಣಗಳು (Undetermined Specimen)"
        sci_name = "N/A"
        reason = "ಚಿತ್ರದಲ್ಲಿ ಯಾವುದೇ ಸಸ್ಯ ರೋಗ ನಿಖರವಾಗಿ ಪತ್ತೆಯಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ನೈಜ ಸಸ್ಯದ ಎಲೆಯ ಸ್ಪಷ್ಟ, ಹತ್ತಿರದ ಫೋಟೋ ನೀಡಿ."

    # Direct Google Search query link for authentic agricultural cross-verification
    google_q = f"{final_crop} {final_cond} {sci_name if sci_name != 'N/A' else ''} plant disease symptoms treatment"
    google_verify_url = f"https://www.google.com/search?q={urllib.parse.quote(google_q.strip())}\""""

    old_ret = '        "total_engines": len(engines)\n    }'
    new_ret = '        "total_engines": len(engines),\n        "google_verify_url": google_verify_url\n    }'

    c_norm = content.replace("\r\n", "\n")
    old_non_norm = old_non_plant.replace("\r\n", "\n")
    new_non_norm = new_non_plant.replace("\r\n", "\n")
    old_vb_norm = old_verdict_block.replace("\r\n", "\n")
    new_vb_norm = new_verdict_block.replace("\r\n", "\n")
    old_ret_norm = old_ret.replace("\r\n", "\n")
    new_ret_norm = new_ret.replace("\r\n", "\n")

    if old_non_norm in c_norm:
        c_norm = c_norm.replace(old_non_norm, new_non_norm, 1)
        print("3. Replaced non_plant block in fusion.py")
    else:
        print("3. FAILED to find non_plant block in fusion.py")
        sys.exit(1)

    if old_vb_norm in c_norm:
        c_norm = c_norm.replace(old_vb_norm, new_vb_norm, 1)
        print("4. Replaced verdict block in fusion.py")
    else:
        print("4. FAILED to find verdict block in fusion.py")
        sys.exit(1)

    if old_ret_norm in c_norm:
        c_norm = c_norm.replace(old_ret_norm, new_ret_norm, 1)
        print("5. Added google_verify_url to return in fusion.py")
    else:
        print("5. FAILED to find return dict in fusion.py")
        sys.exit(1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(c_norm)
    print("fusion.py updated successfully.")

if __name__ == "__main__":
    patch_pipeline()
    patch_fusion()
