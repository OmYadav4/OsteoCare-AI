"""OsteoCare AI backend (FastAPI). Routes are thin: all logic lives in services.py / auth.py / validation.py / realtime.py.
Serves the frontend too, so one process on one port does everything: http://127.0.0.1:8000

Who may do what
  not signed in : the home page, Help, the login page (and nothing that touches patient data)
  doctor        : register patients, edit details, save screenings, import browser records, watch the live monitor
  admin         : everything a doctor can, plus delete patients, manage accounts and read the audit log"""
import asyncio
import hmac
import io
import os
import pathlib
import time
from contextlib import asynccontextmanager
from urllib.parse import urlparse

from fastapi import Body, Depends, FastAPI, HTTPException, Request, Response, WebSocket
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from . import auth, db, live, services
from .errors import ApiError
from .realtime import Hub, serve_device, serve_viewer

VERSION = '0.2.0'
FRONT = pathlib.Path(__file__).resolve().parents[2]          # the folder holding index.html
PAGES = {'index', 'register', 'monitor', 'analysis', 'dashboard', 'help', 'login', 'admin', 'patient', 'gaitvision'}
STATIC_DIRS = ('css', 'js', 'vendor', 'assets')              # only these are public; backend/, tests/, tools/ and the database are not
DEVICE_KEY = os.environ.get('OSTEOCARE_DEVICE_KEY', '')       # if set, the ESP32 must connect to /ws/ingest?key=...
COOKIE = 'oc_session'
hub = Hub()


@asynccontextmanager
async def lifespan(app):
    db.init_db()
    with db.session() as con:
        if auth.needs_setup(con):
            print('\n' + '=' * 62 +
                  '\n  FIRST RUN: no accounts exist yet.\n'
                  '  Open the website, then enter this setup code to create the\n'
                  '  administrator account:   %s\n' % auth.setup_code() +
                  '=' * 62 + '\n', flush=True)
    live.start_reader()
    yield


app = FastAPI(title='OsteoCare AI', version=VERSION, lifespan=lifespan)


@app.exception_handler(ApiError)
async def api_error_handler(request: Request, exc: ApiError):
    body = {'error': exc.message, 'errors': exc.errors}
    if exc.code:
        body['code'] = exc.code
    return JSONResponse(body, status_code=exc.status)


@app.middleware('http')
async def security_headers(request: Request, call_next):
    # A browser sends an Origin header on cross-site writes. A write that comes from another site is refused.
    if request.method not in ('GET', 'HEAD', 'OPTIONS'):
        origin = request.headers.get('origin')
        if origin and urlparse(origin).netloc != request.headers.get('host', ''):
            return JSONResponse({'error': 'Requests from other websites are not allowed.', 'errors': {}}, status_code=403)
    resp = await call_next(request)
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['X-Frame-Options'] = 'DENY'
    resp.headers['Referrer-Policy'] = 'no-referrer'
    if request.url.path.startswith('/api/'):
        resp.headers['Cache-Control'] = 'no-store'
    else:
        resp.headers['Cache-Control'] = 'no-cache'      # pages, scripts, styles: the browser re-checks (ETag) every time, so an update is never half old / half new
    return resp


# ------------------------------------------------------------ who is calling
def _ip(request):
    return request.client.host if request.client else ''


def _secure_cookie(request):
    return (os.environ.get('OSTEOCARE_SECURE_COOKIES') == '1' or request.url.scheme == 'https'
            or request.headers.get('x-forwarded-proto') == 'https')


def _current(request, allow_must_change=False):
    token = request.cookies.get(COOKIE)
    with db.session() as con:
        u = auth.user_for_session(con, token)
    if not u:
        raise ApiError(401, 'Please sign in.', code='auth_required')
    if u['mustChange'] and not allow_must_change:
        raise ApiError(403, 'Please choose a new password before continuing.', code='password_change_required')
    u['token'] = token
    return u


def user(request: Request):
    """Any signed-in user (after any forced password change)."""
    return _current(request)


def user_any(request: Request):
    """Any signed-in user, including one who still has to change a temporary password."""
    return _current(request, allow_must_change=True)


def admin(request: Request):
    u = _current(request)
    if u['role'] != 'admin':
        raise ApiError(403, 'Only an administrator can do this.', code='forbidden')
    return u


def _public(u):
    return {k: v for k, v in u.items() if k != 'token'}


def _set_cookie(response, request, token):
    # HttpOnly: page scripts cannot read it. SameSite=Strict: other sites cannot make the browser send it.
    # No max-age: it is a browser-session cookie. The server enforces its own time limits as well.
    response.set_cookie(COOKIE, token, httponly=True, samesite='strict', secure=_secure_cookie(request), path='/')


# ------------------------------------------------------------------ API: public
@app.get('/api/health')
def health():
    return {'ok': True, 'service': 'osteocare', 'version': VERSION}


