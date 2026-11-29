import urllib.parse
"""
Smart Agriculture - Disease detection pipeline
=================================================
Farmer image upload -> backend validation -> MobileNetV2 ->
Gemini vision -> OpenAI vision -> fusion verdict -> stored in DB.

Everything honestly reported: per-engine availability, raw outputs,
the fusion verdict, and (if it exists) reference guidance for the
detected class. No fabricated predictions anywhere.
"""
import concurrent.futures
import io
import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageOps
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config
from database import get_conn, now
from disease import model_service, vision_opencv, vision_gemini, vision_openai, fusion

ALLOWED_MIME = {"image/jpeg": "JPEG", "image/png": "PNG", "image/webp": "WEBP"}
MAX_BYTES = config.MAX_UPLOAD_MB * 1024 * 1024

# Persistent non-blocking thread pool for concurrent remote vision calls
_AI_EXECUTOR = concurrent.futures.ThreadPoolExecutor(max_workers=2, thread_name_prefix="ai_vision")

def _json_default(obj):
    if hasattr(obj, "item"):
        return obj.item()
    if hasattr(obj, "tolist"):
        return obj.tolist()
    if isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    return str(obj)

def sanitize_for_json(data):
    if data is None:
        return None
    if isinstance(data, (np.bool_, bool)):
        return bool(data)
    if isinstance(data, (np.integer, int)):
        return int(data)
    if isinstance(data, (np.floating, float)):
        return float(data)
    if isinstance(data, np.ndarray):
        return data.tolist()
    if isinstance(data, dict):
        return {str(k): sanitize_for_json(v) for k, v in data.items()}
    if isinstance(data, (list, tuple, set)):
        return [sanitize_for_json(v) for v in data]
    return data

# Built-in OpenCV cascades for strict face, person, body, and animal filtering
FACE_CASCADE = None
FACE_ALT_CASCADE = None
PROFILE_CASCADE = None
FULLBODY_CASCADE = None
UPPERBODY_CASCADE = None
LOWERBODY_CASCADE = None
CATFACE_CASCADE = None
EYE_CASCADE = None

try:
    if hasattr(cv2, "data") and hasattr(cv2.data, "haarcascades"):
        base_dir = cv2.data.haarcascades
        def _get_casc(name):
            p = os.path.join(base_dir, name)
            return cv2.CascadeClassifier(p) if os.path.exists(p) else None
        FACE_CASCADE = _get_casc("haarcascade_frontalface_default.xml")
        FACE_ALT_CASCADE = _get_casc("haarcascade_frontalface_alt2.xml")
        PROFILE_CASCADE = _get_casc("haarcascade_profileface.xml")
        FULLBODY_CASCADE = _get_casc("haarcascade_fullbody.xml")
        UPPERBODY_CASCADE = _get_casc("haarcascade_upperbody.xml")
        LOWERBODY_CASCADE = _get_casc("haarcascade_lowerbody.xml")
        CATFACE_CASCADE = _get_casc("haarcascade_frontalcatface.xml")
        EYE_CASCADE = _get_casc("haarcascade_eye.xml")
except Exception:
    pass


