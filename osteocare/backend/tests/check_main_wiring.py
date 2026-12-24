"""Imports app/main.py against a tiny FastAPI stub and calls every route function and dependency directly.
Catches typos/wiring mistakes when FastAPI is not installed. It is NOT a substitute for contract_test.py on the real server."""
import asyncio, os, sys, tempfile, types, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
os.environ['OSTEOCARE_DB'] = os.path.join(tempfile.mkdtemp(), 'w.db')
os.environ['OSTEOCARE_SETUP_CODE'] = 'WIRE1234'
routes = {}
class FastAPI:
    def __init__(self, **kw): self.mounts = []
    def _reg(self, method):
        def deco(path, **kw):
            def wrap(fn): routes[(method, path)] = (fn, kw); return fn
            return wrap
        return deco
    def __getattr__(self, n):
        if n in ('get', 'post', 'put', 'delete'): return self._reg(n.upper())
        if n == 'websocket': return self._reg('WS')
        if n in ('exception_handler', 'middleware'): return lambda *_a, **_k: (lambda fn: fn)
        raise AttributeError(n)
    def mount(self, path, app, name=None): self.mounts.append(path)
class HTTPException(Exception):
    def __init__(self, status_code, detail=None): self.status_code = status_code
mod = types.ModuleType('fastapi'); mod.FastAPI = FastAPI; mod.Body = lambda *a, **k: None; mod.Depends = lambda f=None: f
mod.HTTPException = HTTPException; mod.Request = object; mod.WebSocket = object; mod.Response = object
sys.modules['fastapi'] = mod
r = types.ModuleType('fastapi.responses'); r.FileResponse = lambda p: ('file', p); r.JSONResponse = lambda b, status_code=200: (status_code, b); sys.modules['fastapi.responses'] = r
s = types.ModuleType('fastapi.staticfiles'); s.StaticFiles = lambda directory: ('static', directory); sys.modules['fastapi.staticfiles'] = s

from app import main, db, auth
class URL: scheme = 'http'
class Req:
    def __init__(self, cookies=None, headers=None, method='GET', host='127.0.0.1'):
        self.cookies, self.headers, self.method, self.url = cookies or {}, headers or {}, method, URL()
        self.client = types.SimpleNamespace(host=host)
        self.url.path = '/api/x'
class Resp:
    def __init__(self): self.set, self.deleted = [], []
    def set_cookie(self, *a, **k): self.set.append((a, k))
    def delete_cookie(self, *a, **k): self.deleted.append((a, k))
class WS:
    def __init__(self, cookies=None, headers=None): self.cookies, self.headers = cookies or {}, headers or {'host': 'x'}

asyncio.run(main.lifespan(main.app).__aenter__())      # startup creates the schema and prints the setup code
R = lambda m, p: routes[(m, p)][0]
ok = []
def check(n, c, info=''): ok.append(bool(c)); print(('PASS ' if c else 'FAIL ') + n + (f'   [{info}]' if info and not c else ''))
def raises(fn, *a, status=None, code=None):
    try: fn(*a)
    except main.ApiError as e: return (status is None or e.status == status) and (code is None or e.code == code)
    return False

check('all expected routes registered', {k for k in routes} >= {('GET', '/api/health'), ('GET', '/api/auth/status'), ('POST', '/api/auth/setup'),
      ('POST', '/api/auth/login'), ('POST', '/api/auth/logout'), ('GET', '/api/auth/me'), ('POST', '/api/auth/password'),
      ('GET', '/api/users'), ('POST', '/api/users'), ('PUT', '/api/users/{uid}'), ('POST', '/api/users/{uid}/reset-password'), ('GET', '/api/audit'),
      ('GET', '/api/patients'), ('POST', '/api/patients'), ('GET', '/api/patients/{pid}'), ('PUT', '/api/patients/{pid}'),
      ('DELETE', '/api/patients/{pid}'), ('POST', '/api/patients/{pid}/screenings'), ('POST', '/api/import'),
      ('GET', '/api/device'), ('WS', '/ws/ingest'), ('WS', '/ws/device'), ('GET', '/'), ('GET', '/{page}.html')})
check('create routes answer 201', all(routes[k][1].get('status_code') == 201 for k in [('POST', '/api/patients'), ('POST', '/api/patients/{pid}/screenings'), ('POST', '/api/users')]))
check('static mounts exist only for public dirs', set(main.app.mounts) <= {'/css', '/js', '/vendor', '/assets'} and '/js' in main.app.mounts)
check('health + status say setup is needed', R('GET', '/api/health')()['service'] == 'osteocare' and R('GET', '/api/auth/status')() == {'setupRequired': True})

