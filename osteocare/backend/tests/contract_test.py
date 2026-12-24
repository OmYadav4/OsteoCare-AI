"""API contract test. Runs against ANY running server (the real FastAPI app or the stdlib harness):
    OSTEOCARE_DB=/tmp/test.db OSTEOCARE_SETUP_CODE=TESTCODE python3 run.py     # terminal 1  (throwaway database, fixed setup code)
    OSTEOCARE_SETUP_CODE=TESTCODE python3 tests/contract_test.py http://127.0.0.1:8000     # terminal 2
On a fresh database it creates the test administrator through first-run setup. On a database that already has accounts, give it an
administrator: OSTEOCARE_TEST_ADMIN_USER / OSTEOCARE_TEST_ADMIN_PASSWORD. It creates test patients and deletes them again; the
test doctor accounts it creates are disabled at the end (accounts cannot be deleted). Use a throwaway database.
Standard library only (the WebSocket part runs if `websockets` is installed)."""
import http.cookiejar, json, os, sys, urllib.request, urllib.error

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ok_all = []
ADMIN_USER = os.environ.get('OSTEOCARE_TEST_ADMIN_USER', 'testadmin')
ADMIN_PW = os.environ.get('OSTEOCARE_TEST_ADMIN_PASSWORD', 'test-admin-pass-77')
SETUP_CODE = os.environ.get('OSTEOCARE_SETUP_CODE', 'TESTCODE')

def check(name, ok, info=''):
    ok_all.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'   [{info}]' if info and not ok else ''))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None

class Client:
    """One browser: keeps its own cookies."""
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar), NoRedirect)

    def call(self, method, path, body=None, raw=False, headers=None):
        data = None if body is None else json.dumps(body).encode()
        h = {'Content-Type': 'application/json'} if data else {}
        h.update(headers or {})
        req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
        try:
            r = self.opener.open(req, timeout=10); status, payload, hdr = r.status, r.read(), r.headers
        except urllib.error.HTTPError as e:
            status, payload, hdr = e.code, e.read(), e.headers
        if raw: return status, payload, hdr
        try: return status, json.loads(payload or b'null'), hdr
        except ValueError: return status, None, hdr

    def cookie_header(self):
        return '; '.join(f'{c.name}={c.value}' for c in self.jar)

admin = Client(); call = admin.call
anon = Client()

GOOD = dict(name='Contract Test', age=50, sex='Male', phone='', h=170, w=70, knee='Right', duration='', pain=None,
            symptoms=['Swelling'], history=[], notes='', consent=True)
SCR = dict(source='simulated', level='low', label='Low indicators', flags=[], rec='ok',
           f=dict(rom=50, peak=58, cadence=100, symmetry=5, strideCV=None, duration=30))
num = lambda pid: int(pid.split('-')[1])
made = []

s, j, h = call('GET', '/api/health')
check('health', s == 200 and j and j.get('ok') is True and j.get('service') == 'osteocare', (s, j))
check('API responses are not cacheable', 'no-store' in (h.get('Cache-Control') or ''))

s, st, _ = call('GET', '/api/auth/status')
check('auth status is public', s == 200 and 'setupRequired' in (st or {}), (s, st))
if st and st.get('setupRequired'):
    s, j, h = call('POST', '/api/auth/setup', {'setupCode': 'WRONG-CODE', 'username': ADMIN_USER, 'fullName': 'Test Admin', 'password': ADMIN_PW})
    check('setup with a wrong code -> 403 and still not set up', s == 403 and call('GET', '/api/auth/status')[1]['setupRequired'] is True, (s, j))
    s, j, h = call('POST', '/api/auth/setup', {'setupCode': SETUP_CODE, 'username': ADMIN_USER, 'fullName': 'Test Admin', 'password': 'short'})
    check('setup with a weak password -> 422 on password', s == 422 and 'password' in j.get('errors', {}), (s, j))
    s, j, h = call('POST', '/api/auth/setup', {'setupCode': SETUP_CODE, 'username': ADMIN_USER, 'fullName': 'Test Admin', 'password': ADMIN_PW})
    check('first-run setup creates the admin and signs in', s == 200 and j['role'] == 'admin' and 'oc_session=' in (h.get('Set-Cookie') or ''), (s, j))
    sc = h.get('Set-Cookie') or ''
    check('session cookie is HttpOnly and SameSite=Strict', 'httponly' in sc.lower() and 'samesite=strict' in sc.lower(), sc)
    s, j, _ = call('POST', '/api/auth/setup', {'setupCode': SETUP_CODE, 'username': 'second', 'fullName': 'Second', 'password': ADMIN_PW})
    check('setup cannot be run twice -> 409', s == 409, (s, j))
