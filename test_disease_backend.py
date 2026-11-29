import io
import sys
import time
from PIL import Image

sys.path.insert(0, "backend")
from disease import pipeline

# Create a test green leaf-like image
img = Image.new("RGB", (224, 224), color=(34, 139, 34))
buf = io.BytesIO()
img.save(buf, format="JPEG")
data = buf.getvalue()

t0 = time.time()
print("Starting prediction 1 (initializes & caches model)...")
res1 = pipeline.run_detection(1, "leaf.jpg", data, "image/jpeg", "Tomato")
t1 = time.time()
print(f"Prediction 1 elapsed: {t1 - t0:.2f}s")

t2 = time.time()
print("Starting prediction 2 (with cached model in RAM)...")
res2 = pipeline.run_detection(1, "leaf.jpg", data, "image/jpeg", "Tomato")
t3 = time.time()
print(f"Prediction 2 elapsed: {t3 - t2:.2f}s")
print("Status:", res2.get("status"))
print("Crop:", res2.get("crop"))
print("Condition:", res2.get("condition"))
print("Chemical Treatment:", res2.get("chemical_treatment")[:80] if res2.get("chemical_treatment") else "None")
