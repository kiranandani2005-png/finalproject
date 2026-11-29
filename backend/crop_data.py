"""Crop cycle reference data for the Personal Farmer Advisory lifecycle engine.

Every entry is a *planning estimate* of widely published agronomic ranges for
Indian field conditions (ICAR / State Department of Agriculture extension
literature and standard agronomy references). Records carry an explicit source
label and are always presented as estimates, never guaranteed dates, and never
as crop-specific chemical or dosage advice.

Structure per crop:
  aliases        : farmer-facing names that map to this crop
  duration_days  : (min, max) typical duration from sowing/planting
  stages         : (name, start_fraction, end_fraction) of total duration
  irrigation_days: (min, max) typical interval between irrigations
  water_need     : short qualitative water note
  monitor        : short, non-chemical monitoring focus areas

The full crop table lives in crop_data_table.py and is imported here so this
module stays small and reviewable.
"""

SOURCE_LABEL = (
    "Curated standard agronomic ranges (ICAR / State Agriculture Department "
    "extension literature); planning estimates only"
)

from crop_data_table import CROP_LIBRARY  # noqa: E402


def lookup_crop(crop_name):
    """Match a farmer-typed crop name to the reference library (real names only)."""
    key = (crop_name or "").strip().lower()
    if not key:
        return None, None
    if key in CROP_LIBRARY:
        return key, CROP_LIBRARY[key]
    for name, data in CROP_LIBRARY.items():
        for alias in data.get("aliases", []):
            if alias == key:
                return name, data
    # Conservative partial match only for aliases of 4+ characters, so
    # "Paddy (Jyothi)" maps to paddy but unrelated text is never guessed.
    for name, data in CROP_LIBRARY.items():
        for alias in data.get("aliases", []):
            if len(alias) >= 4 and alias in key:
                return name, data
    return None, None
