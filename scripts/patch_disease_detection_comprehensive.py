import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

print("Starting comprehensive disease detection patch...")

# ==============================================================================
# 1. Patch smart-agriculture/backend/disease/pipeline.py
# ==============================================================================
p_path = r"e:\Major\smart-agriculture\backend\disease\pipeline.py"
with open(p_path, "r", encoding="utf-8") as f:
    p_code = f.read()

# Replace verify_plant_specimen function
target_verify = '''def verify_plant_specimen(image_bytes: bytes) -> tuple:
    """Verify that the image is genuinely a crop or plant/vegetable specimen.
    Strictly rejects photos of persons, human faces, animals, screenshots,
    documents, greeting cards, or non-botanical digital graphics."""'''

new_verify_func = '''def verify_plant_specimen(image_bytes: bytes) -> tuple:
    """Verify that the image is genuinely a crop or plant/vegetable specimen.
    Strictly rejects photos of persons, human faces, animals, screenshots,
    documents, greeting cards, or non-botanical digital graphics."""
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
        ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        # 1. Human Face & Portrait Detection with Skin Verification
        scale_w = min(400, w)
        scale_h = max(1, int(h * (scale_w / w)))
        small_gray = cv2.resize(gray, (scale_w, scale_h))

        faces = []
        if FACE_CASCADE is not None:
            faces = FACE_CASCADE.detectMultiScale(small_gray, scaleFactor=1.1, minNeighbors=4, minSize=(24, 24))
        if len(faces) == 0 and FACE_ALT_CASCADE is not None:
            faces = FACE_ALT_CASCADE.detectMultiScale(small_gray, scaleFactor=1.1, minNeighbors=4, minSize=(24, 24))
        if len(faces) == 0 and PROFILE_CASCADE is not None:
            faces = PROFILE_CASCADE.detectMultiScale(small_gray, scaleFactor=1.1, minNeighbors=4, minSize=(24, 24))

        if len(faces) > 0:
            return False, "ವ್ಯಕ್ತಿಯ ಮುಖದ ಫೋಟೋ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿಯ ಎಲೆ/ಕಾಂಡದ ಫೋಟೋ ನೀಡಿ (Human face detected. Please upload only crop or vegetable photos)."

        # 2. Strict Human Skin Tone Detection (Requires BOTH YCrCb AND HSV match simultaneously)
        skin_ycrcb = cv2.inRange(ycrcb, np.array([0, 135, 80]), np.array([255, 175, 125]))
        skin_hsv = cv2.inRange(hsv, np.array([0, 25, 50]), np.array([22, 170, 250]))
        skin_mask = cv2.bitwise_and(skin_ycrcb, skin_hsv)
        skin_pixels = cv2.countNonZero(skin_mask)
        skin_ratio = skin_pixels / total

        # 3. Botanical Foliage, Floral Petals & Vegetable Produce Detection
        # Green chlorophyll leaf/stem: H in [26, 95]
        green_mask = cv2.inRange(hsv, np.array([26, 25, 25]), np.array([95, 255, 255]))
        green_pixels = cv2.countNonZero(green_mask)
        green_ratio = green_pixels / total

        # Yellow chlorosis / floral petals: H in [14, 25]
        yellow_mask = cv2.inRange(hsv, np.array([14, 35, 40]), np.array([25, 255, 255]))
        yellow_pixels = cv2.countNonZero(yellow_mask)

        # Leaf brown necrotic lesions / stem bark
        brown_mask = cv2.inRange(hsv, np.array([5, 35, 20]), np.array([14, 255, 200]))
        brown_pixels = cv2.countNonZero(brown_mask)

        # Floral petals & fruit produce: Red, pink, magenta, purple (e.g. rose, tomato, chili, eggplant, peach)
        floral_pink = cv2.inRange(hsv, np.array([140, 30, 40]), np.array([179, 255, 255]))
        floral_red = cv2.inRange(hsv, np.array([0, 60, 40]), np.array([13, 255, 255]))
        purple_mask = cv2.inRange(hsv, np.array([125, 40, 35]), np.array([140, 255, 255]))
        floral_mask = cv2.bitwise_or(cv2.bitwise_or(floral_pink, floral_red), purple_mask)
        floral_pixels = cv2.countNonZero(floral_mask)

        # White powdery mildew coating on buds/leaves
        mildew_mask = cv2.inRange(hsv, np.array([0, 0, 130]), np.array([180, 55, 255]))
        mildew_pixels = cv2.countNonZero(mildew_mask)

        total_botanical = (green_pixels + yellow_pixels + brown_pixels + floral_pixels) / total

        # 4. Digital Document / Screenshot / White Paper / Chat Screen Detection
        white_mask = (img[:, :, 0] > 240) & (img[:, :, 1] > 240) & (img[:, :, 2] > 240)
        white_ratio = np.count_nonzero(white_mask) / total
        if white_ratio > 0.40 and total_botanical < 0.05:
            return False, "ಡಿಜಿಟಲ್ ಚಿತ್ರ ಅಥವಾ ಸ್ಕ್ರೀನ್‌ಶಾಟ್ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ನೈಜ ಸಸ್ಯದ ಎಲೆ ಅಥವಾ ಬೆಳೆಯ ಫೋಟೋ ನೀಡಿ (Digital document / screenshot detected. Please upload clear photos of real crop leaves)."

        # 5. Human Skin / Person Rejection: High human skin tone with virtually zero leaf chlorophyll
        if skin_ratio > 0.25 and green_ratio < 0.03:
            return False, "ವ್ಯಕ್ತಿಯ ಭಾವಚಿತ್ರ ಅಥವಾ ಚರ್ಮದ ಭಾಗಗಳು ಪತ್ತೆಯಾಗಿವೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿಯ ಫೋಟೋ ನೀಡಿ (Human person / skin detected. Please upload only crop or vegetable photos)."

        # 6. Flat digital graphic / sticker check
        if green_pixels > 500 and green_ratio < 0.40:
            green_bgr = img[green_mask > 0]
            if np.std(green_bgr) < 8.0:
                return False, "ಡಿಜಿಟಲ್ ಗ್ರಾಫಿಕ್ ಅಥವಾ ಸ್ಟಿಕ್ಕರ್ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ನೈಜ ಸಸ್ಯದ ಎಲೆಯ ಫೋಟೋ ತೆಗೆಯಿರಿ (Flat digital graphic / sticker detected. Please photograph real plant leaves)."

        # 7. Minimum Botanical & Vegetable Presence: Must have at least 4% plant, flower, fruit, or mildew foliage
        if (total_botanical < 0.04) and (mildew_pixels / total < 0.15):
            return False, "ಫೋಟೋದಲ್ಲಿ ಯಾವುದೇ ಬೆಳೆ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿ ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಸಸ್ಯದ ಎಲೆ, ಕಾಂಡ ಅಥವಾ ತರಕಾರಿಯ ಸ್ಪಷ್ಟ ಫೋಟೋ ನೀಡಿ (No plant or vegetable foliage detected. Please upload a clear photo of plant leaf, stem, or vegetable)."

        return True, "Valid plant specimen"
    except Exception as exc:
        return False, f"ಚಿತ್ರ ಪರಿಶೀಲನೆ ದೋಷ (Image verification error): {exc}"'''