@app.get('/api/auth/status')
def auth_status():
    with db.session() as con:
        return {'setupRequired': auth.needs_setup(con)}


@app.post('/api/auth/setup')
def auth_setup(request: Request, response: Response, body: dict = Body(...)):
    with db.session() as con:
        u, token = auth.create_first_admin(con, body.get('setupCode'), body.get('username'), body.get('fullName'),
                                           body.get('password'), _ip(request))
    _set_cookie(response, request, token)
    return u


@app.post('/api/auth/login')
def auth_login(request: Request, response: Response, body: dict = Body(...)):
    with db.session() as con:
        u, token = auth.login(con, body.get('username'), body.get('password'), _ip(request))
    _set_cookie(response, request, token)
    return u


@app.post('/api/auth/logout')
def auth_logout(request: Request, response: Response):
    token = request.cookies.get(COOKIE)
    with db.session() as con:
        u = auth.user_for_session(con, token)
        auth.logout(con, u, token, _ip(request))
    response.delete_cookie(COOKIE, path='/')
    return {'ok': True}


@app.get('/api/auth/me')
def auth_me(u: dict = Depends(user_any)):
    return _public(u)


@app.post('/api/auth/password')
def auth_password(request: Request, body: dict = Body(...), u: dict = Depends(user_any)):
    with db.session() as con:
        return auth.change_password(con, u, body.get('current'), body.get('new'), u['token'], _ip(request))


# ------------------------------------------------------------ API: admin only
@app.get('/api/users')
def users_list(a: dict = Depends(admin)):
    with db.session() as con:
        return auth.list_users(con)


@app.post('/api/users', status_code=201)
def users_create(request: Request, body: dict = Body(...), a: dict = Depends(admin)):
    with db.session() as con:
        return auth.create_user(con, a, body, _ip(request))


@app.put('/api/users/{uid}')
def users_update(uid: int, request: Request, body: dict = Body(...), a: dict = Depends(admin)):
    with db.session() as con:
        return auth.update_user(con, a, uid, body, _ip(request))


@app.post('/api/users/{uid}/reset-password')
def users_reset_password(uid: int, request: Request, a: dict = Depends(admin)):
    with db.session() as con:
        return auth.reset_password(con, a, uid, _ip(request))


@app.get('/api/audit')
def audit_list(limit: int = 100, before: int = 0, action: str = '', a: dict = Depends(admin)):
    with db.session() as con:
        return auth.list_audit(con, limit, before or None, action or None)


# -------------------------------------------------------- API: patient data
@app.get('/api/patients')
def patients_list(u: dict = Depends(user)):
    with db.session() as con:
        return services.list_patients(con)


@app.post('/api/patients', status_code=201)
def patients_create(request: Request, body: dict = Body(...), u: dict = Depends(user)):
    with db.session() as con:
        p = services.create_patient(con, body, u['id'])
        auth.audit(con, u, 'patient_created', p['id'], '', _ip(request))
        return p


@app.get('/api/patients/{pid}')
def patients_get(pid: str, u: dict = Depends(user)):
    with db.session() as con:
        return services.get_patient(con, pid)


@app.put('/api/patients/{pid}')
def patients_update(pid: str, request: Request, body: dict = Body(...), u: dict = Depends(user)):
    with db.session() as con:
        p = services.update_patient(con, pid, body)
        auth.audit(con, u, 'patient_updated', pid, '', _ip(request))
        return p


@app.delete('/api/patients/{pid}')
def patients_delete(pid: str, request: Request, a: dict = Depends(admin)):
    with db.session() as con:
        out = services.delete_patient(con, pid)
        auth.audit(con, a, 'patient_deleted', pid, '', _ip(request))
        return out


@app.post('/api/patients/{pid}/screenings', status_code=201)
def screenings_add(pid: str, request: Request, body: dict = Body(...), u: dict = Depends(user)):
    with db.session() as con:
        s = services.add_screening(con, pid, body, u['id'])
        auth.audit(con, u, 'screening_added', pid, f"{s['level']} ({s['source']})", _ip(request))
        return s


@app.post('/api/import')
def import_patients(request: Request, body: list = Body(...), u: dict = Depends(user)):
    with db.session() as con:
        out = services.import_legacy(con, body, u['id'])
        auth.audit(con, u, 'patients_imported', '', f"{len(out['imported'])} imported, {len(out['skipped'])} skipped", _ip(request))
        return out


@app.get('/api/device')
def device_status(u: dict = Depends(user)):
    return hub.status()


# ------------------------------------------------------------ WebSockets
def _viewer_allowed(ws):
    """Only a signed-in user may watch the live data, and only from this site's own pages."""
    origin = ws.headers.get('origin')
    if origin and urlparse(origin).netloc != ws.headers.get('host', ''):
        return False
    with db.session() as con:
        u = auth.user_for_session(con, ws.cookies.get(COOKIE))
    return bool(u) and not u['mustChange']