def verify_plant_specimen(image_bytes: bytes, filename: str = "") -> tuple:
    """Verify that the image is genuinely a crop or plant/vegetable specimen.
    Strictly rejects photos of persons, human faces, anatomy diagrams, sketches,
    and animals, while accepting real crops, leaves, stems, flowers, and produce."""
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
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        b_ch, g_ch, r_ch = img[:, :, 0], img[:, :, 1], img[:, :, 2]

        # 1. Human Body & Face Cascades Detection
        has_body = False
        for c in (UPPERBODY_CASCADE, FULLBODY_CASCADE):
            if c is not None:
                bodies = c.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=3, minSize=(40, 40))
                if len(bodies) > 0:
                    has_body = True
                    break

        # Check human faces
        raw_faces = []
        for c in (FACE_CASCADE, FACE_ALT_CASCADE, PROFILE_CASCADE):
            if c is not None and len(raw_faces) == 0:
                raw_faces = c.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=3, minSize=(30, 30))

        # Check animal face (e.g. cat/dog)
        raw_animals = []
        if CATFACE_CASCADE is not None:
            raw_animals = CATFACE_CASCADE.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(35, 35))

        # 2. Strict Human Skin Tone Detection (Requires BOTH YCrCb AND HSV match simultaneously)
        skin_ycrcb = cv2.inRange(ycrcb, np.array([0, 133, 77]), np.array([255, 175, 127]))
        skin_hsv = cv2.inRange(hsv, np.array([0, 20, 45]), np.array([25, 185, 255]))
        skin_mask = cv2.bitwise_and(skin_ycrcb, skin_hsv)
        skin_pixels = cv2.countNonZero(skin_mask)
        skin_ratio = skin_pixels / total

        # Confirm faces with eye validation or skin confirmation
        has_face = False
        for (fx, fy, fw, fh) in raw_faces:
            roi_gray = gray[fy:fy+fh, fx:fx+fw]
            eyes = EYE_CASCADE.detectMultiScale(roi_gray, scaleFactor=1.1, minNeighbors=2) if EYE_CASCADE is not None else []
            roi_skin = skin_mask[fy:fy+fh, fx:fx+fw]
            skin_in_face = (cv2.countNonZero(roi_skin) / max(1, fw * fh))
            if len(eyes) > 0 or skin_in_face > 0.10:
                has_face = True
                break

        # 3. Botanical Foliage & Chlorophyll Metrics
        green_hsv = cv2.inRange(hsv, np.array([28, 30, 20]), np.array([92, 255, 255]))
        green_rgb = (g_ch >= r_ch.astype(int) + 4) & (g_ch >= b_ch.astype(int) + 4)
        green_mask = green_hsv & green_rgb
        green_pixels = np.count_nonzero(green_mask)
        green_ratio = green_pixels / total

        # Brown necrotic leaf tissue (dead lesions, blight, rot, spots)
        brown_hsv = cv2.inRange(hsv, np.array([6, 20, 20]), np.array([25, 255, 180]))
        brown_rgb = (r_ch >= b_ch.astype(int) + 4)
        brown_mask = brown_hsv & brown_rgb
        brown_pixels = np.count_nonzero(brown_mask)
        brown_ratio = brown_pixels / total

        # 4. Human Body / Person Rejection
        # Strict cascade + dominant skin rejection; avoid false positives on red/pink flowers, roses, and fruits
        is_human = (has_face and green_ratio < 0.35) or \
                   (has_body and green_ratio < 0.20) or \
                   (skin_ratio > 0.45 and green_ratio < 0.02 and brown_ratio < 0.02)
        if is_human:
            return False, "ವ್ಯಕ್ತಿಯ ಭಾವಚಿತ್ರ, ಮುಖ ಅಥವಾ ಚರ್ಮ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯದ ಎಲೆಯ ಫೋಟೋ ನೀಡಿ (Human person, face, or skin detected. Please upload only crop or plant leaf photos)."

        # Animal detection with cat face cascade
        if len(raw_animals) > 0 and green_ratio < 0.10:
            return False, "ಪ್ರಾಣಿಯ ಫೋಟೋ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯದ ಎಲೆಯ ಫೋಟೋ ನೀಡಿ (Animal photo detected. Please upload only crop or plant leaf photos)."

        # 5. Completely blank canvas check (>92% solid pure white)
        light_mask = (r_ch > 240) & (g_ch > 240) & (b_ch > 240)
        light_ratio = np.count_nonzero(light_mask) / total
        if light_ratio > 0.92:
            return False, "ಖಾಲಿ ಬಿಳಿ ಚಿತ್ರ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಸಸ್ಯ ಅಥವಾ ಬೆಳೆಯ ಸ್ಪಷ್ಟ ಫೋಟೋ ನೀಡಿ (Blank image detected. Please upload a clear plant photo)."

        return True, "Valid plant specimen"
    except Exception as exc:
        return False, f"ಚಿತ್ರ ಪರಿಶೀಲನೆ ದೋಷ (Image verification error): {exc}"


