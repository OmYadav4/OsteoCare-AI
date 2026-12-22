import os
import threading
import time
from flask import Flask, jsonify, request
from PIL import Image

import database
from features import movement
from knee_angle import Knee
from serial_reader import read_forever
from xray.predict import predict

PORT = os.getenv("ESP_PORT", "COM7")
app = Flask(__name__, static_folder="../osteocare", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
knee = Knee()
lock = threading.Lock()

def on_values(values):
    with lock:
        knee.process(values)

@app.get("/")
def home():
    return app.send_static_file("index.html")

@app.get("/api/data")
def data():
    with lock:
        ok = knee.connected()
        last = knee.raw[-1] if ok else None
        return jsonify(connected=ok, calibrated=knee.zero is not None, angle=knee.angle,
                       speed=knee.speed, hz=round(knee.hz), min=knee.min, max=knee.max,
                       rom=knee.rom(), count=None if knee.zero is None else knee.count,
                       accel=last[6:9] if ok else None, gyro=last[9:] if ok else None,
                       state=movement(knee.raw) if ok else None)

@app.post("/api/calibrate")
def calibrate():
    with lock:
        ok = knee.calibrate()
    return jsonify(ok=ok), 200 if ok else 409

@app.post("/api/start")
def start():
    with lock:
        ok = knee.start()
    return jsonify(ok=ok), 200 if ok else 409

@app.post("/api/stop")
def stop():
    with lock:
        if knee.running:
            knee.running = False
            database.save(round(time.time() - knee.started), knee.rom(), knee.count)
    return jsonify(ok=True)

@app.get("/api/history")
def history():
    return jsonify(database.history())

@app.post("/api/xray")
def xray():
    file = request.files.get("image")
    if file is None:
        return jsonify(error="Choose an X-ray image."), 400
    try:
        image = Image.open(file.stream)
        image.load()
    except OSError:
        return jsonify(error="This file is not a readable image."), 400
    try:
        return jsonify(predict(image))
    except Exception as error:
        app.logger.exception("X-ray prediction failed")
        return jsonify(error=str(error)), 500

if __name__ == "__main__":
    threading.Thread(target=read_forever, args=(PORT, on_values), daemon=True).start()
    app.run(port=5000)
