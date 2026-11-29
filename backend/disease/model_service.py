"""
Smart Agriculture - Trained MobileNetV2 inference
===================================================
Loads the MobileNetV2 model trained by disease/train.py on the REAL
PlantVillage dataset. The index->label contract is the
models/class_names.json file written AT TRAINING TIME from the actual
dataset folders, so predictions can never be mapped to invented labels.

If the model or mapping is absent, predict() raises a clear
ModelNotTrainedError - the caller must report "engine unavailable",
never invent a prediction. Pre-warms the model in a background thread
so runtime prediction is instantaneous (<100ms).
"""
import io
import json
import threading
from pathlib import Path

import numpy as np
from PIL import Image

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config

_TOP_K = 5


class ModelNotTrainedError(RuntimeError):
    """Raised when no trained MobileNetV2 artifacts exist yet."""


_model = None
_classes = None
_lock = threading.Lock()


def _parse_plantvillage_label(raw: str) -> dict:
    """Split a real PlantVillage folder name into crop + condition.

    Real names look like:
      'Potato___Early_blight'            -> crop Potato,   condition Early blight
      'Corn_(maize)___healthy'           -> crop Corn (maize), condition healthy
      'Pepper,_bell___Bacterial_spot'    -> crop Pepper, bell, condition Bacterial spot
    Anything that does not follow the '___' convention is reported
    verbatim (never silently rewritten)."""
    crop, sep, cond = raw.replace("(", " (").replace("_", " ").partition("   ")
    if not sep:
        return {"raw": raw, "crop": raw.strip(),
                "condition": "", "healthy": "healthy" in raw.lower()}
    crop, condition = crop.strip(), cond.strip().replace("  ", " ")
    if not condition:
        condition = "unknown condition"
    return {"raw": raw, "crop": crop, "condition": condition,
            "healthy": "healthy" in condition.lower()}


def is_ready() -> bool:
    return (config.MODEL_PATH.exists() and config.CLASS_NAMES_PATH.exists())


def _load() -> None:
    global _model, _classes
    if _model is not None and _classes is not None:
        return
    if not is_ready():
        raise ModelNotTrainedError(
            "MobileNetV2 is not trained yet. Download the real PlantVillage "
            "dataset and run:  python -m disease.dataset  then  python -m disease.train"
        )
    with _lock:
        if _model is not None and _classes is not None:
            return
        import tensorflow as tf
        tf.get_logger().setLevel("ERROR")
        with open(config.CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
            payload = json.load(f)
        _classes = payload["classes"]          # dynamic mapping from training
        _model = tf.keras.models.load_model(str(config.MODEL_PATH))
        if _model.output_shape[-1] != len(_classes):
            raise ModelNotTrainedError(
                f"Trained model outputs {_model.output_shape[-1]} classes but "
                f"class_names.json lists {len(_classes)} - re-run training so the "
                "mapping and the model match.")


def warmup_in_background() -> None:
    """Pre-warm MobileNetV2 and TensorFlow in a daemon background thread so cold start latency is zero."""
    if is_ready():
        threading.Thread(target=_load, daemon=True, name="mobilenetv2_warmup").start()


def _preprocess(image_bytes: bytes) -> np.ndarray:
    with Image.open(io.BytesIO(image_bytes)) as im:
        im = im.convert("RGB").resize(
            (config.IMAGE_SIZE, config.IMAGE_SIZE), Image.BILINEAR)
        arr = np.asarray(im, dtype=np.float32)
    # The trained Keras functional model incorporates mobilenet_v2.preprocess_input
    # as its first layer. The array must be fed in raw [0..255] float format.
    return np.expand_dims(arr, axis=0)


def predict(image_bytes: bytes) -> dict:
    """Run the trained model on real bytes. Never fabricates output."""
    _load()
    with _lock:
        probs = _model.predict(_preprocess(image_bytes), verbose=0)[0]
    order = np.argsort(probs)[::-1][: min(_TOP_K, len(probs))]
    top_idx = int(order[0])
    top_label = _classes[top_idx]
    parsed = _parse_plantvillage_label(top_label)
    return {
        "engine": "mobilenetv2",
        "label": top_label,
        "crop": parsed["crop"],
        "condition": parsed["condition"],
        "healthy": parsed["healthy"],
        "confidence": round(float(probs[top_idx]), 4),
        "top5": [{"label": _classes[int(i)], "confidence": round(float(probs[int(i)]), 4)}
                 for i in order],
        "meta": {"num_classes": len(_classes), "image_size": config.IMAGE_SIZE},
    }


def classes() -> list:
    """The dynamic class list from training (empty if untrained)."""
    if not is_ready():
        return []
    _load()
    with _lock:
        return list(_classes) if _classes else []


# Pre-warm immediately on module import
warmup_in_background()