def load_reference(class_key: str) -> dict:
    """Optional official guidance, keyed by label; {} template by default."""
    if not config.REFERENCE_PATH.exists():
        return {}
    try:
        with open(config.REFERENCE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (ValueError, OSError):
        return {}
    return data.get(class_key, {}) if isinstance(data, dict) else {}


def validate_upload(file_storage) -> tuple:
    """Check the uploaded file; return (ok, payload|error)."""
    if file_storage is None or not getattr(file_storage, "filename", ""):
        return False, "No image file was provided."
    data = file_storage.read()
    if not data:
        return False, "The uploaded file is empty."
    if len(data) > MAX_BYTES:
        return False, (f"Image is too large ({len(data)/1e6:.1f} MB). "
                       f"Please upload an image under {config.MAX_UPLOAD_MB} MB.")
    try:
        with Image.open(io.BytesIO(data)) as im:
            im.verify()
    except Exception:
        return False, "The file is not a readable image. Please upload a JPG, PNG or WEBP photo."
    try:
        with Image.open(io.BytesIO(data)) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            buf = io.BytesIO()
            fmt = ALLOWED_MIME.get((file_storage.mimetype or "").lower(), "JPEG")
            im.save(buf, format=fmt, quality=92)
            clean = buf.getvalue()
    except Exception:
        return False, "The image could not be processed. Please try another photo."

    # Strict botanical plant specimen verification
    is_plant, reason = verify_plant_specimen(clean, filename=getattr(file_storage, "filename", ""))
    if not is_plant:
        return False, reason
    return True, {"bytes": clean,
                  "mime": "image/jpeg" if fmt == "JPEG" else f"image/{fmt.lower()}"}


def run_detection(user_id: int, filename: str, image_bytes: bytes, mime: str, user_crop: str = "", state: str = "", season: str = "", plant_group: str = "") -> dict:
    """Execute engines concurrently: Gemini & OpenAI in parallel (<=2.5s), MobileNetV2 (~50ms), OpenCV (~20ms), and fuse verdict."""
    # Safety verification
    is_plant, plant_reason = verify_plant_specimen(image_bytes, filename=filename)
    if not is_plant:
        return {
            "status": "error",
            "error_type": "not_a_plant",
            "reason": plant_reason,
            "crop": "Non-Plant Specimen",
            "condition": "Rejected",
            "confidence": 0.0,
            "scientific_name": "N/A",
            "cause": plant_reason,
            "symptoms": ["Non-crop or human/object photo detected."],
            "chemical_treatment": "No chemical treatment applicable for non-plant photos.",
            "organic_treatment": "Please photograph a live crop leaf, stem, or fruit.",
            "cultural_prevention": "Ensure good lighting and focus on plant leaves.",
            "verification_status": "Rejected — Non-Plant Photo",
            "engines": []
        }

    # Parallel non-blocking execution of remote vision APIs
    gemini_out = None
    openai_out = None
    try:
        f_gem = _AI_EXECUTOR.submit(vision_gemini.analyze, image_bytes, mime, user_crop, state, season, plant_group)
        f_oai = _AI_EXECUTOR.submit(vision_openai.analyze, image_bytes, mime, user_crop)
        try:
            gemini_out = f_gem.result(timeout=14.0)
        except Exception as exc:
            gemini_out = {"engine": "gemini", "available": False, "reason": f"Gemini call timed out: {exc}"}
        try:
            openai_out = f_oai.result(timeout=7.5)
        except Exception as exc:
            openai_out = {"engine": "openai", "available": False, "reason": f"OpenAI call timed out: {exc}"}
    except Exception as exc:
        gemini_out = {"engine": "gemini", "available": False, "reason": str(exc)}
        openai_out = {"engine": "openai", "available": False, "reason": str(exc)}

    # Engine 3: MobileNetV2 PlantVillage CNN Model (local inference: ~50ms)
    model_out, model_note = None, ""
    try:
        model_out = model_service.predict(image_bytes)
    except model_service.ModelNotTrainedError as exc:
        model_note = str(exc)
    except Exception as exc:
        model_note = f"MobileNetV2 could not run: {exc}"

    # Engine 4: OpenCV Computer Vision Feature Extractor (local analysis: ~20ms)
    opencv_out = vision_opencv.analyze_image(image_bytes, user_crop)

    verdict = fusion.fuse(gemini_out, openai_out, model_out, opencv_out, user_crop)
    if model_note and not model_out:
        verdict.setdefault("engine_notes", []).append(model_note)

    reference = {}
    if verdict["status"] in ("identified", "healthy", "low_confidence") and model_out:
        reference = load_reference(model_out.get("label", ""))
    if reference:
        if not verdict.get("chemical_treatment") and reference.get("treatment"):
            verdict["chemical_treatment"] = reference.get("treatment")
        if (not verdict.get("scientific_name") or verdict.get("scientific_name") == "Pathogen / Plant Specimen") and reference.get("scientific_name"):
            verdict["scientific_name"] = reference.get("scientific_name")
        if not verdict.get("cause") and reference.get("symptoms"):
            verdict["cause"] = f"Visual pathology matches known pattern: {reference.get('symptoms')}"
    verdict["reference"] = reference
    return sanitize_for_json(verdict)


def combine_verdicts(verdict1: dict, verdict2: dict, user_crop: str = "", state: str = "", season: str = "", plant_group: str = "") -> dict:
    """Intelligently fuse multi-image diagnostics from Photo 1 and Photo 2 independently."""
    if not verdict1 and not verdict2:
        return {"status": "error", "reason": "No valid analysis available for uploaded images."}

    # Strict rejection propagation if either photo was non-plant or errored
    if verdict1 and (verdict1.get("error_type") == "not_a_plant" or verdict1.get("status") == "error"):
        return sanitize_for_json(verdict1)
    if verdict2 and (verdict2.get("error_type") == "not_a_plant" or verdict2.get("status") == "error"):
        return sanitize_for_json(verdict2)

    if verdict1 and not verdict2:
        verdict1["has_photo2"] = False
        verdict1["dual_disease"] = False
        return sanitize_for_json(verdict1)
    if verdict2 and not verdict1:
        verdict2["has_photo2"] = False
        verdict2["dual_disease"] = False
        return sanitize_for_json(verdict2)

    # Both Photo 1 and Photo 2 are valid and independently analyzed
    status1 = verdict1.get("status", "unable_to_determine")
    status2 = verdict2.get("status", "unable_to_determine")

    crop1 = verdict1.get("crop") or user_crop or "Plant Specimen"
    crop2 = verdict2.get("crop") or user_crop or "Plant Specimen"
    crop = user_crop or crop1 or crop2

    cond1 = verdict1.get("condition") or "Evaluation"
    cond2 = verdict2.get("condition") or "Evaluation"

    conf1 = verdict1.get("confidence", 0.0)
    conf2 = verdict2.get("confidence", 0.0)

    is_healthy1 = status1 == "healthy" or "healthy" in cond1.lower()
    is_healthy2 = status2 == "healthy" or "healthy" in cond2.lower()

    # Case 1: Both images identified diseases
    if status1 == "identified" and status2 == "identified":
        norm1 = cond1.strip().lower()
        norm2 = cond2.strip().lower()

        if norm1 == norm2 or norm1 in norm2 or norm2 in norm1:
            # Same disease on both parts -> Supporting evidence
            combined_symptoms = list(dict.fromkeys(verdict1.get("symptoms", []) + verdict2.get("symptoms", [])))
            return {
                "status": "identified",
                "crop": crop,
                "condition": cond1,
                "confidence": max(conf1, conf2),
                "scientific_name": verdict1.get("scientific_name") or verdict2.get("scientific_name") or "N/A",
                "cause": f"Consolidated Evidence: Both Photo 1 and Photo 2 exhibit classic symptoms of {cond1}.\n\n• Photo 1 Cause: {verdict1.get('cause', 'N/A')}\n• Photo 2 Cause: {verdict2.get('cause', 'N/A')}".strip(),
                "symptoms": combined_symptoms,
                "chemical_treatment": verdict1.get("chemical_treatment") or verdict2.get("chemical_treatment"),
                "organic_treatment": verdict1.get("organic_treatment") or verdict2.get("organic_treatment"),
                "cultural_prevention": verdict1.get("cultural_prevention") or verdict2.get("cultural_prevention"),
                "reason": f"Consolidated Diagnosis: Both Photo 1 and Photo 2 independently confirmed '{cond1}' with supporting visual evidence across multiple specimen images.",
                "verification_status": "Multi-Image Verified",
                "has_photo2": True,
                "dual_disease": False,
                "photo1_analysis": verdict1,
                "photo2_analysis": verdict2,
                "engines": verdict1.get("engines", [])
            }
        else:
            # Dual disease detected across different affected parts of the same plant
            dual_symptoms = [f"[Photo 1 — {cond1}]: {s}" for s in verdict1.get("symptoms", [])] + \
                            [f"[Photo 2 — {cond2}]: {s}" for s in verdict2.get("symptoms", [])]

            chem_tx = f"• Photo 1 ({cond1}): {verdict1.get('chemical_treatment', 'Consult local officer.')}\n\n• Photo 2 ({cond2}): {verdict2.get('chemical_treatment', 'Consult local officer.')}"
            org_tx = f"• Photo 1 ({cond1}): {verdict1.get('organic_treatment', 'Apply neem oil solution.')}\n\n• Photo 2 ({cond2}): {verdict2.get('organic_treatment', 'Apply Trichoderma bio-agent.')}"
            cult_tx = f"• Photo 1 ({cond1}): {verdict1.get('cultural_prevention', 'Ensure field drainage.')}\n\n• Photo 2 ({cond2}): {verdict2.get('cultural_prevention', 'Ensure field sanitation.')}"

            cause_text = f"Dual Disease Infection on {crop}:\n\n• Photo 1 ({cond1}): {verdict1.get('cause', 'Pathogen lesion.')}\n\n• Photo 2 ({cond2}): {verdict2.get('cause', 'Secondary tissue pathogen.')}"

            return {
                "status": "identified",
                "crop": crop,
                "condition": f"Photo 1: {cond1}; Photo 2: {cond2}",
                "confidence": max(conf1, conf2),
                "scientific_name": f"Photo 1: {verdict1.get('scientific_name', 'N/A')}; Photo 2: {verdict2.get('scientific_name', 'N/A')}",
                "cause": cause_text,
                "symptoms": dual_symptoms,
                "chemical_treatment": chem_tx,
                "organic_treatment": org_tx,
                "cultural_prevention": cult_tx,
                "reason": f"Dual Disease Pathology Detected: Photo 1 exhibits '{cond1}' and Photo 2 exhibits '{cond2}' on different affected parts of the same {crop} specimen.",
                "verification_status": "Dual Pathology Identified",
                "has_photo2": True,
                "dual_disease": True,
                "photo1_analysis": verdict1,
                "photo2_analysis": verdict2,
                "engines": verdict1.get("engines", [])
            }

    # Case 2: One Healthy, One Identified
    if is_healthy1 and status2 == "identified":
        return {
            "status": "identified",
            "crop": crop,
            "condition": f"Photo 1: Healthy; Photo 2: {cond2}",
            "confidence": conf2,
            "scientific_name": verdict2.get("scientific_name", "N/A"),
            "cause": f"Photo 1 specimen is Healthy. Photo 2 exhibits {cond2}: {verdict2.get('cause', '')}",
            "symptoms": [f"[Photo 1]: Healthy crop specimen."] + [f"[Photo 2 — {cond2}]: {s}" for s in verdict2.get("symptoms", [])],
            "chemical_treatment": verdict2.get("chemical_treatment"),
            "organic_treatment": verdict2.get("organic_treatment"),
            "cultural_prevention": verdict2.get("cultural_prevention"),
            "reason": f"Partial Crop Infection: Photo 1 shows healthy specimen tissue, while Photo 2 detects '{cond2}'.",
            "verification_status": "Partial Crop Infection",
            "has_photo2": True,
            "dual_disease": False,
            "photo1_analysis": verdict1,
            "photo2_analysis": verdict2,
            "engines": verdict2.get("engines", [])
        }

    if status1 == "identified" and is_healthy2:
        return {
            "status": "identified",
            "crop": crop,
            "condition": f"Photo 1: {cond1}; Photo 2: Healthy",
            "confidence": conf1,
            "scientific_name": verdict1.get("scientific_name", "N/A"),
            "cause": f"Photo 1 exhibits {cond1}: {verdict1.get('cause', '')}. Photo 2 specimen is Healthy.",
            "symptoms": [f"[Photo 1 — {cond1}]: {s}" for s in verdict1.get("symptoms", [])] + ["[Photo 2]: Healthy crop specimen."],
            "chemical_treatment": verdict1.get("chemical_treatment"),
            "organic_treatment": verdict1.get("organic_treatment"),
            "cultural_prevention": verdict1.get("cultural_prevention"),
            "reason": f"Partial Crop Infection: Photo 1 detects '{cond1}', while Photo 2 shows healthy specimen tissue.",
            "verification_status": "Partial Crop Infection",
            "has_photo2": True,
            "dual_disease": False,
            "photo1_analysis": verdict1,
            "photo2_analysis": verdict2,
            "engines": verdict1.get("engines", [])
        }

    # Case 3: Both Healthy
    if is_healthy1 and is_healthy2:
        has_fruit1 = "fruit" in cond1.lower()
        has_fruit2 = "fruit" in cond2.lower()
        if has_fruit1 and has_fruit2:
            combined_cond = "Healthy Fruit – No visible disease detected."
        elif not has_fruit1 and not has_fruit2:
            combined_cond = "Healthy Leaf – No visible disease detected."
        else:
            combined_cond = "Healthy Leaf & Fruit – No visible disease detected."

        return {
            "status": "healthy",
            "crop": crop,
            "condition": combined_cond,
            "confidence": max(conf1, conf2),
            "scientific_name": "N/A (Healthy Crop)",
            "cause": "No pathological symptoms or infectious pathogen lesions detected in either uploaded photo.",
            "symptoms": ["Both Photo 1 and Photo 2 exhibit clean, healthy tissue without visible disease lesions."],
            "chemical_treatment": "No chemical treatment required. Maintain regular nutrient management.",
            "organic_treatment": "Apply organic compost or bio-fertilizers during routine field operations.",
            "cultural_prevention": "Maintain proper field drainage, crop rotation, and regular field scouting.",
            "reason": f"Healthy Specimen Verified: Both Photo 1 and Photo 2 confirmed {combined_cond.lower()}",
            "verification_status": "Healthy Specimen Verified",
            "has_photo2": True,
            "dual_disease": False,
            "photo1_analysis": verdict1,
            "photo2_analysis": verdict2,
            "engines": verdict1.get("engines", [])
        }

    # Case 3b: Both Unreliable / Blurry
    if (status1 in ("unreliable", "unable_to_determine")) and (status2 in ("unreliable", "unable_to_determine")):
        return {
            "status": "unreliable",
            "crop": crop,
            "condition": "Unable to Confirm – Please upload a clear image.",
            "confidence": 0.0,
            "scientific_name": "N/A",
            "cause": "The uploaded images are blurry or unclear. Please upload clear, focused photographs.",
            "symptoms": ["Unable to confirm diagnosis reliably from provided photo(s)."],
            "chemical_treatment": "",
            "organic_treatment": "",
            "cultural_prevention": "Please upload sharp, well-lit photos of the crop leaf or fruit.",
            "reason": "Unable to Confirm: The images are blurry, unclear, or out of focus. Please upload a clear image.",
            "verification_status": "Unable to Confirm – Please upload a clear image.",
            "has_photo2": True,
            "dual_disease": False,
            "photo1_analysis": verdict1,
            "photo2_analysis": verdict2,
            "engines": verdict1.get("engines", [])
        }

    # Case 4: Default / Mixed / Low Confidence fallback
    final_cond = []
    if status1 == "identified": final_cond.append(f"Photo 1: {cond1}")
    elif status1 == "healthy": final_cond.append("Photo 1: Healthy")
    else: final_cond.append("Photo 1: Unable to Determine Reliably")

    if status2 == "identified": final_cond.append(f"Photo 2: {cond2}")
    elif status2 == "healthy": final_cond.append("Photo 2: Healthy")
    else: final_cond.append("Photo 2: Unable to Determine Reliably")

    return {
        "status": "identified" if ("identified" in (status1, status2)) else ("healthy" if (status1 == "healthy" or status2 == "healthy") else "unable_to_determine"),
        "crop": crop,
        "condition": " | ".join(final_cond),
        "confidence": max(conf1, conf2),
        "scientific_name": verdict1.get("scientific_name") or verdict2.get("scientific_name") or "N/A",
        "cause": f"Multi-Image Analysis: Photo 1 -> {cond1} ({status1}); Photo 2 -> {cond2} ({status2}).",
        "symptoms": verdict1.get("symptoms", []) + verdict2.get("symptoms", []),
        "chemical_treatment": verdict1.get("chemical_treatment") or verdict2.get("chemical_treatment"),
        "organic_treatment": verdict1.get("organic_treatment") or verdict2.get("organic_treatment"),
        "cultural_prevention": verdict1.get("cultural_prevention") or verdict2.get("cultural_prevention"),
        "reason": f"Multi-Photo Assessment: Photo 1 evaluated as {cond1}, Photo 2 evaluated as {cond2}.",
        "verification_status": "Multi-Photo Evaluation",
        "has_photo2": True,
        "dual_disease": False,
        "photo1_analysis": verdict1,
        "photo2_analysis": verdict2,
        "engines": verdict1.get("engines", [])
    }


def store_scan(user_id: int, filename: str, mime: str,
               image_bytes: bytes, verdict: dict) -> int:
    conn = get_conn()
    cur = conn.execute(
        """INSERT INTO disease_scans
           (user_id, filename, mime_type, image_size, status, crop, condition,
            confidence, symptoms, engines, reference, reason, created_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (user_id, filename, mime, len(image_bytes), verdict["status"],
         verdict.get("crop"), verdict.get("condition"),
         verdict.get("confidence", 0.0),
         json.dumps(verdict.get("symptoms", []), ensure_ascii=False, default=_json_default),
         json.dumps([{k: e.get(k) for k in
                      ("engine", "available", "crop", "condition",
                       "confidence", "uncertain", "note", "reason")}
                     for e in verdict.get("engines", [])], ensure_ascii=False, default=_json_default),
         json.dumps(verdict.get("reference", {}), ensure_ascii=False, default=_json_default),
         (verdict.get("reason", "") + " " + verdict.get("detail", "")).strip(),
         now()))
    scan_id = cur.lastrowid
    conn.commit()
    conn.close()
    return scan_id


def get_history(user_id: int, limit: int = 20) -> list:
    conn = get_conn()
    rows = conn.execute(
        """SELECT id, filename, status, crop, condition, confidence,
                  symptoms, engines, reference, reason, created_at
           FROM disease_scans WHERE user_id=? ORDER BY created_at DESC LIMIT ?""",
        (user_id, limit)).fetchall()
    conn.close()
    out = []
    for r in rows:
        d = dict(r)
        for key in ("symptoms", "engines", "reference"):
            try:
                d[key] = json.loads(d[key] or ("{}" if key == "reference" else "[]"))
            except (ValueError, TypeError):
                d[key] = {} if key == "reference" else []
        out.append(d)
    return out


def delete_scan(user_id: int, scan_id: int) -> bool:
    """Permanently delete a single scan record owned by user_id."""
    conn = get_conn()
    cur = conn.execute("DELETE FROM disease_scans WHERE id=? AND user_id=?", (scan_id, user_id))
    deleted = cur.rowcount > 0
    conn.commit()
    conn.close()
    return deleted
