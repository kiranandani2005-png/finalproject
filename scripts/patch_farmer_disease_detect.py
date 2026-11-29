with open("backend/app.py", "r", encoding="utf-8") as f:
    text = f.read()

target = """@app.route("/api/farmer/disease/detect", methods=["POST"])
@role_required("farmer", "officer", "admin")
def farmer_disease_detect(user):
    \"\"\"Multi-photo crop pathology analysis using 4 engines:
    MobileNetV2, OpenCV, Google Gemini, OpenAI.\"\"\"
    file1 = (request.files or {}).get("image") or (request.files or {}).get("image1")
    file2 = (request.files or {}).get("image2")
    user_crop = (request.form.get("crop_name") or "").strip()

    if not file1 and not file2:
        return jsonify({"status": "error", "reason": "No photo provided. Upload at least 1 photo."}), 400

    verdict1, verdict2 = None, None
    payload_primary = None
    file_primary = None

    if file1 and getattr(file1, "filename", ""):
        ok1, payload1 = disease_pipeline.validate_upload(file1)
        if ok1:
            verdict1 = disease_pipeline.run_detection(
                user["id"], file1.filename or "plant_photo_1.jpg", payload1["bytes"], payload1["mime"], user_crop=user_crop)
            verdict1["photo_label"] = "Photo 1 (Primary)"
            file_primary = file1
            payload_primary = payload1

    if file2 and getattr(file2, "filename", ""):
        ok2, payload2 = disease_pipeline.validate_upload(file2)
        if ok2:
            verdict2 = disease_pipeline.run_detection(
                user["id"], file2.filename or "plant_photo_2.jpg", payload2["bytes"], payload2["mime"], user_crop=user_crop)
            verdict2["photo_label"] = "Photo 2 (Secondary)"
            if not file_primary:
                file_primary = file2
                payload_primary = payload2

    if not verdict1 and not verdict2:
        return jsonify({"status": "error", "reason": "Invalid image upload. Could not process photo(s)."}), 400

    # Combine verdicts from Photo 1 and Photo 2 independently
    verdict = disease_pipeline.combine_verdicts(verdict1, verdict2, user_crop=user_crop)

    img_bytes = payload_primary["bytes"] if payload_primary else b""
    img_mime = payload_primary["mime"] if payload_primary else "image/jpeg"
    filename_str = file_primary.filename if file_primary else "plant_photo.jpg"

    scan_id = disease_pipeline.store_scan(
        user["id"], filename_str, img_mime, img_bytes, verdict)

    write_audit(user, "DISEASE_SCAN", "disease_scan", scan_id,
                f"Multi-photo analysis -> {verdict['status']} ({verdict.get('crop') or 'n/a'} - {verdict.get('condition') or 'n/a'})")

    response = dict(verdict)
    response["scan_id"] = scan_id
    return jsonify(response)"""

replacement = """@app.route("/api/farmer/disease/detect", methods=["POST"])
@role_required("farmer", "officer", "admin")
def farmer_disease_detect(user):
    \"\"\"Multi-photo crop pathology analysis using 4 engines:
    MobileNetV2, OpenCV, Google Gemini, OpenAI.\"\"\"
    try:
        file1 = (request.files or {}).get("image") or (request.files or {}).get("image1")
        file2 = (request.files or {}).get("image2")
        user_crop = (request.form.get("crop_name") or "").strip()

        if not file1 and not file2:
            return jsonify({"status": "error", "reason": "No photo provided. Upload at least 1 photo."}), 400

        verdict1, verdict2 = None, None
        payload_primary = None
        file_primary = None

        if file1 and getattr(file1, "filename", ""):
            ok1, payload1 = disease_pipeline.validate_upload(file1)
            if ok1:
                verdict1 = disease_pipeline.run_detection(
                    user["id"], file1.filename or "plant_photo_1.jpg", payload1["bytes"], payload1["mime"], user_crop=user_crop)
                verdict1["photo_label"] = "Photo 1 (Primary)"
                file_primary = file1
                payload_primary = payload1

        if file2 and getattr(file2, "filename", ""):
            ok2, payload2 = disease_pipeline.validate_upload(file2)
            if ok2:
                verdict2 = disease_pipeline.run_detection(
                    user["id"], file2.filename or "plant_photo_2.jpg", payload2["bytes"], payload2["mime"], user_crop=user_crop)
                verdict2["photo_label"] = "Photo 2 (Secondary)"
                if not file_primary:
                    file_primary = file2
                    payload_primary = payload2

        if not verdict1 and not verdict2:
            return jsonify({"status": "error", "reason": "Invalid image upload. Could not process photo(s)."}), 400

        # Combine verdicts from Photo 1 and Photo 2 independently
        verdict = disease_pipeline.combine_verdicts(verdict1, verdict2, user_crop=user_crop)

        img_bytes = payload_primary["bytes"] if payload_primary else b""
        img_mime = payload_primary["mime"] if payload_primary else "image/jpeg"
        filename_str = file_primary.filename if file_primary else "plant_photo.jpg"

        scan_id = disease_pipeline.store_scan(
            user["id"], filename_str, img_mime, img_bytes, verdict)

        write_audit(user, "DISEASE_SCAN", "disease_scan", scan_id,
                    f"Multi-photo analysis -> {verdict.get('status')} ({verdict.get('crop') or 'n/a'} - {verdict.get('condition') or 'n/a'})")

        response = dict(verdict)
        response["scan_id"] = scan_id
        return jsonify(response)
    except Exception as exc:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "error": f"Pathology analysis error: {exc}"}), 500"""

text_norm = text.replace("\r\n", "\n")
target_norm = target.replace("\r\n", "\n")
replacement_norm = replacement.replace("\r\n", "\n")

if target_norm in text_norm:
    text_norm = text_norm.replace(target_norm, replacement_norm, 1)
    with open("backend/app.py", "w", encoding="utf-8") as f:
        f.write(text_norm)
    print("Updated farmer_disease_detect successfully!")
else:
    print("Target not found in text_norm!")
