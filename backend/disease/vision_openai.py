"""
Smart Agriculture - OpenAI vision analysis (REST, no extra SDK)
================================================================
Sends the FARMER'S ACTUAL uploaded image plus a strict instruction to the
configured OpenAI vision model, and parses a JSON assessment:
  {crop, condition, healthy, confidence, symptoms[], uncertain, note}

Raw text is ALWAYS preserved ('raw') so the fusion layer can detect
disagreement. The API key stays in backend/.env and is never exposed.
If the key is absent or the call fails, analyze() returns
{'available': False, 'reason': ...} - never a fabricated assessment.
Includes a fast circuit breaker to protect real-time pipeline latency.
"""
import base64
import json
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config

ENDPOINT = "https://api.openai.com/v1/chat/completions"
_TIMEOUT = (3.0, 4.0)
_circuit_broken_until = 0.0
_circuit_broken_reason = ""

_SCHEMA = (
    "You are an expert agricultural plant pathologist. "
    "CRITICAL RULE 1 - STRICT BOTANICAL VERIFICATION: "
    "First inspect if this photograph is genuinely a real living agricultural crop, plant leaf, stem, or vegetable/fruit produce. "
    "If the image is a HUMAN (person, face, skin, arm, hand, body part, skeleton, internal organs), "
    "a HUMAN ANATOMY DIAGRAM, medical sketch, textbook drawing, line drawing, cartoon, an ANIMAL (dog, cat, cow, bird, pet), "
    "a screenshot, document, or non-plant object, you MUST IMMEDIATELY return ONLY this JSON: "
    '{\"not_a_plant\": true, \"crop\": \"Non-Plant Specimen\", \"condition\": \"Rejected - Not a Plant\", \"scientific_name\": \"N/A\", '
    '\"healthy\": false, \"confidence\": 0.0, \"symptoms\": [\"Non-plant image detected (human, animal, anatomy diagram, or non-botanical object).\"], '
    '\"cause\": \"The uploaded photograph is not a crop or plant specimen.\", \"chemical_treatment\": \"\", \"organic_treatment\": \"\", '
    '\"cultural_prevention\": \"\", \"uncertain\": true, \"note\": \"Image rejected: Non-plant subject detected.\"}. '
    "NEVER diagnose any plant disease or identify any plant if the photo shows a human, anatomy diagram, animal, or non-plant object, "
    "even if the farmer suggested a crop name.\n\n"
    "STEP 2: Only if this is genuinely a real plant/crop specimen, reply with ONLY one valid JSON object, no markdown code blocks, using exactly these keys:\n"
    '{ \"not_a_plant\": false,'
    ' \"crop\": \"<crop or plant name>\",'
    ' \"condition\": \"<disease name or healthy>\",'
    ' \"scientific_name\": \"<botanical or pathogen scientific name>\",'
    ' \"healthy\": false,'
    ' \"confidence\": 0.95,'
    ' \"symptoms\": [\"<visible symptom 1>\", \"<visible symptom 2>\"],'
    ' \"cause\": \"<why this disease occurred, root reason, pathogen, environmental triggers>\",'
    ' \"chemical_treatment\": \"<recommended chemical fungicides/bactericides, dosage, spray timing>\",'
    ' \"organic_treatment\": \"<organic, bio-control, neem oil or bio-agent remedies>\",'
    ' \"cultural_prevention\": \"<crop rotation, irrigation, soil care & sanitation advice>\",'
    ' \"uncertain\": false,'
    ' \"note\": \"<one clear summary sentence of your diagnostic verdict>\" }'
)


