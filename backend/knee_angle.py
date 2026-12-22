"""Knee angle, range of motion and repetition count."""
import math
import time
from collections import deque

def wrap(a):
    return (a + 180) % 360 - 180

class Knee:
    def __init__(self):
        self.raw = deque(maxlen=100)   # last 2 s at 50 Hz
        self.last = self.speed = self.hz = self.started = 0
        self.tilt = self.zero = self.angle = None
        self.bias = [0, 0]
        self.running = False
        self.reset()

    def reset(self):
        self.min = self.max = None
        self.count, self.up = 0, False

    def connected(self):
        return time.time() - self.last < 1

    def process(self, v):
        now = time.time()
        dt = now - self.last
        acc = [math.degrees(math.atan2(v[i + 2], v[i])) for i in (0, 6)]   # thigh, shank
        rate = [math.degrees(v[i + 4]) - b for i, b in zip((0, 6), self.bias)]
        if self.tilt is None or dt > 0.5:
            self.tilt = acc
        else:   # complementary filter
            self.tilt = [wrap(t + r * dt + 0.02 * wrap(a - (t + r * dt)))
                         for t, r, a in zip(self.tilt, rate, acc)]
            self.hz = 0.95 * self.hz + 0.05 / max(dt, 0.001)
        self.last = now
        self.raw.append(v)
        self.speed = abs(rate[0] - rate[1])
        if self.zero is None:
            return
        self.angle = a = abs(wrap(self.tilt[0] - self.tilt[1] - self.zero))
        if self.running:
            self.min = a if self.min is None else min(self.min, a)
            self.max = a if self.max is None else max(self.max, a)
            if a > 50:
                self.up = True
            elif a < 20 and self.up:
                self.up = False
                self.count += 1

    def calibrate(self):
        if not self.connected() or len(self.raw) < 100:
            return False
        bias = [sum(math.degrees(r[i]) for r in self.raw) / len(self.raw) for i in (4, 10)]
        if any(abs(b) > 15 for b in bias):   # leg was moving
            return False
        self.bias = bias
        self.zero = wrap(self.tilt[0] - self.tilt[1])
        return True

    def start(self):
        if not self.connected() or self.zero is None:
            return False
        self.reset()
        self.running, self.started = True, time.time()
        return True

    def rom(self):
        return None if self.min is None else self.max - self.min
