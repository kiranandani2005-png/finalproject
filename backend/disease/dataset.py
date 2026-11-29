"""
Smart Agriculture - PlantVillage Dataset Acquisition
=====================================================
Downloads the ORIGINAL PlantVillage dataset directly from Kaggle:
    https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset

Only real dataset images are ever used - this module never generates,
augments or fabricates classes/labels. Class names are discovered from
the actual extracted folder names and written to class_names.json, so
the label mapping always matches the dataset that was really trained on.

Setup (one time):
  1) Kaggle -> Account -> "Create New Token"  (gives kaggle.json)
  2) Put KAGGLE_USERNAME and KAGGLE_KEY in backend/.env
  3) python -m disease.dataset        (from the backend folder)
"""
import io
import json
import sys
import zipfile
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config

DOWNLOAD_URL = f"https://www.kaggle.com/api/v1/datasets/download/{config.KAGGLE_DATASET}"
# The archive contains: "plantvillage dataset/{color,grayscale,segmented}/<class>/*.jpg"
COLOR_SUBDIR = "plantvillage dataset/color"
ZIP_PATH = config.DATA_DIR / "plantvillage-dataset.zip"


def _auth() -> tuple:
    username = config._get("KAGGLE_USERNAME")
    key = config._get("KAGGLE_KEY")
    if not (username and key):
        raise RuntimeError(
            "Kaggle credentials are missing. Add KAGGLE_USERNAME and KAGGLE_KEY "
            "to backend/.env (Kaggle -> Account -> Create New Token), then re-run."
        )
    return (username, key)


def download_dataset(force: bool = False) -> Path:
    """Download the real PlantVillage archive from Kaggle (resumable)."""
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    if ZIP_PATH.exists() and not force:
        print(f"[dataset] archive already present: {ZIP_PATH} "
              f"({ZIP_PATH.stat().st_size / 1e6:.1f} MB) - skipping download")
        return ZIP_PATH

    print(f"[dataset] downloading from Kaggle: {config.KAGGLE_DATASET}")
    resume_at = ZIP_PATH.stat().st_size if ZIP_PATH.exists() else 0
    headers = {"Range": f"bytes={resume_at}-"} if resume_at else {}
    mode = "ab" if resume_at else "wb"

    with requests.get(DOWNLOAD_URL, auth=_auth(), headers=headers,
                      stream=True, timeout=180) as r:
        if r.status_code not in (200, 206):
            raise RuntimeError(f"Kaggle download failed (HTTP {r.status_code}). "
                               f"Check your Kaggle username/key and dataset access.")
        total = int(r.headers.get("Content-Length", 0) or 0) + resume_at
        done = resume_at
        with open(ZIP_PATH, mode) as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)
                    done += len(chunk)
                    if total:
                        pct = done * 100.0 / total
                        print(f"\r[dataset] {done/1e6:7.1f} / {total/1e6:7.1f} MB "
                              f"({pct:5.1f}%)", end="", flush=True)
    print()
    return ZIP_PATH


def extract_color_split() -> Path:
    """Extract the RGB ('color') split - the split used for training."""
    target = Path(config.DATA_DIR) / COLOR_SUBDIR
    if target.exists() and any(target.iterdir()):
        print(f"[dataset] color split already extracted: {target}")
        return target

    print("[dataset] extracting the color split (this can take a few minutes)...")
    with zipfile.ZipFile(ZIP_PATH) as zf:
        members = [m for m in zf.namelist()
                   if m.startswith(COLOR_SUBDIR + "/") and not m.endswith("/")]
        if not members:
            raise RuntimeError("The archive does not contain the expected "
                               f"'{COLOR_SUBDIR}' folder. Dataset layout changed?")
        zf.extractall(config.DATA_DIR, members=members)
    print(f"[dataset] extracted {len(members)} images")
    return target


def discover_classes(color_dir: Path) -> list:
    """Classes come from the REAL dataset folders - nothing is hardcoded."""
    classes = sorted([d.name for d in Path(color_dir).iterdir() if d.is_dir()])
    classes = [c for c in classes
               if any(p.suffix.lower() in (".jpg", ".jpeg", ".png")
                      for p in (Path(color_dir) / c).iterdir())]
    return classes


def verify_dataset() -> dict:
    """Validate that a real PlantVillage color split is present."""
    color_dir = Path(config.DATA_DIR) / COLOR_SUBDIR
    if not color_dir.exists():
        raise RuntimeError("PlantVillage dataset not found. Run: python -m disease.dataset")

    classes = discover_classes(color_dir)
    counts = {c: len([p for p in (color_dir / c).iterdir()
                      if p.suffix.lower() in (".jpg", ".jpeg", ".png")]) for c in classes}
    total = sum(counts.values())
    if len(classes) < 2 or total == 0:
        raise RuntimeError("Dataset looks empty or incomplete. Re-download it.")
    return {"color_dir": str(color_dir), "num_classes": len(classes),
            "num_images": total, "class_counts": counts}


if __name__ == "__main__":
    color_dir = Path(config.DATA_DIR) / COLOR_SUBDIR
    if not (color_dir.exists() and any(color_dir.iterdir())):
        download_dataset()
        extract_color_split()
    info = verify_dataset()
    print(json.dumps({k: v for k, v in info.items() if k != "class_counts"}, indent=2))
    print("\nclasses discovered from the real dataset:")
    for name, n in sorted(info["class_counts"].items()):
        print(f"   {n:5d}  {name}")