@app.websocket('/ws/ingest')
async def ws_ingest(ws: WebSocket):
    """The ESP32 connects here and sends JSON packets."""
    if DEVICE_KEY and not hmac.compare_digest(ws.query_params.get('key', ''), DEVICE_KEY):
        await ws.close(code=4401)
        return
    await ws.accept()
    await serve_device(ws, hub)


@app.websocket('/ws/device')
async def ws_device(ws: WebSocket):
    """Browsers (the live monitor page) connect here and receive validated packets."""
    if not _viewer_allowed(ws):
        await ws.close(code=4401)
        return
    await ws.accept()
    await serve_viewer(ws, hub)


# ------------------------------------------------------------ knee sensor
@app.get('/api/live/data')
def live_data():                     # view only, open to visitors: sensor values, no patient details
    return live.snapshot()


@app.post('/api/live/calibrate')
def live_calibrate(u: dict = Depends(user)):
    with live.lock:
        if live.knee.running or not live.knee.calibrate():
            raise ApiError(409, 'Calibration failed. Stand still and try again.')
    return {'ok': True}


@app.post('/api/live/start')
def live_start(body: dict = Body(...), u: dict = Depends(user)):
    with db.session() as con:
        if not con.execute('SELECT 1 FROM patients WHERE id=?', (str(body.get('patientId')),)).fetchone():
            raise ApiError(404, 'Patient not found.')
    with live.lock:
        if live.knee.running or not live.knee.start():
            raise ApiError(409, 'Sensor is busy, disconnected or not calibrated.')
        live.current['patient'] = str(body['patientId'])
    return {'ok': True}


@app.post('/api/live/stop')
def live_stop(u: dict = Depends(user)):
    k = live.knee
    with live.lock:
        if not k.running:
            return {'saved': False}
        k.running = False
        row = (live.current['patient'], round(time.time() - k.started), k.rom(), k.count, int(live.DEMO))
    with db.session() as con:
        con.execute('INSERT INTO knee_sessions(patient_id,duration,rom,count,demo) VALUES(?,?,?,?,?)', row)
    return {'saved': True}


@app.get('/api/live/sessions')
def live_sessions(u: dict = Depends(user)):
    with db.session() as con:
        return [dict(r) for r in con.execute('SELECT s.*, p.name FROM knee_sessions s JOIN patients p ON p.id=s.patient_id ORDER BY s.id DESC LIMIT 50')]


# ------------------------------------------------------------ knee X-ray model
def _run_xray(data):
    try:
        from PIL import Image
        from .xray.predict import predict
    except ImportError:
        raise ApiError(503, 'X-ray packages are not installed on the server.')
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except Exception:
        raise ApiError(400, 'This file is not a readable image.')
    try:
        return predict(image)
    except Exception as error:
        print('X-ray prediction failed:', repr(error))
        raise ApiError(500, 'The model could not analyze this image. See the server terminal.')


@app.post('/api/xray')
async def xray(request: Request, u: dict = Depends(user)):
    data = bytearray()
    async for chunk in request.stream():
        data.extend(chunk)
        if len(data) > 8 * 1024 * 1024:
            raise ApiError(413, 'The image must be 8 MB or smaller.')
    pid = request.query_params.get('patient', '')
    with db.session() as con:
        if pid and not con.execute('SELECT 1 FROM patients WHERE id=?', (pid,)).fetchone():
            raise ApiError(404, 'Patient not found.')
    out = await asyncio.to_thread(_run_xray, bytes(data))
    if pid:
        with db.session() as con:
            con.execute('INSERT INTO xray_results(patient_id,grade,confidence) VALUES(?,?,?)',
                        (pid, out['prediction'], out['probabilities'][out['prediction']]))
    out['saved'] = bool(pid)
    return out


@app.get('/api/xray/results')
def xray_results(u: dict = Depends(user)):
    with db.session() as con:
        return [dict(r) for r in con.execute('SELECT x.*, p.name FROM xray_results x JOIN patients p ON p.id=x.patient_id ORDER BY x.id DESC LIMIT 50')]


# --------------------------------------------------------------- frontend
for _d in STATIC_DIRS:
    if (FRONT / _d).is_dir():
        app.mount('/' + _d, StaticFiles(directory=str(FRONT / _d)), name=_d)


@app.get('/')
def home():
    return FileResponse(str(FRONT / 'index.html'))


@app.get('/{page}.html')
def page(page: str):
    if page not in PAGES or not (FRONT / (page + '.html')).is_file():
        raise HTTPException(status_code=404, detail='Not found')
    return FileResponse(str(FRONT / (page + '.html')))
