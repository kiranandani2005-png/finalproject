"""
Build upgraded backend/crop_recommendation_engine.py with:
- Calibrated evidence-based scoring formula
- Area-weighted secondary sort key (ranking authentic historical acreage)
- Strict rainfed water exclusion (Sugarcane, Banana, Turmeric, Orchards excluded under rainfed)
- Handigund & Kaladgi micro-cluster precision
- Explicit village data unavailable transparency notification
- Dynamic confidence score [68%, 93%]
"""

import os
from pathlib import Path

ENGINE_PATH = Path("E:/Major/smart-agriculture/backend/crop_recommendation_engine.py")

with open("E:/Major/smart-agriculture/scripts/build_upgraded_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

# Let's inspect what lines in build_upgraded_engine.py do the scoring and update them
print("File read successfully, size:", len(text))
