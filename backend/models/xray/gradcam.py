"""Heatmap of the image areas that influenced the prediction."""
import numpy as np
import tensorflow as tf
from PIL import Image

def overlay(model, x, index, image):
    last = [l for l in model.layers if isinstance(l, tf.keras.layers.Conv2D)][-1]
    with tf.GradientTape() as tape:
        out, conv = tf.convert_to_tensor(x), None
        for layer in model.layers:
            if isinstance(layer, tf.keras.layers.InputLayer):
                continue
            out = layer(out, training=False)
            if layer is last:
                conv = out
                tape.watch(conv)
        score = out[:, index]
    weights = tf.reduce_mean(tape.gradient(score, conv), axis=(1, 2))
    heat = tf.nn.relu(tf.reduce_sum(conv[0] * weights[0], axis=-1)).numpy()
    heat = heat / (heat.max() or 1)
    mask = Image.fromarray((heat * 160).astype("uint8")).resize((200, 200))
    base = image.convert("L").resize((200, 200)).convert("RGB")
    return Image.composite(Image.new("RGB", (200, 200), (255, 40, 0)), base, mask)
