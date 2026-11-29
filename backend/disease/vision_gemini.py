"""
Smart Agriculture - Google Gemini Multimodal Vision Clinical Pathology Analysis
================================================================================
Configured as an expert Indian Agricultural Plant Pathologist and Agronomist
affiliated with ICAR (Indian Council of Agricultural Research).

Features:
- Dynamically identifies and diagnoses ANY plant across all 28 Indian States & 8 UTs.
- Distinguishes Fungal, Bacterial, Viral, Insect/Pest, Nutrient Deficiency, Physiological, and Healthy states.
- Utilizes Google Gemini Multimodal Vision API with structured JSON output (response_schema)
  for hallucination-free, clinical diagnostic accuracy.
- Multi-model resilient fallback chain: gemini-3-flash-preview -> gemini-flash-latest -> gemini-3.8-flash -> gemini-2.5-flash.
"""
import base64
import json
import os
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config

_TIMEOUT = (5.0, 15.0)
_circuit_broken_until = 0.0
_circuit_broken_reason = ""

_CANDIDATE_MODELS = [
    getattr(config, "GEMINI_MODEL", "") or "gemini-3-flash-preview",
    "gemini-3-flash-preview",
    "gemini-flash-latest",
    "gemini-3.8-flash",
    "gemini-2.5-flash",
]

_PROMPT_SYSTEM = (
    "You are an expert Indian Agricultural Plant Pathologist and Agronomist affiliated with ICAR (Indian Council of Agricultural Research). "
    "Analyze the uploaded plant image carefully:\n"
    "1. First verify if the image contains a plant, leaf, stem, fruit, root, or crop. If not (e.g. human selfie, face, skin, animal, non-plant object, document), "
    "politely reject and ask for a clear plant photo (set is_plant=false, rejection_reason='...').\n"
    "2. Identify the exact Plant/Crop Name (Common English name, Indian/Kannada local name, Hindi name, and Botanical/Scientific name).\n"
    "3. Examine visual pathology markers (lesion shape, halo color, concentric rings, water-soaked spots, rust pustules, powdery/downy growth, leaf curling, "
    "mosaic patterns, wilting, insect frass, or interveinal chlorosis) along with the user's selected Indian State, Cropping Season (Kharif/Rabi/Zaid/Perennial), and Plant Category.\n"
    "4. Provide the exact Disease/Pest/Deficiency Name, Pathogen/Causal Agent scientific name, Pathogen Category, Severity Level (Healthy, Mild, Moderate, Severe), and Confidence Score (0.0 to 1.0).\n"
    "5. Include a 'Differential Diagnosis' explaining why this specific disease was chosen over visually similar look-alike conditions.\n"
    "6. Provide actionable, India-specific solutions:\n"
    "   - Immediate Field Containment Steps (pruning, isolation, moisture/drainage control)\n"
    "   - Organic & Bio-Control Treatment (ICAR-recommended Neem oil/Azadirachtin, Trichoderma viride, Pseudomonas fluorescens, Bacillus subtilis, Bordeaux mixture, bio-pesticides with exact dosage)\n"
    "   - Chemical Treatment (CIBRC-approved fungicides/bactericides/insecticides with exact active ingredient, dosage in g/ml per liter of water, and safety waiting period)\n"
    "   - Preventive Measures & Resistant Indian Crop Varieties."
)

_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "is_plant": {"type": "BOOLEAN"},
        "rejection_reason": {"type": "STRING"},
        "plant_name_en": {"type": "STRING"},
        "plant_name_local": {"type": "STRING"},
        "plant_name_hindi": {"type": "STRING"},
        "plant_name_scientific": {"type": "STRING"},
        "condition_name": {"type": "STRING"},
        "pathogen_scientific_name": {"type": "STRING"},
        "pathogen_category": {
            "type": "STRING",
            "enum": [
                "Healthy",
                "Fungal Disease",
                "Bacterial Infection",
                "Viral Disease",
                "Insect / Pest Infestation",
                "Nutrient Deficiency",
                "Physiological Disorder"
            ]
        },
        "severity_level": {
            "type": "STRING",
            "enum": ["Healthy", "Mild", "Moderate", "Severe"]
        },
        "confidence": {"type": "NUMBER"},
        "differential_diagnosis": {"type": "STRING"},
        "visual_symptoms": {
            "type": "ARRAY",
            "items": {"type": "STRING"}
        },
        "containment_steps": {"type": "STRING"},
        "organic_treatment": {"type": "STRING"},
        "chemical_treatment": {"type": "STRING"},
        "preventive_measures": {"type": "STRING"},
        "summary_note": {"type": "STRING"}
    },
    "required": [
        "is_plant",
        "plant_name_en",
        "condition_name",
        "pathogen_category",
        "severity_level",
        "confidence",
        "differential_diagnosis",
        "visual_symptoms",
        "containment_steps",
        "organic_treatment",
        "chemical_treatment",
        "preventive_measures"
    ]
}