else:
    s, j, h = call('POST', '/api/auth/login', {'username': ADMIN_USER, 'password': ADMIN_PW})
    check('admin sign-in (existing database)', s == 200 and j['role'] == 'admin', (s, j))
s, me, _ = call('GET', '/api/auth/me')
check('me -> signed-in admin, no secrets in the reply', s == 200 and me['username'] == ADMIN_USER and 'token' not in me and 'password' not in json.dumps(me).lower().replace('mustchange', ''), (s, me))

s, a, _ = call('POST', '/api/patients', GOOD)
check('create -> 201 with ID, fields, consent', s == 201 and a['id'].startswith('OC-') and a['name'] == 'Contract Test' and a['consent'] is True and a['h'] == 170 and a['screenings'] == [], (s, a))
made.append(a['id'])
s, j, _ = call('POST', '/api/patients', {**GOOD, 'age': 0, 'sex': 'x', 'consent': False})
check('invalid -> 422 with per-field errors', s == 422 and {'age', 'sex', 'consent'} <= set(j.get('errors', {})) and j.get('error'), (s, j))
s, j, _ = call('POST', '/api/patients', {**GOOD, 'h': 10})
check('field key for height errors is "h"', s == 422 and 'h' in j['errors'], j)
s, j, _ = call('POST', '/api/patients', [1, 2])
check('non-object body rejected (4xx)', 400 <= s < 500, s)

s, b, _ = call('POST', '/api/patients', GOOD); made.append(b['id'])
check('IDs increase', num(b['id']) > num(a['id']), (a['id'], b['id']))
call('DELETE', '/api/patients/' + b['id']); made.remove(b['id'])
s, c, _ = call('POST', '/api/patients', GOOD); made.append(c['id'])
check('deleted ID is never reused', num(c['id']) > num(b['id']), (b['id'], c['id']))

s, g, _ = call('GET', '/api/patients/' + a['id'])
check('get one', s == 200 and g['id'] == a['id'])
s, j, _ = call('GET', '/api/patients/OC-9999999')
check('get missing -> 404', s == 404)
s, lst, _ = call('GET', '/api/patients')
check('list includes created patients', s == 200 and {a['id'], c['id']} <= {p['id'] for p in lst})

s, u, _ = call('PUT', '/api/patients/' + a['id'], {**GOOD, 'name': 'Renamed Person', 'age': 51})
check('update -> 200, consent kept', s == 200 and u['name'] == 'Renamed Person' and u['age'] == 51 and u['consent'] is True, (s, u))
s, j, _ = call('PUT', '/api/patients/OC-9999999', GOOD)
check('update missing -> 404', s == 404)

s, sc, _ = call('POST', f'/api/patients/{a["id"]}/screenings', {**SCR, 'date': '1999-01-01T00:00:00Z'})
check('add screening -> 201, server sets date', s == 201 and sc['level'] == 'low' and not sc['date'].startswith('1999') and sc['f']['rom'] == 50, (s, sc))
s, j, _ = call('POST', f'/api/patients/{a["id"]}/screenings', {**SCR, 'level': 'urgent'})
check('bad screening -> 422', s == 422 and 'level' in j['errors'], (s, j))
s, j, _ = call('POST', '/api/patients/OC-9999999/screenings', SCR)
check('screening for missing patient -> 404', s == 404)
s, g, _ = call('GET', '/api/patients/' + a['id'])
check('patient now has 1 screening', len(g['screenings']) == 1)

