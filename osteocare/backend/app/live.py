"""Live sensor state (from live-monitor v2). Sessions are saved in the OsteoCare database."""
import math
import os
import threading
import time

from .knee_angle import Knee

knee, lock = Knee(), threading.Lock()
current = {'patient': None}


def on_values(values):
    with lock:
        knee.process(values)


DEMO = os.environ.get('ESP_PORT', '').lower() == 'demo'


def fake_forever():
    """No hardware: still while idle (so Calibrate works), bending while a session runs."""
    while True:
        t = time.time() - knee.started if knee.running else 0
        a = math.radians(35 - 35 * math.cos(math.pi * t / 2))
        w = math.radians(35) * math.pi / 2 * math.sin(math.pi * t / 2)
        on_values([9.81, 0, 0, 0, 0, 0, 9.81 * math.cos(a), 0, -9.81 * math.sin(a), 0, -w, 0])
        time.sleep(0.02)


def start_reader():
    if DEMO:
        threading.Thread(target=fake_forever, daemon=True).start()
        return
    try:
        from .serial_reader import read_forever
    except ImportError:
        print('pyserial is not installed: the sensor will not be read.')
        return
    threading.Thread(target=read_forever, args=(os.environ.get('ESP_PORT', 'COM7'), on_values), daemon=True).start()


def snapshot():
    with lock:
        ok = knee.connected()
        last = knee.raw[-1] if ok else None
        state = None
        if ok:
            try:
                from .features import movement
                state = movement(knee.raw)
            except ImportError:
                pass
        return dict(demo=DEMO, connected=ok, calibrated=knee.zero is not None, running=knee.running, angle=knee.angle,
                    speed=knee.speed, hz=round(knee.hz), min=knee.min, max=knee.max, rom=knee.rom(),
                    count=None if knee.zero is None else knee.count,
                    accel=last[6:9] if ok else None, gyro=last[9:] if ok else None, state=state)