# Replace from def verify_plant_specimen down to return True, "Valid plant specimen"\n    except Exception as exc:\n        return False, f"ಚಿತ್ರ ಪರಿಶೀಲನೆ ದೋಷ (Image verification error): {exc}"
verify_regex = r"def verify_plant_specimen\(image_bytes: bytes\) -> tuple:.*?(?=def load_reference)"
p_code = re.sub(verify_regex, new_verify_func + "\n\n\n", p_code, flags=re.DOTALL)

# Pass user_crop to vision_gemini and vision_openai
p_code = p_code.replace(
    'f_gem = _AI_EXECUTOR.submit(vision_gemini.analyze, image_bytes, mime)',
    'f_gem = _AI_EXECUTOR.submit(vision_gemini.analyze, image_bytes, mime, user_crop)'
)
p_code = p_code.replace(
    'f_oai = _AI_EXECUTOR.submit(vision_openai.analyze, image_bytes, mime)',
    'f_oai = _AI_EXECUTOR.submit(vision_openai.analyze, image_bytes, mime, user_crop)'
)

with open(p_path, "w", encoding="utf-8") as f:
    f.write(p_code)
print("Updated pipeline.py.")

# ==============================================================================
# 2. Patch smart-agriculture/backend/disease/vision_opencv.py
# ==============================================================================
cv_path = r"e:\Major\smart-agriculture\backend\disease\vision_opencv.py"
with open(cv_path, "r", encoding="utf-8") as f:
    cv_code = f.read()