legacy = [{'id': 'OC-0001', 'name': 'Legacy Browser Person', 'age': '70', 'sex': 'Female', 'created': '2026-01-02T03:04:05.000Z', 'screenings': []}]
s, r, _ = call('POST', '/api/import', legacy)
check('import -> 200 with mapping', s == 200 and len(r['imported']) == 1, (s, r))
if s == 200 and r['imported']: made.append(r['imported'][0]['to'])
s, r2, _ = call('POST', '/api/import', legacy)
check('re-import is skipped, not duplicated', s == 200 and len(r2['imported']) == 0 and len(r2['skipped']) == 1, (s, r2))
s, j, _ = call('POST', '/api/import', {'not': 'a list'})
check('import with non-list -> 4xx', 400 <= s < 500, s)

s, j, _ = call('GET', '/api/device')
check('device status has counters', s == 200 and {'devices', 'viewers', 'accepted', 'rejected'} <= set(j or {}), (s, j))

# ---------------------------------------------------------------- sign-in, roles, audit
PW1, PW2 = 'doctor-first-pass-31', 'doctor-second-pass-42'
DOC = 'ct.doctor'
check('anonymous: patient list refused (401, auth_required)', anon.call('GET', '/api/patients')[0] == 401 and anon.call('GET', '/api/patients')[1].get('code') == 'auth_required')
check('anonymous: cannot register, screen, import, delete or read devices',
      all(anon.call(m, pth, b)[0] == 401 for m, pth, b in (('POST', '/api/patients', GOOD), ('POST', '/api/patients/OC-0001/screenings', SCR),
          ('POST', '/api/import', []), ('DELETE', '/api/patients/OC-0001', None), ('GET', '/api/device', None), ('GET', '/api/users', None), ('GET', '/api/audit', None))))
check('anonymous: login page and home are public', anon.call('GET', '/login.html', raw=True)[0] == 200 and anon.call('GET', '/', raw=True)[0] == 200)
s_, j_, _ = anon.call('POST', '/api/auth/login', {'username': ADMIN_USER, 'password': 'wrong-wrong-wrong'})
s2_, j2_, _ = anon.call('POST', '/api/auth/login', {'username': 'nobody.here', 'password': 'wrong-wrong-wrong'})
check('wrong password and unknown user get the same answer', s_ == s2_ == 401 and j_['error'] == j2_['error'], (j_, j2_))
check('junk session cookie is refused', Client().call('GET', '/api/patients', headers={'Cookie': 'oc_session=junk'})[0] == 401)

s, made_doc, _ = call('POST', '/api/users', {'username': DOC, 'fullName': 'Dr Contract', 'role': 'doctor'})
if s == 422:                                            # account left over from an earlier run on the same database
    check('(rerun on an old database) skipping account creation', True); made_doc = None
else:
    check('admin creates a doctor -> 201 with a one-time temporary password', s == 201 and made_doc['user']['role'] == 'doctor' and made_doc['user']['mustChange'] is True and len(made_doc['tempPassword']) >= 12, (s, made_doc))
s, lst, _ = call('GET', '/api/users')
check('admin lists accounts without any password data', s == 200 and any(u['username'] == DOC for u in lst) and 'password' not in json.dumps(lst).lower().replace('mustchange', ''), s)

