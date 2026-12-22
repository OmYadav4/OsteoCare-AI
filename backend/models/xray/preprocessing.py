import numpy as np

def prepare(image):
    """Grayscale, 200x200, values 0-1, shape (1, 200, 200, 1)."""
    x = np.asarray(image.convert("L").resize((200, 200)), dtype="float32") / 255.0
    return x[None, ..., None]
