"""Same features as train_movement_model.py, from the shank sensor."""
from pathlib import Path
import joblib
import pandas as pd

NAMES = ["accel_x", "accel_y", "accel_z", "gyro_x", "gyro_y", "gyro_z"]
MODEL = Path(__file__).resolve().parent / "models" / "movement_classifier.joblib"
bundle = joblib.load(MODEL) if MODEL.exists() else None

def movement(samples):
    if bundle is None or len(samples) < 100:
        return None
    df = pd.DataFrame([r[6:] for r in samples], columns=NAMES)
    for kind in ("accel", "gyro"):
        df[kind + "_magnitude"] = (df[[f"{kind}_{a}" for a in "xyz"]] ** 2).sum(axis=1) ** 0.5
    f = {f"{c}_{n}": getattr(df[c], n)() for c in df for n in ("mean", "std", "min", "max")}
    return str(bundle["model"].predict(pd.DataFrame([f])[bundle["feature_columns"]])[0])