if made_doc:
    doc = Client()
    s, j, h = doc.call('POST', '/api/auth/login', {'username': DOC.upper(), 'password': made_doc['tempPassword']})
    check('doctor signs in with the temporary password (user name ignores case)', s == 200 and j['mustChange'] is True, (s, j))
    s, j, _ = doc.call('GET', '/api/patients')
    check('temporary password: work is blocked until it is changed (403 password_change_required)', s == 403 and j.get('code') == 'password_change_required', (s, j))
    check('...but /me still works so the page can say why', doc.call('GET', '/api/auth/me')[0] == 200)
    s, j, _ = doc.call('POST', '/api/auth/password', {'current': made_doc['tempPassword'], 'new': 'short'})
    check('weak new password -> 422 on "password"', s == 422 and 'password' in j['errors'], (s, j))
    s, j, _ = doc.call('POST', '/api/auth/password', {'current': 'not-my-password', 'new': PW1})
    check('wrong current password -> 422 on "current"', s == 422 and 'current' in j['errors'], (s, j))
    s, j, _ = doc.call('POST', '/api/auth/password', {'current': made_doc['tempPassword'], 'new': PW1})
    check('password changed', s == 200, (s, j))
    s, dp, _ = doc.call('POST', '/api/patients', GOOD)
    check('doctor registers a patient; the record names the doctor', s == 201 and dp['createdBy'] == 'Dr Contract', (s, dp))
    if s == 201: made.append(dp['id'])
    s, seen, _ = doc.call('GET', '/api/patients')
    check('doctor sees every patient, including ones the admin registered', s == 200 and {a['id'], dp['id']} <= {x['id'] for x in seen}, s)
    check('doctor can edit details and save a screening',
          doc.call('PUT', '/api/patients/' + a['id'], {**GOOD, 'age': 52})[0] == 200 and doc.call('POST', f'/api/patients/{a["id"]}/screenings', SCR)[0] == 201)
    s, j, _ = doc.call('DELETE', '/api/patients/' + dp['id'])
    check('doctor cannot delete a patient (403 forbidden)', s == 403 and j.get('code') == 'forbidden', (s, j))
    check('doctor cannot list/create accounts, reset passwords or read the audit log',
          all(doc.call(m, pth, b)[0] == 403 for m, pth, b in (('GET', '/api/users', None), ('POST', '/api/users', {'username': 'sneaky1', 'fullName': 'X Y', 'role': 'admin'}),
              ('PUT', '/api/users/1', {'role': 'doctor'}), ('POST', '/api/users/1/reset-password', None), ('GET', '/api/audit', None))))
    check('doctor can read device status', doc.call('GET', '/api/device')[0] == 200)
    s, j, _ = doc.call('POST', '/api/patients', GOOD, headers={'Origin': 'http://evil.example'})
    check('write carrying a foreign Origin is refused (403)', s == 403, (s, j))
    s, j, _ = doc.call('POST', '/api/auth/logout')
    check('sign out ends the session: the same cookie no longer works', s == 200 and doc.call('GET', '/api/patients')[0] == 401)
    s, j, _ = Client().call('POST', '/api/auth/login', {'username': DOC, 'password': PW1})
    check('doctor signs in again with the chosen password', s == 200 and j['mustChange'] is False, (s, j))

    # lockout: five wrong passwords lock the account, even for the right password
    lock = Client()
    for _ in range(5): lock.call('POST', '/api/auth/login', {'username': DOC, 'password': 'wrong-wrong-wrong'})
    s, j, _ = lock.call('POST', '/api/auth/login', {'username': DOC, 'password': PW1})
    check('five wrong passwords lock the account (429, even for the right password)', s == 429 and j.get('code') == 'locked', (s, j))
    uid = made_doc['user']['id']
    s, rp, _ = call('POST', f'/api/users/{uid}/reset-password')
    check('admin reset gives a new temporary password and clears the lock', s == 200 and rp['tempPassword'] and Client().call('POST', '/api/auth/login', {'username': DOC, 'password': rp['tempPassword']})[0] == 200, (s, rp))
    check('admin cannot reset their own password this way', call('POST', f'/api/users/{me["id"]}/reset-password')[0] == 400)
    check('admin cannot disable themselves', call('PUT', f'/api/users/{me["id"]}', {'active': False})[0] == 400)
    off = Client(); off.call('POST', '/api/auth/login', {'username': DOC, 'password': rp['tempPassword']})
    s, j, _ = call('PUT', f'/api/users/{uid}', {'active': False})
    check('admin disables the doctor', s == 200 and j['active'] is False, (s, j))
    check('disabled account: open session ends at once', off.call('GET', '/api/auth/me')[0] == 401)
    s, j, _ = Client().call('POST', '/api/auth/login', {'username': DOC, 'password': rp['tempPassword']})
    check('disabled account cannot sign in (403 disabled)', s == 403 and j.get('code') == 'disabled', (s, j))

