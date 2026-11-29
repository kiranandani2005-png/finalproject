# disease_reference.json — optional official guidance (empty by default)
This file is read by `disease/pipeline.py` after a detection verdict.
Keys are EXACT PlantVillage labels (same strings as in training's
`models/class_names.json`, e.g. `"Potato___Early_blight"`).

The file intentionally ships EMPTY so the system never fabricates
disease guidance. To enable reference guidance for specific classes,
add entries copied ONLY from official agricultural sources
(agricultural university extension bulletins, ICAR/KVK advisories,
government plant-protection manuals), for example:

```json
{
  "Potato___Early_blight": {
    "symptoms": "Dark brown spots with concentric rings on older leaves ...",
    "management": "Remove affected leaves; follow the state agriculture department spray schedule ...",
    "source": "State Agricultural University extension bulletin, 2024"
  }
}
```

Each entry may include `symptoms`, `management` and `source`. Any key
not listed here simply shows no reference card — predictions themselves
are unaffected.