# --- dependencies with no / bad cookie
check('no cookie -> 401 auth_required', raises(main.user, Req(), status=401, code='auth_required'))
check('junk cookie -> 401', raises(main.admin, Req(cookies={'oc_session': 'junk'}), status=401))

# --- first-run setup
resp = Resp()
bad = raises(R('POST', '/api/auth/setup'), Req(), resp, dict(setupCode='NOPE', username='boss', fullName='Boss', password='correct-horse-77'), status=403)
check('setup with a wrong code -> 403, no cookie', bad and not resp.set)
a = R('POST', '/api/auth/setup')(Req(), resp, dict(setupCode='wire1234', username='boss', fullName='The Boss', password='correct-horse-77'))
(args, kw) = resp.set[0]
check('setup returns admin and sets a safe cookie', a['role'] == 'admin' and args[0] == 'oc_session' and kw['httponly'] is True and kw['samesite'] == 'strict' and kw['path'] == '/' and kw['secure'] is False)
check('status no longer asks for setup', R('GET', '/api/auth/status')() == {'setupRequired': False})
check('setup cannot be repeated', raises(R('POST', '/api/auth/setup'), Req(), Resp(), dict(setupCode='WIRE1234', username='b2', fullName='B', password='correct-horse-77'), status=409))
atok = resp.set[0][0][1]
areq = Req(cookies={'oc_session': atok})
check('cookie works: me / user / admin', main.user(areq)['username'] == 'boss' and main.admin(areq)['role'] == 'admin' and 'token' not in R('GET', '/api/auth/me')(main.user_any(areq)))
sec = Req(headers={'x-forwarded-proto': 'https'}); rr = Resp(); main._set_cookie(rr, sec, 'abc')
check('cookie is Secure behind https', rr.set[0][1]['secure'] is True)

# --- login / logout
resp = Resp()
check('wrong password -> 401', raises(R('POST', '/api/auth/login'), Req(), resp, dict(username='boss', password='nope-nope-nope'), status=401) and not resp.set)
u = R('POST', '/api/auth/login')(Req(), resp, dict(username='boss', password='correct-horse-77'))
check('login sets cookie, returns user', u['username'] == 'boss' and resp.set and 'password' not in str(u).lower().replace('mustchange', ''))
resp2 = Resp(); R('POST', '/api/auth/logout')(Req(cookies={'oc_session': resp.set[0][0][1]}), resp2)
check('logout clears cookie and ends the session', resp2.deleted and raises(main.user, Req(cookies={'oc_session': resp.set[0][0][1]}), status=401))
resp3 = Resp(); check('logout while signed out is harmless', R('POST', '/api/auth/logout')(Req(), resp3) == {'ok': True})

# --- admin: accounts
made = R('POST', '/api/users')(Req(), dict(username='dr.rao', fullName='Dr Rao', role='doctor'), main.admin(areq))
check('create account -> temp password', made['user']['role'] == 'doctor' and len(made['tempPassword']) == 14)
dresp = Resp(); R('POST', '/api/auth/login')(Req(), dresp, dict(username='dr.rao', password=made['tempPassword']))
dreq = Req(cookies={'oc_session': dresp.set[0][0][1]})
check('doctor must change the temporary password first', raises(main.user, dreq, status=403, code='password_change_required') and main.user_any(dreq)['mustChange'])
check('wrong current password is refused', raises(R('POST', '/api/auth/password'), Req(), dict(current='x', new='another-good-pass-9'), main.user_any(dreq), status=422))
R('POST', '/api/auth/password')(Req(), dict(current=made['tempPassword'], new='another-good-pass-9'), main.user_any(dreq))
doc = main.user(dreq); check('after the change the doctor can work', doc['role'] == 'doctor' and not doc['mustChange'])
check('doctor cannot use admin routes', raises(main.admin, dreq, status=403, code='forbidden'))
check('admin lists users', [x['username'] for x in R('GET', '/api/users')(main.admin(areq))] == ['boss', 'dr.rao'])
did = made['user']['id']
check('admin updates a user', R('PUT', '/api/users/{uid}')(did, Req(), dict(fullName='Dr R. Rao'), main.admin(areq))['fullName'] == 'Dr R. Rao')
check('cannot disable yourself', raises(R('PUT', '/api/users/{uid}'), a['id'], Req(), dict(active=False), main.admin(areq), status=400))
rp = R('POST', '/api/users/{uid}/reset-password')(did, Req(), main.admin(areq))
check('reset password ends the doctor session', rp['tempPassword'] and raises(main.user, dreq, status=401))
R('POST', '/api/auth/login')(Req(), dresp, dict(username='dr.rao', password=rp['tempPassword']))
dreq = Req(cookies={'oc_session': dresp.set[-1][0][1]})
R('POST', '/api/auth/password')(Req(), dict(current=rp['tempPassword'], new='yet-another-pass-1'), main.user_any(dreq))
doc = main.user(dreq)

