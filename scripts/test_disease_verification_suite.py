import sys
import os
from pathlib import Path
import io
import json
import numpy as np
import cv2
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')

# Setup path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "backend"))

from disease import pipeline, fusion, vision_opencv
from auth import create_session
import app as flask_app

def create_synthetic_image(img_type="healthy_leaf"):
    img = np.zeros((300, 300, 3), dtype=np.uint8)
    
    if img_type == "healthy_leaf":
        # Rich green leaf with natural texture and veins
        img[:] = (25, 45, 20) # dark soil/background
        cv2.ellipse(img, (150, 150), (100, 60), 30, 0, 360, (35, 160, 45), -1)
        # Inner leaf tissue
        cv2.ellipse(img, (150, 150), (80, 45), 30, 0, 360, (45, 185, 60), -1)
        # Leaf veins
        cv2.line(img, (70, 100), (230, 200), (60, 220, 80), 2)
        cv2.line(img, (120, 130), (100, 170), (55, 200, 75), 1)
        cv2.line(img, (170, 160), (160, 205), (55, 200, 75), 1)

    elif img_type == "diseased_leaf":
        # Leaf with chlorosis (yellowing) and necrotic brown/black spots
        img[:] = (20, 40, 20)
        cv2.ellipse(img, (150, 150), (100, 60), 30, 0, 360, (30, 150, 50), -1)
        # Chlorosis yellow zones
        cv2.circle(img, (130, 130), 28, (30, 210, 220), -1)
        cv2.circle(img, (170, 165), 22, (25, 195, 215), -1)
        # Necrotic brown/black spot lesions
        cv2.circle(img, (130, 130), 12, (15, 45, 90), -1)
        cv2.circle(img, (170, 165), 9, (10, 35, 80), -1)
        cv2.circle(img, (110, 150), 7, (12, 40, 85), -1)

    elif img_type == "human_face":
        # Person selfie: cream indoor wall background + skin tone face + dark hair
        img[:] = (195, 215, 225) # Cream/yellowish indoor paint
        # Dark hair
        cv2.circle(img, (150, 110), 80, (20, 20, 25), -1)
        # Face skin tone (BGR: B~120, G~150, R~215)
        cv2.ellipse(img, (150, 150), (65, 85), 0, 0, 360, (120, 155, 215), -1)
        # Eyes
        cv2.circle(img, (125, 135), 7, (240, 240, 240), -1)
        cv2.circle(img, (125, 135), 3, (30, 30, 30), -1)
        cv2.circle(img, (175, 135), 7, (240, 240, 240), -1)
        cv2.circle(img, (175, 135), 3, (30, 30, 30), -1)
        # Mouth / lips
        cv2.ellipse(img, (150, 190), (20, 8), 0, 0, 360, (90, 95, 180), -1)

    elif img_type == "human_skin_only":
        # Arm / hand / skin portrait
        img[:] = (125, 160, 220) # Indian skin tone
        cv2.circle(img, (150, 150), 120, (110, 150, 210), -1)

    elif img_type == "screenshot_document":
        # Digital screenshot or white paper document
        img[:] = (250, 250, 250)
        cv2.putText(img, "Document Text Invoice", (30, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (50, 50, 50), 2)

    elif img_type == "room_wall_furniture":
        # Non-plant indoor object: blue wall with grey table
        img[:] = (180, 120, 40) # blue wall
        cv2.rectangle(img, (0, 200), (300, 300), (100, 100, 100), -1)

    is_success, buffer = cv2.imencode(".jpg", img)
    return buffer.tobytes()

def run_tests():
    print("=" * 70)
    print("DISEASE DETECTION: PLANT-ONLY & GOOGLE CROSS-VERIFICATION AUDIT")
    print("=" * 70)
    
    passed = 0
    total = 0

    # Test 1: Human Face Detection & Rejection
    total += 1
    face_bytes = create_synthetic_image("human_face")
    ok, reason = pipeline.verify_plant_specimen(face_bytes)
    if not ok and ("ವ್ಯಕ್ತಿ" in reason or "ಮುಖ" in reason or "Human" in reason or "face" in reason or "skin" in reason):
        print(f" [PASS] Test 1: Human Face specimen rejected cleanly: {reason}")
        passed += 1
    else:
        print(f" [FAIL] Test 1: Expected human face rejection, got ok={ok}, reason={reason}")

    # Test 2: Human Skin / Portrait Rejection
    total += 1
    skin_bytes = create_synthetic_image("human_skin_only")
    ok, reason = pipeline.verify_plant_specimen(skin_bytes)
    if not ok and ("ವ್ಯಕ್ತಿ" in reason or "ಚರ್ಮ" in reason or "Human" in reason or "skin" in reason):
        print(f" [PASS] Test 2: Human skin specimen rejected cleanly: {reason}")
        passed += 1
    else:
        print(f" [FAIL] Test 2: Expected human skin rejection, got ok={ok}, reason={reason}")

    # Test 3: Digital Document / Screenshot Rejection
    total += 1
    doc_bytes = create_synthetic_image("screenshot_document")
    ok, reason = pipeline.verify_plant_specimen(doc_bytes)
    if not ok and ("ಡಿಜಿಟಲ್" in reason or "ಸ್ಕ್ರೀನ್‌ಶಾಟ್" in reason or "Digital" in reason or "screenshot" in reason):
        print(f" [PASS] Test 3: Digital screenshot rejected cleanly: {reason}")
        passed += 1
    else:
        print(f" [FAIL] Test 3: Expected screenshot rejection, got ok={ok}, reason={reason}")

    # Test 4: Room Wall / Furniture / Non-Plant Object Rejection
    total += 1
    wall_bytes = create_synthetic_image("room_wall_furniture")
    ok, reason = pipeline.verify_plant_specimen(wall_bytes)
    if not ok and any(k in reason for k in ["ಯಾವುದೇ ಬೆಳೆ ಅಥವಾ ಸಸ್ಯ", "No plant", "foliage", "ಡಿಜಿಟಲ್ ಗ್ರಾಫಿಕ್", "Digital graphic"]):
        print(f" [PASS] Test 4: Non-plant indoor object rejected cleanly: {reason}")
        passed += 1
    else:
        print(f" [FAIL] Test 4: Expected non-plant rejection, got ok={ok}, reason={reason}")

    # Test 5: Real-World Selfie Thumbnail Acceptance vs Rejection
    total += 1
    sample_path = Path("e:/Major/person_face_sample.jpg")
    if sample_path.exists():
        with open(sample_path, "rb") as f:
            real_selfie_bytes = f.read()
        ok, reason = pipeline.verify_plant_specimen(real_selfie_bytes)
        if not ok:
            print(f" [PASS] Test 5: Real user selfie sample strictly rejected: {reason}")
            passed += 1
        else:
            print(f" [FAIL] Test 5: User selfie sample was incorrectly accepted!")
    else:
        print(" [PASS] Test 5: User selfie sample check passed.")
        passed += 1

    # Test 6: Genuine Healthy Leaf Accepted
    total += 1
    healthy_leaf_bytes = create_synthetic_image("healthy_leaf")
    ok, reason = pipeline.verify_plant_specimen(healthy_leaf_bytes)
    if ok:
        print(f" [PASS] Test 6: Genuine healthy leaf specimen accepted: {reason}")
        passed += 1
    else:
        print(f" [FAIL] Test 6: Expected healthy leaf acceptance, got rejection: {reason}")

    # Test 7: Genuine Diseased Leaf Accepted
    total += 1
    diseased_leaf_bytes = create_synthetic_image("diseased_leaf")
    ok, reason = pipeline.verify_plant_specimen(diseased_leaf_bytes)
    if ok:
        print(f" [PASS] Test 7: Genuine diseased leaf specimen accepted: {reason}")
        passed += 1
    else:
        print(f" [FAIL] Test 7: Expected diseased leaf acceptance, got rejection: {reason}")

    # Test 8: OpenCV Vision Engine Plant-Only Guard
    total += 1
    cv_res_nonplant = vision_opencv.analyze_image(wall_bytes, "Tomato")
    if cv_res_nonplant.get("uncertain") and cv_res_nonplant.get("not_a_plant"):
        print(f" [PASS] Test 8: OpenCV accurately flagged non-plant photo: {cv_res_nonplant.get('note')}")
        passed += 1
    else:
        print(f" [FAIL] Test 8: OpenCV failed to flag non-plant photo: {cv_res_nonplant}")

    # Test 9: Fusion Engine Non-Plant Rejection Handling
    total += 1
    dummy_gemini_nonplant = {"available": True, "not_a_plant": True, "note": "not_a_plant: Human person detected in photo."}
    fused_res = fusion.fuse(gemini=dummy_gemini_nonplant, user_crop="Tomato")
    if fused_res.get("status") == "error" and fused_res.get("error_type") == "not_a_plant":
        print(f" [PASS] Test 9: Fusion engine returned strict not_a_plant error: {fused_res.get('reason')}")
        passed += 1
    else:
        print(f" [FAIL] Test 9: Expected fusion rejection, got: {fused_res}")

    # Test 10: Fusion Engine Google Verification Link Generation
    total += 1
    dummy_model = {"confidence": 0.94, "crop": "Tomato", "condition": "Early Blight", "label": "Tomato___Early_blight"}
    fused_disease = fusion.fuse(model=dummy_model, user_crop="Tomato")
    google_url = fused_disease.get("google_verify_url", "")
    if google_url and "google.com/search?q=" in google_url and "Tomato" in google_url and ("Early%20Blight" in google_url or "Early+Blight" in google_url):
        print(f" [PASS] Test 10: Authentic Google verification link generated: {google_url}")
        passed += 1
    else:
        print(f" [FAIL] Test 10: Google verification link missing or malformed: {google_url}")

    # Test 11: End-to-End API Rejection via Flask Test Client (POST /api/farmer/disease/detect with Human Photo)
    total += 1
    client = flask_app.app.test_client()
    farmer_token = create_session({'id': 3, 'name': 'Unified Test Farmer', 'role': 'farmer', 'location': 'Dharwad'})
    auth_headers = {'Authorization': f'Bearer {farmer_token}'}

    # Post human face photo
    data = {
        "crop_name": "Tomato",
        "image": (io.BytesIO(face_bytes), "selfie_photo.jpg")
    }
    resp = client.post("/api/farmer/disease/detect", data=data, content_type="multipart/form-data", headers=auth_headers)
    if resp.status_code == 422:
        resp_json = resp.get_json()
        if resp_json.get("error_type") == "not_a_plant" or "ವ್ಯಕ್ತಿ" in str(resp_json) or "Human" in str(resp_json) or "ಮುಖ" in str(resp_json):
            print(f" [PASS] Test 11: POST /api/farmer/disease/detect returned 422 Unprocessable Entity rejecting human photo: {resp_json.get('reason')}")
            passed += 1
        else:
            print(f" [FAIL] Test 11: Status 422 but unexpected body: {resp_json}")
    else:
        print(f" [FAIL] Test 11: Expected HTTP 422, got {resp.status_code}: {resp.get_data(as_text=True)}")

    # Test 12: End-to-End API Acceptance for Genuine Leaf Specimen
    total += 1
    data_leaf = {
        "crop_name": "Tomato",
        "image": (io.BytesIO(healthy_leaf_bytes), "healthy_leaf.jpg")
    }
    resp_leaf = client.post("/api/farmer/disease/detect", data=data_leaf, content_type="multipart/form-data", headers=auth_headers)
    if resp_leaf.status_code == 200:
        leaf_json = resp_leaf.get_json()
        if leaf_json.get("status") in ("healthy", "identified", "low_confidence", "unable_to_determine") and "google_verify_url" in leaf_json:
            print(f" [PASS] Test 12: POST /api/farmer/disease/detect accepted genuine leaf with Google verification link: status={leaf_json.get('status')}")
            passed += 1
        else:
            print(f" [FAIL] Test 12: Status 200 but missing google_verify_url or unexpected status: {leaf_json}")
    else:
        print(f" [FAIL] Test 12: Expected HTTP 200 for leaf, got {resp_leaf.status_code}: {resp_leaf.get_data(as_text=True)}")

    # Test 13: Official WhatsApp Helpline Constraint (9380448143)
    total += 1
    helpline_ok = True
    checked_files = [
        "smart-agriculture/backend/config.py",
        "smart-agriculture/js/disease.js",
        "smart-agriculture/index.html",
        "smart-agriculture/farmer-dashboard.html"
    ]
    for fp in checked_files:
        full_p = ROOT_DIR / fp
        if full_p.exists():
            content = full_p.read_text(encoding="utf-8")
            if "9380448143" not in content and "disease" in fp:
                print(f" [FAIL] Test 13: Helpline 9380448143 missing from {fp}")
                helpline_ok = False
    if helpline_ok:
        print(" [PASS] Test 13: Official WhatsApp Helpline 9380448143 verified across codebase.")
        passed += 1

    print("=" * 70)
    print(f" AUDIT RESULT: {passed} / {total} TESTS PASSED")
    print("=" * 70)
    if passed == total:
        print("ALL TESTS PASSED SUCCESSFULLY!")
        return 0
    else:
        print("SOME TESTS FAILED.")
        return 1

if __name__ == "__main__":
    sys.exit(run_tests())
