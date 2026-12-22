import base64
import io
from functools import lru_cache
from pathlib import Path

from .preprocessing import prepare

CLASSES = ["Normal", "Doubtful", "Mild", "Moderate", "Severe"]
MODELS = Path(__file__).resolve().parent.parent / "models"

@lru_cache(maxsize=1)
def get_model():
    """Loaded on first use; downloads from Hugging Face the first time."""
    from huggingface_hub import hf_hub_download
    from tensorflow.keras.models import load_model
    path = hf_hub_download("adrij1041/knee-xray-model", "model_knee_02.h5", local_dir=MODELS)
    return load_model(path, compile=False)

def predict(image):
    from .gradcam import overlay
    model, x = get_model(), prepare(image)
    probs = model.predict(x, verbose=0)[0]
    index = int(probs.argmax())
    buffer = io.BytesIO()
    overlay(model, x, index, image).save(buffer, "PNG")
    return {
        "prediction": CLASSES[index],
        "probabilities": {c: float(p) for c, p in zip(CLASSES, probs)},
        "heatmap": "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode(),
    }