# --- patient data with roles
GOOD = dict(name='Wire Test', age=50, sex='Male', consent=True)
SCR = dict(source='simulated', level='low', label='Low', flags=[], rec='', f=dict(rom=1, peak=1, cadence=1, symmetry=1, duration=1))
p = R('POST', '/api/patients')(Req(), GOOD, doc); check('doctor registers a patient -> OC-0001, createdBy shown', p['id'] == 'OC-0001' and p['createdBy'] == 'Dr R. Rao')
check('list/get', len(R('GET', '/api/patients')(doc)) == 1 and R('GET', '/api/patients/{pid}')('OC-0001', doc)['name'] == 'Wire Test')
check('update', R('PUT', '/api/patients/{pid}')('OC-0001', Req(), {**GOOD, 'age': 51}, doc)['age'] == 51)
check('screening', R('POST', '/api/patients/{pid}/screenings')('OC-0001', Req(), SCR, doc)['level'] == 'low')
check('import', R('POST', '/api/import')(Req(), [{'id': 'OC-0009', 'name': 'Imp Orted', 'age': 33}], doc)['imported'][0]['to'] == 'OC-0009')
check('device status needs sign-in and works', 'accepted' in R('GET', '/api/device')(doc))
check('doctor cannot delete (admin dependency)', raises(main.admin, dreq, status=403))
check('admin deletes', R('DELETE', '/api/patients/{pid}')('OC-0001', Req(), main.admin(areq)) == {'deleted': 'OC-0001'})
check('missing patient -> 404', raises(R('GET', '/api/patients/{pid}'), 'OC-0001', doc, status=404))
aud = R('GET', '/api/audit')(100, 0, '', main.admin(areq))
acts = [i['action'] for i in aud['items']]
check('audit has the important events', {'setup', 'login', 'login_failed', 'logout', 'user_created', 'password_changed', 'password_reset', 'user_updated',
      'patient_created', 'patient_updated', 'screening_added', 'patients_imported', 'patient_deleted'} <= set(acts), set(acts))
check('audit filter works', {i['action'] for i in R('GET', '/api/audit')(100, 0, 'logout', main.admin(areq))['items']} == {'logout'})
check('audit holds no patient name', 'Wire Test' not in str(aud) and 'Imp Orted' not in str(aud))

# --- websocket viewer gate, origin check, error handler, pages
check('ws viewer: no cookie denied', main._viewer_allowed(WS()) is False)
check('ws viewer: signed-in user allowed', main._viewer_allowed(WS(cookies={'oc_session': dresp.set[-1][0][1]}, headers={'host': 'x'})) is True)
check('ws viewer: foreign Origin denied', main._viewer_allowed(WS(cookies={'oc_session': dresp.set[-1][0][1]}, headers={'host': 'x', 'origin': 'http://evil.example'})) is False)
class Nxt:
    headers = {}
async def call_next(request): return Nxt()
cross = Req(method='POST', headers={'origin': 'http://evil.example', 'host': '127.0.0.1:8000'})
check('cross-site write refused (403)', asyncio.run(main.security_headers(cross, call_next))[0] == 403)
same = Req(method='POST', headers={'origin': 'http://127.0.0.1:8000', 'host': '127.0.0.1:8000'}); same.url.path = '/api/patients'
res = asyncio.run(main.security_headers(same, call_next))
check('same-site write passes, headers added', res.headers.get('X-Frame-Options') == 'DENY' and res.headers.get('Cache-Control') == 'no-store')
check('error handler includes code', asyncio.run(main.api_error_handler(None, main.ApiError(401, 'x', code='auth_required'))) == (401, {'error': 'x', 'errors': {}, 'code': 'auth_required'}))
check('error handler without code', asyncio.run(main.api_error_handler(None, main.ApiError(422, 'bad', {'age': 'x'}))) == (422, {'error': 'bad', 'errors': {'age': 'x'}}))
check('page route serves known pages, 404s others', R('GET', '/{page}.html')('login')[0] == 'file' and R('GET', '/{page}.html')('admin')[0] == 'file')
try: R('GET', '/{page}.html')('backend'); check('unknown page 404', False)
except HTTPException as e: check('unknown page 404', e.status_code == 404)
check('home serves index.html', R('GET', '/')()[1].endswith('index.html') and pathlib.Path(R('GET', '/')()[1]).is_file())
print(f'\n{sum(ok)}/{len(ok)} passed'); sys.exit(0 if all(ok) else 1)