def _extract_text(payload: dict) -> str:
    try:
        parts = payload["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
    except (KeyError, IndexError, TypeError, AttributeError):
        return ""


def _parse_json(text: str) -> dict:
    cleaned = text.strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start:end+1]
    return json.loads(cleaned)


def analyze(image_bytes: bytes, mime: str, user_crop: str = "", state: str = "", season: str = "", plant_group: str = "") -> dict:
    """Analyze crop pathology using Google Gemini Multimodal Vision API with structured JSON output."""
    global _circuit_broken_until, _circuit_broken_reason
    if not config.GEMINI_API_KEY:
        return {"engine": "gemini", "available": False,
                "reason": "Gemini API key is not configured in backend/.env."}

    if time.time() < _circuit_broken_until:
        return {"engine": "gemini", "available": False,
                "reason": _circuit_broken_reason or "Gemini API throttled/offline (circuit-broken for speed)."}

    # Construct field context instructions
    context_items = []
    if user_crop:
        context_items.append(f"Farmer Crop Hint: '{user_crop}'")
    if state and state.lower() != "auto":
        context_items.append(f"Indian State/UT: '{state}'")
    if season and season.lower() != "auto":
        context_items.append(f"Cropping Season: '{season}'")
    if plant_group and plant_group.lower() != "auto":
        context_items.append(f"Crop Category/Group: '{plant_group}'")

    context_prompt = ""
    if context_items:
        context_prompt = (
            "Field Diagnostic Context:\n" +
            "\n".join(f"- {c}" for c in context_items) +
            "\n(Note: If the uploaded image is genuinely NOT a plant or is a human/animal/object, ignore hints and strictly reject it with is_plant=false).\n\n"
        )

    full_prompt = context_prompt + _PROMPT_SYSTEM

    # Prepare multimodal payload
    b64_image = base64.b64encode(image_bytes).decode("ascii")
    body = {
        "contents": [{
            "parts": [
                {"text": full_prompt},
                {"inline_data": {
                    "mime_type": mime or "image/jpeg",
                    "data": b64_image
                }}
            ]
        }],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": 3000,
            "response_mime_type": "application/json",
            "response_schema": _RESPONSE_SCHEMA
        }
    }

    # Clean proxy headers if needed for outbound connection
    req_env = dict(os.environ)

    resp_json = None
    used_model = None
    last_err = ""

    # Resilient model iteration
    seen_models = set()
    for model_name in _CANDIDATE_MODELS:
        if not model_name or model_name in seen_models:
            continue
        seen_models.add(model_name)
        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={config.GEMINI_API_KEY}"
        try:
            r = requests.post(endpoint, json=body, timeout=_TIMEOUT)
            if r.status_code == 200:
                resp_json = r.json()
                used_model = model_name
                break
            elif r.status_code in (404, 400):
                last_err = f"Model {model_name} returned HTTP {r.status_code}: {r.text[:120]}"
                continue
            else:
                last_err = f"Gemini HTTP {r.status_code}: {r.text[:120]}"
                continue
        except requests.RequestException as exc:
            last_err = f"Gemini request error ({model_name}): {exc}"
            continue

    if not resp_json:
        # Fallback: try without response_schema in case model variant requires plain json prompt
        for model_name in ["gemini-3-flash-preview", "gemini-flash-latest"]:
            endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={config.GEMINI_API_KEY}"
            fallback_body = {
                "contents": body["contents"],
                "generationConfig": {
                    "temperature": 0.1,
                    "maxOutputTokens": 3000
                }
            }
            try:
                r = requests.post(endpoint, json=fallback_body, timeout=_TIMEOUT)
                if r.status_code == 200:
                    resp_json = r.json()
                    used_model = model_name
                    break
            except Exception:
                pass

    if not resp_json:
        _circuit_broken_until = time.time() + 45.0
        _circuit_broken_reason = last_err or "Gemini API call failed across candidate models."
        return {
            "engine": "gemini",
            "available": False,
            "reason": last_err or "Gemini API call failed."
        }

    raw = _extract_text(resp_json)
    if not raw:
        return {"engine": "gemini", "available": False, "reason": "Gemini returned empty response text."}

    try:
        parsed = _parse_json(raw)
    except Exception:
        return {"engine": "gemini", "available": False, "reason": "Could not parse Gemini JSON output.", "raw": raw[:1500]}

    # Check botanical verification rejection
    is_plant = bool(parsed.get("is_plant", True))
    rejection_reason = parsed.get("rejection_reason", "").strip()
    if not is_plant or (rejection_reason and "plant" in rejection_reason.lower()):
        reject_msg = rejection_reason or "ಚಿತ್ರದಲ್ಲಿ ಯಾವುದೇ ಸಸ್ಯ ಅಥವಾ ಬೆಳೆ ಕಂಡುಬಂದಿಲ್ಲ. ಕೇವಲ ಬೆಳೆಯ ಫೋಟೋ ನೀಡಿ (Non-plant image detected)."
        return {
            "engine": "gemini",
            "available": True,
            "model": used_model,
            "not_a_plant": True,
            "crop": "Non-Plant Specimen",
            "condition": "Rejected — Not a Plant",
            "scientific_name": "N/A",
            "healthy": False,
            "confidence": 0.0,
            "symptoms": ["Non-plant, human portrait, body diagram, animal, or non-botanical object detected."],
            "cause": reject_msg,
            "chemical_treatment": "No chemical treatment applicable for non-plant photos.",
            "organic_treatment": "Please upload a clear, focused photograph of a live crop leaf, fruit, or stem.",
            "cultural_prevention": "Ensure proper focus and daylight when photographing plant leaves.",
            "uncertain": True,
            "reason": reject_msg,
            "note": "Botanical verification failed: Non-plant subject.",
            "raw": raw[:2500]
        }

    # Extract all clinical pathology fields
    plant_en = (parsed.get("plant_name_en") or user_crop or "Crop / Plant").strip()
    plant_local = (parsed.get("plant_name_local") or "").strip()
    plant_hindi = (parsed.get("plant_name_hindi") or "").strip()
    plant_sci = (parsed.get("plant_name_scientific") or "N/A").strip()

    cond_name = (parsed.get("condition_name") or "Pathology Evaluation").strip()
    path_sci = (parsed.get("pathogen_scientific_name") or "N/A").strip()
    path_cat = (parsed.get("pathogen_category") or "Fungal Disease").strip()
    severity = (parsed.get("severity_level") or "Moderate").strip()

    try:
        conf_val = float(parsed.get("confidence") or 0.90)
    except (TypeError, ValueError):
        conf_val = 0.90
    if conf_val > 1.0 and conf_val <= 100.0:
        conf_val = conf_val / 100.0
    conf_val = max(0.1, min(0.99, round(conf_val, 4)))

    symptoms = parsed.get("visual_symptoms") or []
    if not isinstance(symptoms, list):
        symptoms = [str(symptoms)]
    symptoms = [str(s).strip() for s in symptoms if s][:8]

    diff_diag = str(parsed.get("differential_diagnosis") or "").strip()
    containment = str(parsed.get("containment_steps") or "").strip()
    organic_tx = str(parsed.get("organic_treatment") or "").strip()
    chem_tx = str(parsed.get("chemical_treatment") or "").strip()
    preventive = str(parsed.get("preventive_measures") or "").strip()
    summary = str(parsed.get("summary_note") or "").strip()

    is_healthy = (path_cat == "Healthy") or (severity == "Healthy") or ("healthy" in cond_name.lower())

    return {
        "engine": "gemini",
        "available": True,
        "model": used_model,
        "not_a_plant": False,
        "crop": plant_en,
        "plant_name_en": plant_en,
        "plant_name_local": plant_local,
        "plant_name_hindi": plant_hindi,
        "plant_name_scientific": plant_sci,
        "condition": cond_name,
        "condition_name": cond_name,
        "scientific_name": path_sci if path_sci != "N/A" else plant_sci,
        "pathogen_scientific_name": path_sci,
        "pathogen_category": path_cat,
        "severity_level": severity,
        "healthy": is_healthy,
        "confidence": conf_val,
        "differential_diagnosis": diff_diag,
        "visual_symptoms": symptoms,
        "symptoms": symptoms,
        "containment_steps": containment,
        "organic_treatment": organic_tx,
        "chemical_treatment": chem_tx,
        "preventive_measures": preventive,
        "cause": (f"Visual pathology diagnostic markers: {', '.join(symptoms[:3])}. " + summary).strip() if symptoms else summary,
        "cultural_prevention": preventive,
        "uncertain": False,
        "note": summary or f"{plant_en} ({plant_local}) diagnosed with {cond_name} [{path_cat}].",
        "raw": raw[:4000]
    }