s, au, _ = call('GET', '/api/audit?limit=200')
acts = {i['action'] for i in au['items']} if s == 200 else set()
check('audit log has the sign-in, account and patient events', {'login', 'login_failed', 'user_created', 'patient_created', 'patient_updated', 'screening_added'} <= acts, sorted(acts))
check('audit log never contains patient names', 'Contract Test' not in json.dumps(au) and 'Renamed Person' not in json.dumps(au))
s, f, _ = call('GET', '/api/audit?action=login_failed')
check('audit filter by action works', s == 200 and f['items'] and {i['action'] for i in f['items']} == {'login_failed'}, s)
s, j, _ = call('POST', '/api/patients', GOOD, headers={'Origin': 'http://evil.example'})
check('admin session is also protected from cross-site writes', s == 403, s)

for path, want in (('/', 200), ('/register.html', 200), ('/dashboard.html', 200), ('/login.html', 200), ('/admin.html', 200), ('/js/api.js', 200), ('/js/auth.js', 404), ('/css/style.css', 200),
                   ('/backend/app/main.py', 404), ('/backend/data/osteocare.db', 404), ('/tests/test_help.py', 404),
                   ('/js/../backend/run.py', 404), ('/README.md', 404), ('/nope.html', 404)):
    st, _, _ = call('GET', path, raw=True)
    check(f'GET {path} -> {want}', st == want, st)

for pid in made:
    s, _, _ = call('DELETE', '/api/patients/' + pid)
    check('cleanup ' + pid, s == 200, s)
s, _, _ = call('DELETE', '/api/patients/' + made[0])
check('delete again -> 404', s == 404)

try:
    import asyncio, websockets
except ImportError:
    print('SKIP websocket relay (pip install websockets to run it)')
else:
    def connect(url, cookie=None):
        hdr = {'Cookie': cookie} if cookie else {}
        try:
            return websockets.connect(url, additional_headers=hdr)
        except TypeError:                                   # older websockets releases
            return websockets.connect(url, extra_headers=hdr)

    async def ws_test():
        wsbase = BASE.replace('http', 'ws', 1)
        refused = False
        try:
            async with connect(wsbase + '/ws/device') as v:
                await asyncio.wait_for(v.recv(), 3)
        except Exception:
            refused = True
        check('ws viewer without a sign-in is refused', refused)
        async with connect(wsbase + '/ws/device', admin.cookie_header()) as viewer:
            async with websockets.connect(wsbase + '/ws/ingest' + (('?key=' + os.environ['OSTEOCARE_DEVICE_KEY']) if os.environ.get('OSTEOCARE_DEVICE_KEY') else '')) as dev:
                await dev.send('garbage')
                await dev.send(json.dumps({'angle': 1, 'acc': [0, 0, 1], 'gyro': [0, 0, 0], 'fsr': [1, 2, 3]}))        # too short: dropped
                await dev.send(json.dumps({'angle': 33.5, 'acc': [0, 0, 1], 'gyro': [0, 0, 0], 'fsr': [1, 2, 3, 4, 5, 6]}))
                got = json.loads(await asyncio.wait_for(viewer.recv(), 5))
                check('ws relay: only the valid packet reaches the signed-in viewer', got['angle'] == 33.5, got)
    try:
        asyncio.run(ws_test())
    except Exception as e:
        check('ws relay', False, repr(e))

print(f'\n{sum(ok_all)}/{len(ok_all)} passed'); sys.exit(0 if all(ok_all) else 1)
