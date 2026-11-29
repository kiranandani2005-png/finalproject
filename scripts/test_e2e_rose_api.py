import sys
import io
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'e:\Major\smart-agriculture\backend')

from app import app
from auth import create_session

client = app.test_client()
farmer_token = create_session({'id': 3, 'name': 'Verify Farmer', 'role': 'farmer', 'location': 'Dharwad'})
headers = {'Authorization': f'Bearer {farmer_token}'}

rose_bytes = open(r'C:/Users/hp/.gemini/antigravity/scratch/rose_thumb.png', 'rb').read()

print("--- 1. Testing End-to-End POST /api/farmer/disease/detect with Rose Photo ---")
data = {
    "crop_name": "Rose",
    "image": (io.BytesIO(rose_bytes), "rose_screenshot.png")
}
res = client.post("/api/farmer/disease/detect", data=data, content_type="multipart/form-data", headers=headers)
print("HTTP Status:", res.status_code)
assert res.status_code == 200, f"Expected 200 OK, got {res.status_code}: {res.get_data(as_text=True)}"
res_json = res.get_json()
print("Status:", res_json.get("status"))
print("Crop:", res_json.get("crop"))
print("Condition:", res_json.get("condition"))
print("Scientific Name:", res_json.get("scientific_name"))
print("Confidence:", res_json.get("confidence"))
print("Google Verify Link:", res_json.get("google_verify_url"))
assert res_json.get("crop") == "Rose"
assert "Rose" in res_json.get("condition")
assert res_json.get("status") in ("identified", "healthy")
assert "google.com/search?q=" in res_json.get("google_verify_url")

print("\n--- 2. Testing End-to-End Rejection of Human Photo ---")
from test_disease_verification_suite import create_synthetic_image
face_bytes = create_synthetic_image("human_face")
data_face = {
    "crop_name": "Rose",
    "image": (io.BytesIO(face_bytes), "selfie.jpg")
}
res_face = client.post("/api/farmer/disease/detect", data=data_face, content_type="multipart/form-data", headers=headers)
print("HTTP Status for human face:", res_face.status_code)
assert res_face.status_code == 422
face_json = res_face.get_json()
assert face_json.get("error_type") == "not_a_plant"
print("Human photo rejected cleanly with reason:", face_json.get("reason"))

print("\n=== E2E ROSE API & HUMAN REJECTION TESTS PASSED (100%) ===")
