"""Relay between the ESP32 (sends packets) and browsers (watch the live monitor).
The relay functions take any object with receive()/send_text(), so they are tested here without a web framework."""
import asyncio
import json
import time

from .validation import clean_packet

MAX_MESSAGE = 2048          # bytes of text per packet; real packets are ~150


class Hub:
    def __init__(self, queue_size=200):
        self.queue_size = queue_size
        self._viewers = set()
        self.devices = 0
        self.accepted = 0
        self.rejected = 0
        self._last = None

    def subscribe(self):
        q = asyncio.Queue(self.queue_size)
        self._viewers.add(q)
        return q

    def unsubscribe(self, q):
        self._viewers.discard(q)

    def ingest(self, text):
        """Validate one packet from a device and pass it to every viewer. Returns True if it was accepted."""
        pkt = None
        if isinstance(text, str) and len(text) <= MAX_MESSAGE:
            try:
                pkt = clean_packet(json.loads(text))
            except ValueError:
                pkt = None
        if pkt is None:
            self.rejected += 1
            return False
        self.accepted += 1
        self._last = time.monotonic()
        out = json.dumps(pkt, separators=(',', ':'))
        for q in list(self._viewers):
            if q.full():
                q.get_nowait()          # a slow viewer misses old packets, never blocks the device
            q.put_nowait(out)
        return True

    def status(self):
        age = None if self._last is None else round(time.monotonic() - self._last, 2)
        return {'devices': self.devices, 'viewers': len(self._viewers), 'lastPacketAgeSec': age,
                'accepted': self.accepted, 'rejected': self.rejected}


async def serve_device(ws, hub):
    """Read packets from a connected device until it disconnects."""
    hub.devices += 1
    try:
        while True:
            msg = await ws.receive()
            if msg.get('type') == 'websocket.disconnect':
                break
            if msg.get('text') is not None:
                hub.ingest(msg['text'])
    finally:
        hub.devices -= 1


async def serve_viewer(ws, hub):
    """Send every relayed packet to one browser until it disconnects."""
    q = hub.subscribe()

    async def watch_close():
        try:
            while True:
                if (await ws.receive()).get('type') == 'websocket.disconnect':
                    return
        except Exception:
            return

    closer = asyncio.ensure_future(watch_close())
    getter = None
    try:
        while not closer.done():
            getter = asyncio.ensure_future(q.get())
            done, _ = await asyncio.wait({getter, closer}, return_when=asyncio.FIRST_COMPLETED)
            if getter in done:
                await ws.send_text(getter.result())
            else:
                getter.cancel()
    finally:
        closer.cancel()
        if getter is not None and not getter.done():
            getter.cancel()
        hub.unsubscribe(q)
