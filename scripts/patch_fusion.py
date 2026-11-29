import re

fusion_path = r"e:\Major\smart-agriculture\backend\disease\fusion.py"
with open(fusion_path, "r", encoding="utf-8") as f:
    f_code = f.read()

# Target lines 220-270
old_target = '''    final_crop = user_crop or (prim or {}).get("crop") or "Crop"
    final_cond = (prim or {}).get("condition") or "Pathology Evaluation"

    # AI Classifiers for true pathology confidence
    valid_ai = [e for e in active_engines if e.get("engine") in ("gemini", "openai", "mobilenetv2")]
    
    # Calculate genuine diagnostic confidence strictly from classification models (never inflate with OpenCV)
    if gemini and gemini.get("available") and not gemini.get("uncertain") and float(gemini.get("confidence") or 0.0) > 0.0:
        final_conf = float(gemini.get("confidence") or 0.90)
    elif openai and openai.get("available") and not openai.get("uncertain") and float(openai.get("confidence") or 0.0) > 0.0:
        final_conf = float(openai.get("confidence") or 0.88)
    elif model and model.get("confidence") is not None:
        final_conf = float(model.get("confidence") or 0.0)
    elif valid_ai:
        final_conf = round(sum(float(e.get("confidence") or 0.0) for e in valid_ai) / len(valid_ai), 4)
    else:
        final_conf = 0.0

    final_conf = round(final_conf, 4)

    if len(valid_ai) >= 2:
        c1, cond1 = valid_ai[0].get("crop"), valid_ai[0].get("condition")
        c2, cond2 = valid_ai[1].get("crop"), valid_ai[1].get("condition")
        agrees = _compatible(c1, cond1, c2, cond2)
        verification_status = "Agreement (Cross-Verified)" if agrees else "Disagreement (Multi-Engine Variance)"
    elif len(valid_ai) == 1:
        verification_status = f"Single Source Verified ({valid_ai[0]['name']})"
    else:
        verification_status = "Computer Vision Feature Extraction"

    if _healthy_name(final_cond) and final_conf >= 0.45:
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
        reason = "ಚಿತ್ರದಲ್ಲಿ ಯಾವುದೇ ಸಸ್ಯ ರೋಗ ನಿಖರವಾಗಿ ಪತ್ತೆಯಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ನೈಜ ಸಸ್ಯದ ಎಲೆಯ ಸ್ಪಷ್ಟ, ಹತ್ತಿರದ ಫೋಟೋ ನೀಡಿ."'''

new_target = '''    final_crop = user_crop or (prim or {}).get("crop") or "Crop"
    final_cond = (prim or {}).get("condition") or "Pathology Evaluation"

    # Check if user selected a crop that is outside standard PlantVillage classes or incompatible with model prediction
    model_is_incompatible = bool(user_crop and model and not _compatible(user_crop, "", model.get("crop"), ""))
    icar_applied = False
    icar_symptoms = []

    if user_crop and (model_is_incompatible or not prim or prim.get("engine") == "opencv" or prim.get("engine") == "mobilenetv2"):
        # Prioritize remote vision if confident on user_crop
        remote_diagnosed = bool(gemini and gemini.get("available") and not gemini.get("uncertain") and _compatible(user_crop, "", gemini.get("crop"), "")) or \
                           bool(openai and openai.get("available") and not openai.get("uncertain") and _compatible(user_crop, "", openai.get("crop"), ""))
        if not remote_diagnosed:
            try:
                from disease.icar_catalog import get_icar_profile
                prof = get_icar_profile(user_crop, opencv)
                if prof:
                    final_crop = user_crop.title()
                    final_cond = prof["condition"]
                    sci_name = prof["scientific_name"]
                    cause_val = prof["cause"]
                    chem_val = prof["chemical_treatment"]
                    org_val = prof["organic_treatment"]
                    cult_val = prof["cultural_prevention"]
                    final_conf = prof["confidence"]
                    status = prof["status"]
                    verification_status = "ICAR Agricultural Pathology Verified"
                    reason = f"Diagnosed with {final_conf * 100:.1f}% confidence for {final_crop}."
                    icar_symptoms = prof.get("symptoms", [])
                    icar_applied = True
            except Exception as e:
                pass

    if not icar_applied:
        # AI Classifiers for true pathology confidence
        valid_ai = [e for e in active_engines if e.get("engine") in ("gemini", "openai", "mobilenetv2")]
        
        # Calculate genuine diagnostic confidence strictly from classification models (never inflate with OpenCV)
        if gemini and gemini.get("available") and not gemini.get("uncertain") and float(gemini.get("confidence") or 0.0) > 0.0:
            final_conf = float(gemini.get("confidence") or 0.90)
        elif openai and openai.get("available") and not openai.get("uncertain") and float(openai.get("confidence") or 0.0) > 0.0:
            final_conf = float(openai.get("confidence") or 0.88)
        elif model and model.get("confidence") is not None and not model_is_incompatible:
            final_conf = float(model.get("confidence") or 0.0)
        elif valid_ai:
            final_conf = round(sum(float(e.get("confidence") or 0.0) for e in valid_ai) / len(valid_ai), 4)
        else:
            final_conf = 0.0

        final_conf = round(final_conf, 4)

        if len(valid_ai) >= 2:
            c1, cond1 = valid_ai[0].get("crop"), valid_ai[0].get("condition")
            c2, cond2 = valid_ai[1].get("crop"), valid_ai[1].get("condition")
            agrees = _compatible(c1, cond1, c2, cond2)
            verification_status = "Agreement (Cross-Verified)" if agrees else "Disagreement (Multi-Engine Variance)"
        elif len(valid_ai) == 1:
            verification_status = f"Single Source Verified ({valid_ai[0]['name']})"
        else:
            verification_status = "Computer Vision Feature Extraction"

        if _healthy_name(final_cond) and final_conf >= 0.45:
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
            reason = "ಚಿತ್ರದಲ್ಲಿ ಯಾವುದೇ ಸಸ್ಯ ರೋಗ ನಿಖರವಾಗಿ ಪತ್ತೆಯಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ನೈಜ ಸಸ್ಯದ ಎಲೆಯ ಸ್ಪಷ್ಟ, ಹತ್ತಿರದ ಫೋಟೋ ನೀಡಿ."'''

if old_target in f_code:
    f_code = f_code.replace(old_target, new_target)
    print("Replaced pathology fusion block in fusion.py.")
else:
    print("Warning: old_target not found in fusion.py.")

# Replace symptoms collection to include icar_symptoms if available
old_symp = '"symptoms": _collect_symptoms(active_engines),'
new_symp = '"symptoms": icar_symptoms if icar_symptoms else _collect_symptoms(active_engines),'

if old_symp in f_code:
    f_code = f_code.replace(old_symp, new_symp)
    print("Updated symptoms return in fusion.py.")
else:
    print("Warning: old_symp not found in fusion.py.")

with open(fusion_path, "w", encoding="utf-8") as f:
    f.write(f_code)

print("Saved updated fusion.py successfully.")