# Replace foliage check to include floral red/pink/purple and white mildew
old_cv_foliage = '''        # 2. Chlorosis / Yellowing mask
        lower_yellow = np.array([15, 30, 30])
        upper_yellow = np.array([34, 255, 255])
        mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)
        yellow_pixels = cv2.countNonZero(mask_yellow)
        
        # Foliage check: must have sufficient green or yellow plant foliage
        foliage_mask = cv2.bitwise_or(mask_green, mask_yellow)
        foliage_pixels = cv2.countNonZero(foliage_mask)
        foliage_ratio = foliage_pixels / total_pixels

        if foliage_ratio < 0.04:'''

new_cv_foliage = '''        # 2. Chlorosis / Yellowing mask
        lower_yellow = np.array([14, 30, 30])
        upper_yellow = np.array([34, 255, 255])
        mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)
        yellow_pixels = cv2.countNonZero(mask_yellow)

        # 2b. Floral Petals & Fruit Produce mask (rose, tomato, chili, eggplant, peach)
        floral_pink = cv2.inRange(hsv, np.array([140, 30, 40]), np.array([179, 255, 255]))
        floral_red = cv2.inRange(hsv, np.array([0, 60, 40]), np.array([13, 255, 255]))
        purple_mask = cv2.inRange(hsv, np.array([125, 40, 35]), np.array([140, 255, 255]))
        mask_floral = cv2.bitwise_or(cv2.bitwise_or(floral_pink, floral_red), purple_mask)
        floral_pixels = cv2.countNonZero(mask_floral)

        # 2c. White powdery mildew mask
        mask_mildew = cv2.inRange(hsv, np.array([0, 0, 130]), np.array([180, 55, 255]))
        mildew_pixels = cv2.countNonZero(mask_mildew)
        has_mildew = (mildew_pixels / total_pixels) > 0.15
        
        # Foliage check: must have sufficient botanical foliage
        foliage_mask = cv2.bitwise_or(cv2.bitwise_or(mask_green, mask_yellow), mask_floral)
        foliage_pixels = cv2.countNonZero(foliage_mask)
        foliage_ratio = foliage_pixels / total_pixels

        if foliage_ratio < 0.03 and not has_mildew:'''

if old_cv_foliage in cv_code:
    cv_code = cv_code.replace(old_cv_foliage, new_cv_foliage)
    print("Updated foliage check in vision_opencv.py.")
else:
    print("Warning: old_cv_foliage not found in vision_opencv.py.")

# Add has_mildew to return dict in vision_opencv.py
old_cv_ret = '''        return {
            "engine": "opencv",
            "available": True,
            "crop": user_crop or "Crop / Plant",
            "condition": condition,
            "healthy": is_healthy,
            "confidence": confidence,
            "uncertain": False,
            "green_ratio": green_ratio,
            "yellow_ratio": yellow_ratio,
            "necrotic_ratio": necrotic_ratio,
            "lesion_count": lesion_count,
            "laplacian_var": laplacian_var,
            "symptoms": symptoms,
            "note": f"Visual color decomposition: {green_ratio}% green, {yellow_ratio}% chlorosis, {necrotic_ratio}% lesions."
        }'''