def analyze(image_bytes: bytes, mime: str, user_crop: str = "") -> dict:
    global _circuit_broken_until, _circuit_broken_reason
    if not config.OPENAI_API_KEY:
        return {"engine": "openai", "available": False,
                "reason": "OpenAI API key is not configured in backend/.env."}

    # Real-time latency guard: circuit breaker avoids sequential timeouts
    if time.time() < _circuit_broken_until:
        return {"engine": "openai", "available": False,
                "reason": _circuit_broken_reason or "OpenAI API throttled/quota-exhausted (circuit-broken for speed)."}

    data_url = (f"data:{mime or 'image/jpeg'};base64,"
                + base64.b64encode(image_bytes).decode("ascii"))
    headers = {"Authorization": f"Bearer {config.OPENAI_API_KEY}",
               "Content-Type": "application/json"}
    body = {
        "model": config.OPENAI_MODEL,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text",
                 "text": (f"The user selected crop hint: '{user_crop}' (REMEMBER: If the image is a human, anatomy diagram, animal, or non-plant, you must strictly reject it with not_a_plant=true and confidence 0, ignoring this crop hint).\n" if user_crop else "") + "You are an expert plant pathologist. Analyze this crop/leaf photograph carefully. " + _SCHEMA},
                {"type": "image_url",
                 "image_url": {"url": data_url, "detail": "auto"}},
                {"type": "text",
                 "text": "Do not guess when the photo is unclear or not a "
                         "plant. If you cannot tell, say so with uncertain=true."},
            ],
        }],
        "max_tokens": 600,
        "temperature": 0.1,
    }
    try:
        r = requests.post(ENDPOINT, headers=headers, json=body, timeout=_TIMEOUT)
    except requests.RequestException as exc:
        if isinstance(exc, (requests.exceptions.ProxyError, requests.exceptions.ConnectionError, requests.exceptions.ConnectTimeout)):
            _circuit_broken_until = time.time() + 120.0
            _circuit_broken_reason = f"OpenAI connection error: {exc}"
        return {"engine": "openai", "available": False,
                "reason": f"OpenAI request failed: {exc}"}
    if r.status_code != 200:
        detail = ""
        try:
            err = r.json().get("error", {})
            detail = err.get("message", "") if isinstance(err, dict) else str(err)
        except ValueError:
            detail = r.text[:200]
        err_msg = f"OpenAI HTTP {r.status_code}: {detail}".strip()
        if r.status_code in (429, 401, 403):
            _circuit_broken_until = time.time() + 180.0
            _circuit_broken_reason = err_msg
        return {"engine": "openai", "available": False, "reason": err_msg}
    try:
        content = r.json()["choices"][0]["message"]["content"] or ""
    except (KeyError, IndexError, TypeError):
        return {"engine": "openai", "available": False,
                "reason": "OpenAI returned an empty response."}
    raw = content.strip()
    if raw.startswith("```"):
        raw = raw.strip("`").strip()
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
    try:
        parsed = json.loads(raw)
    except (ValueError, TypeError):
        return {"engine": "openai", "available": False,
                "reason": "OpenAI response was not valid JSON.", "raw": raw[:2000]}

    not_plant = bool(parsed.get("not_a_plant"))
    try:
        conf = float(parsed.get("confidence") or 0.0)
    except (TypeError, ValueError):
        conf = 0.0
    conf = max(0.0, min(1.0, conf))
    symptoms = parsed.get("symptoms") or []
    if not isinstance(symptoms, list):
        symptoms = [str(symptoms)]
    return {
        "engine": "openai", "available": True,
        "model": config.OPENAI_MODEL,
        "not_a_plant": not_plant,
        "crop": (parsed.get("crop") or None),
        "condition": (parsed.get("condition") or None),
        "scientific_name": (parsed.get("scientific_name") or "N/A"),
        "healthy": parsed.get("healthy"),
        "confidence": round(conf, 4),
        "symptoms": [str(s) for s in symptoms][:8],
        "cause": str(parsed.get("cause") or ""),
        "chemical_treatment": str(parsed.get("chemical_treatment") or ""),
        "organic_treatment": str(parsed.get("organic_treatment") or ""),
        "cultural_prevention": str(parsed.get("cultural_prevention") or ""),
        "uncertain": bool(parsed.get("uncertain", True)),
        "note": str(parsed.get("note") or "")[:500],
        "raw": raw[:4000],
    }
