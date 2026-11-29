import re

# 1. Update vision_gemini.py
with open("backend/disease/vision_gemini.py", "r", encoding="utf-8") as f:
    vg = f.read()

vg = re.sub(
    r'_TIMEOUT = \d+',
    '_TIMEOUT = (4, 12)',
    vg
)
vg = re.sub(
    r'candidates = \[config\.GEMINI_MODEL, "gemini-3\.5-flash", "gemini-3\.6-flash", "gemini-2\.5-flash-lite"\]',
    'candidates = [config.GEMINI_MODEL, "gemini-1.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"]',
    vg
)
vg = re.sub(
    r'except requests\.RequestException as exc:\s+last_err = f"Gemini request failed: \{exc\}"',
    '''except requests.RequestException as exc:
            last_err = f"Gemini request failed: {exc}"
            if isinstance(exc, (requests.exceptions.ProxyError, requests.exceptions.ConnectionError, requests.exceptions.ConnectTimeout)):
                break''',
    vg
)

with open("backend/disease/vision_gemini.py", "w", encoding="utf-8") as f:
    f.write(vg)
print("Updated vision_gemini.py")

# 2. Update vision_openai.py
with open("backend/disease/vision_openai.py", "r", encoding="utf-8") as f:
    vo = f.read()

vo = re.sub(
    r'_TIMEOUT = \d+',
    '_TIMEOUT = (4, 12)',
    vo
)

with open("backend/disease/vision_openai.py", "w", encoding="utf-8") as f:
    f.write(vo)
print("Updated vision_openai.py")

# 3. Update backend/disease/pipeline.py to enrich treatments from reference if Gemini/OpenAI are absent
with open("backend/disease/pipeline.py", "r", encoding="utf-8") as f:
    pl = f.read()

target_ref = """    reference = {}
    if verdict["status"] in ("identified", "healthy") and model_out:
        reference = load_reference(model_out.get("label", ""))
    verdict["reference"] = reference
    return verdict"""

replacement_ref = """    reference = {}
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
    return verdict"""

if target_ref in pl:
    pl = pl.replace(target_ref, replacement_ref)
    with open("backend/disease/pipeline.py", "w", encoding="utf-8") as f:
        f.write(pl)
    print("Updated pipeline.py with reference enrichment")
else:
    print("Target for pipeline.py not found directly, checking normalized")
    pl_norm = pl.replace("\r\n", "\n")
    target_norm = target_ref.replace("\r\n", "\n")
    repl_norm = replacement_ref.replace("\r\n", "\n")
    if target_norm in pl_norm:
        pl_norm = pl_norm.replace(target_norm, repl_norm)
        with open("backend/disease/pipeline.py", "w", encoding="utf-8") as f:
            f.write(pl_norm)
        print("Updated pipeline.py normalized")
