import os
import sys
import requests
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"

username = "plantvillagedata"
key = "KGAT_e7c99c3bf4c8b7da4e61e42d4056f763"

# Read from .env if present
if ENV_PATH.exists():
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("KAGGLE_USERNAME="):
                username = line.split("=", 1)[1].strip()
            elif line.startswith("KAGGLE_KEY="):
                key = line.split("=", 1)[1].strip()

print(f"Using Kaggle username: {username}")

# Try downloading PlantVillage dataset zip or CSV from Kaggle API
datasets_to_try = [
    "abdallahalidev/plantvillage-dataset",
    "vipoooool/plant-disease-detection-dataset",
    "emware/plantvillage-dataset"
]

out_dir = BASE_DIR / "disease" / "data"
out_dir.mkdir(parents=True, exist_ok=True)

for ds in datasets_to_try:
    url = f"https://www.kaggle.com/api/v1/datasets/download/{ds}"
    print(f"Trying dataset: {ds}")
    try:
        r = requests.get(url, auth=(username, key), stream=True, timeout=30)
        print(f"HTTP Status: {r.status_code}")
        if r.status_code == 200:
            dest = out_dir / f"{ds.replace('/', '_')}.zip"
            with open(dest, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024*1024):
                    if chunk:
                        f.write(chunk)
            print(f"Successfully downloaded to {dest} ({dest.stat().st_size / 1e6:.1f} MB)")
            break
        else:
            print(f"Download failed for {ds}: {r.text[:200]}")
    except Exception as e:
        print(f"Error downloading {ds}: {e}")
