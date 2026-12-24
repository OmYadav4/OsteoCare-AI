"""Start the server:  python3 run.py     (from the backend folder)
Environment: OSTEOCARE_HOST (default 127.0.0.1), OSTEOCARE_PORT (8000), OSTEOCARE_DB (database file),
OSTEOCARE_DEVICE_KEY (password the ESP32 must send), OSTEOCARE_SETUP_CODE (fixed first-run code, for tests),
OSTEOCARE_SECURE_COOKIES=1 (when you serve it over HTTPS)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uvicorn  # noqa: E402

host = os.environ.get('OSTEOCARE_HOST', '127.0.0.1')
port = int(os.environ.get('OSTEOCARE_PORT', '8000'))
if host not in ('127.0.0.1', 'localhost', '::1'):
    print('\n  NOTE: listening on %s, so other computers on the network can reach this server.\n'
          '  - Sign-in protects patient data, but traffic is NOT encrypted. Put it behind HTTPS (and set OSTEOCARE_SECURE_COOKIES=1)\n'
          '    before using real patient records.\n'
          '  - Set OSTEOCARE_DEVICE_KEY so only your ESP32 can feed the live monitor.\n' % host)
    if not os.environ.get('OSTEOCARE_DEVICE_KEY'):
        print('  WARNING: OSTEOCARE_DEVICE_KEY is not set, so anyone on the network can send fake sensor data.\n')
uvicorn.run('app.main:app', host=host, port=port)
