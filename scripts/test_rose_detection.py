import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'e:\Major\smart-agriculture\backend')

from disease import pipeline, fusion, vision_opencv
from PIL import Image

rose_bytes = open(r'C:/Users/hp/.gemini/antigravity/scratch/rose_thumb.png', 'rb').read()

print("--- Step 1: Testing verify_plant_specimen on User Rose Photo ---")
ok, reason = pipeline.verify_plant_specimen(rose_bytes)
print("verify_plant_specimen:", ok, reason)
assert ok, f"Expected plant verification to pass, but got: {reason}"
print("PASSED: User rose photo accepted as valid plant specimen!")
