"""A standard-library stand-in for app/main.py with the SAME routes and permissions, used to test the frontend and the API
contract where FastAPI cannot be installed. It calls the same auth.py / services.py code. No WebSockets.
    OSTEOCARE_DB=/tmp/x.db OSTEOCARE_SETUP_CODE=TESTCODE python3 tests/harness_server.py [port]"""
import json, os, pathlib, re, sys, threading, mimetypes
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from app import auth, db, services as S
from app.errors import ApiError

FRONT = pathlib.Path(__file__).resolve().parents[2]
PAGES = {'index', 'register', 'monitor', 'analysis', 'dashboard', 'help', 'login', 'admin', 'patient'}
STATIC_DIRS = ('css', 'js', 'vendor', 'assets')
COOKIE = 'oc_session'


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send_json(self, status, obj, cookie=None):
        body = json.dumps(obj).encode()
        self.send_response(status); self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff'); self.send_header('X-Frame-Options', 'DENY')
        if cookie == 'clear': self.send_header('Set-Cookie', COOKIE + '=""; Path=/; Max-Age=0; HttpOnly; SameSite=strict')
        elif cookie: self.send_header('Set-Cookie', COOKIE + '=' + cookie + '; Path=/; HttpOnly; SameSite=strict')
        self.end_headers(); self.wfile.write(body)

    def send_file(self, p):
        if not p.is_file(): return self.send_json(404, {'detail': 'Not found'})
        data = p.read_bytes(); self.send_response(200)
        self.send_header('Content-Type', mimetypes.guess_type(str(p))[0] or 'application/octet-stream')
        self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)

    def body(self):
        n = int(self.headers.get('Content-Length') or 0)
        try: return json.loads(self.rfile.read(n) or b'null')
        except ValueError: raise ApiError(422, 'Body is not valid JSON.')

    def token(self):
        c = SimpleCookie(self.headers.get('Cookie') or '')
        return c[COOKIE].value if COOKIE in c else None

    def who(self, con, any_state=False, admin=False):
        u = auth.user_for_session(con, self.token())
        if not u: raise ApiError(401, 'Please sign in.', code='auth_required')
        if u['mustChange'] and not any_state: raise ApiError(403, 'Please choose a new password before continuing.', code='password_change_required')
        if admin and u['role'] != 'admin': raise ApiError(403, 'Only an administrator can do this.', code='forbidden')
        u['token'] = self.token(); return u

    def route(self, method):
        parsed = urlparse(self.path); path = parsed.path; q = parse_qs(parsed.query)
        ip = self.client_address[0]
        if not path.startswith('/api/'):
            if method != 'GET': return self.send_json(405, {'detail': 'Method Not Allowed'})
            if path == '/': return self.send_file(FRONT / 'index.html')
            m = re.fullmatch(r'/([a-z]+)\.html', path)
            if m and m.group(1) in PAGES: return self.send_file(FRONT / (m.group(1) + '.html'))
            parts = path.strip('/').split('/')
            if parts[0] in STATIC_DIRS and '..' not in parts: return self.send_file(FRONT.joinpath(*parts))
            return self.send_json(404, {'detail': 'Not found'})
        origin = self.headers.get('Origin')
        if method not in ('GET', 'HEAD') and origin and urlparse(origin).netloc != self.headers.get('Host', ''):
            return self.send_json(403, {'error': 'Requests from other websites are not allowed.', 'errors': {}})
        try:
            with db.session() as con:
                def out(status, obj, cookie=None): return self.send_json(status, obj, cookie)
                if path == '/api/health' and method == 'GET': return out(200, {'ok': True, 'service': 'osteocare', 'version': 'harness'})
                if path == '/api/auth/status' and method == 'GET': return out(200, {'setupRequired': auth.needs_setup(con)})
                if path == '/api/auth/setup' and method == 'POST':
                    b = self.body() or {}
                    u, t = auth.create_first_admin(con, b.get('setupCode'), b.get('username'), b.get('fullName'), b.get('password'), ip)
                    return out(200, u, t)
                if path == '/api/auth/login' and method == 'POST':
                    b = self.body() or {}
                    u, t = auth.login(con, b.get('username'), b.get('password'), ip)
                    return out(200, u, t)
                if path == '/api/auth/logout' and method == 'POST':
                    tok = self.token(); u = auth.user_for_session(con, tok); auth.logout(con, u, tok, ip)
                    return out(200, {'ok': True}, 'clear')
                if path == '/api/auth/me' and method == 'GET':
                    u = self.who(con, any_state=True); u.pop('token'); return out(200, u)
                if path == '/api/auth/password' and method == 'POST':
                    u = self.who(con, any_state=True); b = self.body() or {}
                    return out(200, auth.change_password(con, u, b.get('current'), b.get('new'), u['token'], ip))
                if path == '/api/users':
                    a = self.who(con, admin=True)
                    if method == 'GET': return out(200, auth.list_users(con))
                    if method == 'POST': return out(201, auth.create_user(con, a, self.body(), ip))
                m = re.fullmatch(r'/api/users/(\d+)', path)
                if m and method == 'PUT':
                    a = self.who(con, admin=True); return out(200, auth.update_user(con, a, int(m.group(1)), self.body(), ip))
                m = re.fullmatch(r'/api/users/(\d+)/reset-password', path)
                if m and method == 'POST':
                    a = self.who(con, admin=True); return out(200, auth.reset_password(con, a, int(m.group(1)), ip))
                if path == '/api/audit' and method == 'GET':
                    self.who(con, admin=True)
                    return out(200, auth.list_audit(con, int((q.get('limit') or [100])[0]), int((q.get('before') or [0])[0]) or None, (q.get('action') or [''])[0] or None))
                if path == '/api/device' and method == 'GET':
                    self.who(con); return out(200, {'devices': 0, 'viewers': 0, 'lastPacketAgeSec': None, 'accepted': 0, 'rejected': 0})
                if path == '/api/patients':
                    u = self.who(con)
                    if method == 'GET': return out(200, S.list_patients(con))
                    if method == 'POST':
                        p = S.create_patient(con, self.body(), u['id']); auth.audit(con, u, 'patient_created', p['id'], '', ip); return out(201, p)
                if path == '/api/import' and method == 'POST':
                    u = self.who(con); r = S.import_legacy(con, self.body(), u['id'])
                    auth.audit(con, u, 'patients_imported', '', f"{len(r['imported'])} imported, {len(r['skipped'])} skipped", ip); return out(200, r)
                m = re.fullmatch(r'/api/patients/([^/]+)', path)
                if m:
                    pid = m.group(1)
                    if method == 'GET': self.who(con); return out(200, S.get_patient(con, pid))
                    if method == 'PUT':
                        u = self.who(con); p = S.update_patient(con, pid, self.body()); auth.audit(con, u, 'patient_updated', pid, '', ip); return out(200, p)
                    if method == 'DELETE':
                        a = self.who(con, admin=True); r = S.delete_patient(con, pid); auth.audit(con, a, 'patient_deleted', pid, '', ip); return out(200, r)
                m = re.fullmatch(r'/api/patients/([^/]+)/screenings', path)
                if m and method == 'POST':
                    u = self.who(con); s = S.add_screening(con, m.group(1), self.body(), u['id'])
                    auth.audit(con, u, 'screening_added', m.group(1), f"{s['level']} ({s['source']})", ip); return out(201, s)
            return self.send_json(404, {'detail': 'Not Found'})
        except ApiError as e:
            body = {'error': e.message, 'errors': e.errors}
            if e.code: body['code'] = e.code
            return self.send_json(e.status, body)

    do_GET = lambda s: s.route('GET')
    do_POST = lambda s: s.route('POST')
    do_PUT = lambda s: s.route('PUT')
    do_DELETE = lambda s: s.route('DELETE')


def start(port=0):
    db.init_db()
    srv = ThreadingHTTPServer(('127.0.0.1', port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == '__main__':
    srv = start(int(sys.argv[1]) if len(sys.argv) > 1 else 8000)
    print('harness on http://127.0.0.1:%d  (db: %s)' % (srv.server_address[1], db.db_path()))
    threading.Event().wait()