new_cv_ret = '''        if has_mildew:
            symptoms.insert(0, f"White powdery fungal coating on foliage/buds covering {round((mildew_pixels/total_pixels)*100, 1)}% of surface.")
            if is_healthy:
                condition = "Powdery Mildew Coating"
                is_healthy = False

        return {
            "engine": "opencv",
            "available": True,
            "crop": user_crop or "Crop / Plant",
            "condition": condition,
            "healthy": is_healthy,
            "has_mildew": has_mildew,
            "confidence": confidence,
            "uncertain": False,
            "green_ratio": green_ratio,
            "yellow_ratio": yellow_ratio,
            "necrotic_ratio": necrotic_ratio,
            "lesion_count": lesion_count,
            "laplacian_var": laplacian_var,
            "symptoms": symptoms,
            "note": f"Visual color decomposition: {green_ratio}% green, {yellow_ratio}% chlorosis, {necrotic_ratio}% lesions."
        }'''

if old_cv_ret in cv_code:
    cv_code = cv_code.replace(old_cv_ret, new_cv_ret)
    print("Updated return dictionary in vision_opencv.py.")
else:
    print("Warning: old_cv_ret not found in vision_opencv.py.")

with open(cv_path, "w", encoding="utf-8") as f:
    f.write(cv_code)

# ==============================================================================
# 3. Patch smart-agriculture/backend/disease/vision_gemini.py
# ==============================================================================
gem_path = r"e:\Major\smart-agriculture\backend\disease\vision_gemini.py"
with open(gem_path, "r", encoding="utf-8") as f:
    gem_code = f.read()

gem_code = gem_code.replace(
    'def analyze(image_bytes: bytes, mime: str) -> dict:',
    'def analyze(image_bytes: bytes, mime: str, user_crop: str = "") -> dict:'
)

gem_code = gem_code.replace(
    '_TIMEOUT = (2.0, 2.5)',
    '_TIMEOUT = (3.0, 4.0)'
)

old_gem_body = '''    body = {
        "contents": [{"parts": [
            {"text": _PROMPT},
            {"inline_data": {"mime_type": mime or "image/jpeg",
                             "data": base64.b64encode(image_bytes).decode("ascii")}}]}],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 2048},
    }'''

new_gem_body = '''    prompt_text = (f"The farmer has identified this specimen as: '{user_crop}'. Analyze this {user_crop} photograph carefully for symptoms and specific diseases of {user_crop}.\\n" + _PROMPT) if user_crop else _PROMPT
    body = {
        "contents": [{"parts": [
            {"text": prompt_text},
            {"inline_data": {"mime_type": mime or "image/jpeg",
                             "data": base64.b64encode(image_bytes).decode("ascii")}}]}],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 2048},
    }'''

if old_gem_body in gem_code:
    gem_code = gem_code.replace(old_gem_body, new_gem_body)
    print("Updated prompt_text in vision_gemini.py.")
else:
    print("Warning: old_gem_body not found in vision_gemini.py.")

with open(gem_path, "w", encoding="utf-8") as f:
    f.write(gem_code)

# ==============================================================================
# 4. Patch smart-agriculture/backend/disease/vision_openai.py
# ==============================================================================
oai_path = r"e:\Major\smart-agriculture\backend\disease\vision_openai.py"
with open(oai_path, "r", encoding="utf-8") as f:
    oai_code = f.read()

oai_code = oai_code.replace(
    'def analyze(image_bytes: bytes, mime: str) -> dict:',
    'def analyze(image_bytes: bytes, mime: str, user_crop: str = "") -> dict:'
)

oai_code = oai_code.replace(
    '_TIMEOUT = (2.0, 2.5)',
    '_TIMEOUT = (3.0, 4.0)'
)

old_oai_text = '''                 "text": "You are an expert plant pathologist. Analyze this "
                         "crop/leaf photograph carefully. " + _SCHEMA},'''

new_oai_text = '''                 "text": (f"The farmer has identified this specimen as: '{user_crop}'. Analyze this {user_crop} photograph carefully for symptoms and specific diseases of {user_crop}. " if user_crop else "") + "You are an expert plant pathologist. Analyze this crop/leaf photograph carefully. " + _SCHEMA},'''

if old_oai_text in oai_code:
    oai_code = oai_code.replace(old_oai_text, new_oai_text)
    print("Updated prompt in vision_openai.py.")
else:
    print("Warning: old_oai_text not found in vision_openai.py.")

with open(oai_path, "w", encoding="utf-8") as f:
    f.write(oai_code)

print("Saved updated vision_gemini.py and vision_openai.py.")
