"""
Smart Agriculture - MobileNetV2 Training on the REAL PlantVillage dataset
==========================================================================
Trains with transfer learning:
  ImageNet MobileNetV2 backbone (frozen) -> GAP -> Dropout -> Dense(num_classes)

CRITICAL - label mapping is DYNAMIC:
  Class names come from dataset.discover_classes() (the real dataset folders),
  in the same sorted order image_dataset_from_directory assigns. The mapping is
  saved to models/class_names.json and READ BACK at prediction time, so the
  trained model and the label map can never drift apart. Nothing is hardcoded.

Run from the backend folder:
  python -m disease.train            # phase 1 (frozen backbone)
  python -m disease.train --finetune # optional phase 2 (unfreeze last 40 layers)

Outputs:
  disease/models/disease_mobilenetv2.keras
  disease/models/class_names.json
  disease/models/training_metadata.json
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config
from disease.dataset import download_dataset, extract_color_split, verify_dataset

IMAGE_SIZE = (config.IMAGE_SIZE, config.IMAGE_SIZE)
BATCH_SIZE = 32
EPOCHS_HEAD = 12
EPOCHS_FINETUNE = 8
LEARNING_RATE_HEAD = 1e-3
LEARNING_RATE_FINE = 1e-5
VAL_SPLIT = 0.2
SEED = 42


def build_datasets(color_dir: Path):
    import tensorflow as tf
    train_ds = tf.keras.utils.image_dataset_from_directory(
        str(color_dir), validation_split=VAL_SPLIT, subset="training",
        seed=SEED, image_size=IMAGE_SIZE, batch_size=BATCH_SIZE, shuffle=True)
    val_ds = tf.keras.utils.image_dataset_from_directory(
        str(color_dir), validation_split=VAL_SPLIT, subset="validation",
        seed=SEED, image_size=IMAGE_SIZE, batch_size=BATCH_SIZE, shuffle=False)
    class_names = list(train_ds.class_names)  # real dataset order
    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.cache().shuffle(2000).prefetch(buffer_size=AUTOTUNE)
    val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)
    return train_ds, val_ds, class_names


def build_model(num_classes: int):
    import tensorflow as tf
    from tensorflow.keras import layers
    base = tf.keras.applications.MobileNetV2(
        input_shape=IMAGE_SIZE + (3,), include_top=False,
        weights="imagenet", pooling=None)
    base.trainable = False
    inputs = tf.keras.Input(shape=IMAGE_SIZE + (3,))
    x = tf.keras.applications.mobilenet_v2.preprocess_input(inputs)
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.25)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)
    return tf.keras.Model(inputs, outputs), base


def main() -> None:
    ap = argparse.ArgumentParser(description="Train MobileNetV2 on real PlantVillage")
    ap.add_argument("--finetune", action="store_true",
                    help="Phase 2: unfreeze the last 40 backbone layers and continue")
    args = ap.parse_args()

    download_dataset()
    color_dir = extract_color_split()
    info = verify_dataset()
    print(f"[train] real dataset: {info['num_classes']} classes, "
          f"{info['num_images']} images")

    train_ds, val_ds, class_names = build_datasets(color_dir)
    print(f"[train] dynamic class mapping ({len(class_names)} classes, dataset order):")
    for i, name in enumerate(class_names):
        print(f"   [{i:2d}] {name}")

    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    with open(config.CLASS_NAMES_PATH, "w", encoding="utf-8") as f:
        json.dump({"classes": class_names, "image_size": config.IMAGE_SIZE,
                   "dataset": config.KAGGLE_DATASET,
                   "generated_by": "disease/train.py from real PlantVillage folders"},
                  f, indent=2)
    print(f"[train] class mapping saved: {config.CLASS_NAMES_PATH}")

    model, base = build_model(len(class_names))
    import tensorflow as tf
    started_at = time.strftime("%Y-%m-%d %H:%M:%S")

    if not args.finetune:
        model.compile(optimizer=tf.keras.optimizers.Adam(LEARNING_RATE_HEAD),
                      loss="sparse_categorical_crossentropy", metrics=["accuracy"])
        ckpt = config.MODELS_DIR / "head_best.keras"
        history = model.fit(
            train_ds, validation_data=val_ds, epochs=EPOCHS_HEAD,
            callbacks=[tf.keras.callbacks.ModelCheckpoint(
                str(ckpt), monitor="val_accuracy",
                save_best_only=True, mode="max")])
    else:
        if not config.MODEL_PATH.exists():
            raise RuntimeError("No base model yet - run phase 1 first "
                               "(python -m disease.train).")
        model = tf.keras.models.load_model(str(config.MODEL_PATH))
        base_layer = [l for l in model.layers
                      if "mobilenetv2" in l.name.lower()][0]
        base_layer.trainable = True
        for layer in base_layer.layers[:-40]:
            layer.trainable = False
        model.compile(optimizer=tf.keras.optimizers.Adam(LEARNING_RATE_FINE),
                      loss="sparse_categorical_crossentropy", metrics=["accuracy"])
        ckpt = config.MODELS_DIR / "finetune_best.keras"
        history = model.fit(
            train_ds, validation_data=val_ds, epochs=EPOCHS_FINETUNE,
            callbacks=[tf.keras.callbacks.ModelCheckpoint(
                str(ckpt), monitor="val_accuracy",
                save_best_only=True, mode="max")])

    model.save(str(config.MODEL_PATH))
    hist = {k: [round(float(v), 4) for v in vals]
            for k, vals in history.history.items()}
    meta = {"phase": "finetune" if args.finetune else "head",
            "num_classes": len(class_names),
            "image_size": config.IMAGE_SIZE,
            "started_at": started_at,
            "finished_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "val_accuracy": hist["val_accuracy"][-1],
            "val_loss": hist["val_loss"][-1],
            "history": hist}
    with open(config.TRAINING_META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"[train] model saved: {config.MODEL_PATH}")
    print(f"[train] val_accuracy={meta['val_accuracy']:.4f} "
          f"val_loss={meta['val_loss']:.4f}")
    print(f"[train] metadata saved: {config.TRAINING_META_PATH}")


if __name__ == "__main__":
    main()
