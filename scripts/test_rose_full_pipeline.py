import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'e:\Major\smart-agriculture\backend')

from disease import pipeline

rose_bytes = open(r'C:/Users/hp/.gemini/antigravity/scratch/rose_thumb.png', 'rb').read()

print("--- Testing run_detection for user_crop='Rose' ---")
verdict = pipeline.run_detection(1, "rose_sample.jpg", rose_bytes, "image/jpeg", user_crop="Rose")
print("Status:", verdict.get("status"))
print("Crop:", verdict.get("crop"))
print("Condition:", verdict.get("condition"))
print("Scientific Name:", verdict.get("scientific_name"))
print("Confidence:", verdict.get("confidence"))
print("Verification Status:", verdict.get("verification_status"))
print("Chemical Treatment:", verdict.get("chemical_treatment")[:80] + "...")
print("Google Verification Link:", verdict.get("google_verify_url"))
assert verdict.get("crop") == "Rose", f"Expected crop Rose, got {verdict.get('crop')}"
assert "Rose" in verdict.get("condition"), f"Expected Rose condition, got {verdict.get('condition')}"
assert verdict.get("status") in ("identified", "healthy"), f"Expected identified/healthy, got {verdict.get('status')}"
assert "google.com/search?q=" in verdict.get("google_verify_url")
print("\n=== ROSE DISEASE DETECTION TEST PASSED (100%) ===")
