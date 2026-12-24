"""Accounts, passwords, sessions and the audit log. Plain functions over a sqlite3 connection (no web framework),
so everything here is tested without FastAPI. Standard library only.

Design in one paragraph: passwords are stored as salted scrypt hashes. A sign-in creates a random session token; only its
SHA-256 hash is stored in the database, the token itself lives in an HttpOnly cookie. Sessions can be revoked at any time
(sign-out, password change, account disabled). The audit log records who did what, by ID only, never patient details."""
import hashlib
import hmac
import os
import re
import secrets
import threading
from datetime import datetime, timedelta, timezone

from .db import tx
from .errors import ApiError

ROLES = ('admin', 'doctor')
IDLE = timedelta(hours=8)            # a session ends after 8 hours without use ...
ABSOLUTE = timedelta(hours=24)       # ... and never lasts longer than 24 hours in total
LOCK_AFTER, LOCK_MINUTES = 5, 15     # 5 wrong passwords lock that account for 15 minutes
USERNAME = re.compile(r'^[A-Za-z0-9._-]{3,32}$')
_ALPHABET = 'abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'      # no look-alike characters
_COMMON = {'password', 'password1', 'password12', 'password123', 'passw0rd123', '1234567890', '12345678910', 'qwertyuiop',
           'qwerty12345', 'iloveyou123', 'admin12345', 'administrator', 'welcome123', 'letmein1234', 'osteocare', 'osteocare1',
           'osteocare123', 'osteocareai', 'changeme123', '0123456789', '1111111111', 'abcdefghij'}

ACTION_LABELS = {      # shown in the admin audit log; the frontend has its own copy of the wording
    'setup': 'First administrator created', 'login': 'Signed in', 'login_failed': 'Failed sign-in',
    'account_locked': 'Account locked after failed sign-ins', 'logout': 'Signed out',
    'password_changed': 'Changed own password', 'password_reset': 'Password reset by admin',
    'user_created': 'Account created', 'user_updated': 'Account changed',
    'patient_created': 'Patient registered', 'patient_updated': 'Patient details edited', 'patient_deleted': 'Patient deleted',
    'screening_added': 'Screening saved', 'patients_imported': 'Browser records imported'}


# ----------------------------------------------------------------------------- time
def _now():
    return datetime.now(timezone.utc)


def _iso(dt):
    return dt.strftime('%Y-%m-%dT%H:%M:%S.') + f'{dt.microsecond // 1000:03d}Z'


def _parse(s):
    dt = datetime.fromisoformat(s.replace('Z', '+00:00'))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


# ------------------------------------------------------------------------ passwords
_N, _R, _P = 2 ** 14, 8, 1


def hash_password(pw):
    salt = os.urandom(16)
    h = hashlib.scrypt(pw.encode('utf-8'), salt=salt, n=_N, r=_R, p=_P, dklen=32, maxmem=64 * 1024 * 1024)
    return f'scrypt${_N}${_R}${_P}${salt.hex()}${h.hex()}'


def verify_password(pw, stored):
    try:
        scheme, n, r, p, salt, digest = stored.split('$')
        if scheme != 'scrypt':
            return False
        h = hashlib.scrypt(pw.encode('utf-8'), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), dklen=32,
                           maxmem=64 * 1024 * 1024)
        return hmac.compare_digest(h.hex(), digest)
    except (ValueError, TypeError, AttributeError):
        return False


_dummy = None


def _dummy_hash():
    """Checked when the username does not exist, so a wrong username takes as long as a wrong password."""
    global _dummy
    if _dummy is None:
        _dummy = hash_password(secrets.token_hex(8))
    return _dummy


def password_problem(pw, username=''):
    """Returns a message if the password is not acceptable, else None."""
    if not isinstance(pw, str) or len(pw) < 10:
        return 'Use at least 10 characters.'
    if len(pw) > 200:
        return 'Use at most 200 characters.'
    low = pw.lower()
    if low in _COMMON or len(set(pw)) < 4:
        return 'That password is too easy to guess. Choose something less common.'
    if username and len(username) >= 3 and username.lower() in low:
        return 'The password must not contain your username.'
    return None


def temp_password():
    """A random one-time password for a new or reset account (shown once to the admin; the user must change it)."""
    while True:
        raw = ''.join(secrets.choice(_ALPHABET) for _ in range(12))
        pw = '-'.join(raw[i:i + 4] for i in range(0, 12, 4))
        if password_problem(pw) is None:
            return pw


# ----------------------------------------------------------------------------- audit
def audit(con, actor, action, target='', detail='', ip=''):
    """actor: a user dict (id, username), or None for anonymous events. Never put patient names or clinical values in here."""
    uid = actor.get('id') if actor else None
    name = (actor.get('username') if actor else '') or ''
    con.execute('INSERT INTO audit(at,user_id,username,action,target,detail,ip) VALUES(?,?,?,?,?,?,?)',
                (_iso(_now()), uid, name, action, str(target)[:60], str(detail)[:300], str(ip)[:64]))


def list_audit(con, limit=100, before=None, action=None):
    limit = max(1, min(int(limit or 100), 500))
    sql, args = 'SELECT * FROM audit', []
    cond = []
    if before:
        cond.append('id < ?'); args.append(int(before))
    if action:
        cond.append('action = ?'); args.append(action)
    if cond:
        sql += ' WHERE ' + ' AND '.join(cond)
    rows = con.execute(sql + ' ORDER BY id DESC LIMIT ?', args + [limit + 1]).fetchall()
    more = len(rows) > limit
    rows = rows[:limit]
    items = [{'id': r['id'], 'at': r['at'], 'username': r['username'], 'action': r['action'], 'label': ACTION_LABELS.get(r['action'], r['action']),
              'target': r['target'], 'detail': r['detail'], 'ip': r['ip']} for r in rows]
    return {'items': items, 'next': items[-1]['id'] if more and items else None}


# -------------------------------------------------------------------------- users
def _public(r):
    return {'id': r['id'], 'username': r['username'], 'fullName': r['full_name'], 'role': r['role'], 'active': bool(r['active']),
            'mustChange': bool(r['must_change']), 'createdAt': r['created_at'], 'lastLoginAt': r['last_login_at']}


def _clean_username(v):
    v = v.strip() if isinstance(v, str) else ''
    if not USERNAME.match(v):
        raise ApiError(422, 'Please correct the highlighted fields.', {'username': 'Use 3 to 32 letters, digits, dots, dashes or underscores.'})
    return v


def _clean_full_name(v):
    v = re.sub(r'\s+', ' ', ''.join(ch for ch in v if ch.isprintable())).strip() if isinstance(v, str) else ''
    if not 1 <= len(v) <= 80:
        raise ApiError(422, 'Please correct the highlighted fields.', {'fullName': 'Enter the full name (up to 80 characters).'})
    return v


def get_user(con, uid):
    r = con.execute('SELECT * FROM users WHERE id=?', (uid,)).fetchone()
    if not r:
        raise ApiError(404, 'Account not found.')
    return _public(r)


def list_users(con):
    return [_public(r) for r in con.execute('SELECT * FROM users ORDER BY id')]


def _active_admins(con):
    return con.execute("SELECT COUNT(*) FROM users WHERE role='admin' AND active=1").fetchone()[0]


def needs_setup(con):
    return con.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 0


def create_user(con, actor, data, ip=''):
    """Admin creates an account. The server invents a one-time password; the new user must change it at first sign-in."""
    if not isinstance(data, dict):
        raise ApiError(400, 'Expected an object.')
    username, full = _clean_username(data.get('username')), _clean_full_name(data.get('fullName'))
    role = data.get('role')
    if role not in ROLES:
        raise ApiError(422, 'Please correct the highlighted fields.', {'role': 'Choose admin or doctor.'})
    pw = temp_password()
    with tx(con):
        if con.execute('SELECT 1 FROM users WHERE username=?', (username,)).fetchone():
            raise ApiError(422, 'Please correct the highlighted fields.', {'username': 'That username is already taken.'})
        cur = con.execute('INSERT INTO users(username,full_name,role,password_hash,active,must_change,created_at) VALUES(?,?,?,?,1,1,?)',
                          (username, full, role, hash_password(pw), _iso(_now())))
        uid = cur.lastrowid
    audit(con, actor, 'user_created', f'user:{uid}', f'{username} as {role}', ip)
    return {'user': get_user(con, uid), 'tempPassword': pw}


def update_user(con, actor, uid, data, ip=''):
    """Change full name, role or active status. An admin cannot lock themselves out, and one active admin must always remain."""
    if not isinstance(data, dict):
        raise ApiError(400, 'Expected an object.')
    with tx(con):
        r = con.execute('SELECT * FROM users WHERE id=?', (uid,)).fetchone()
        if not r:
            raise ApiError(404, 'Account not found.')
        full, role, active = r['full_name'], r['role'], bool(r['active'])
        if 'fullName' in data:
            full = _clean_full_name(data['fullName'])
        if 'role' in data:
            if data['role'] not in ROLES:
                raise ApiError(422, 'Please correct the highlighted fields.', {'role': 'Choose admin or doctor.'})
            role = data['role']
        if 'active' in data:
            if not isinstance(data['active'], bool):
                raise ApiError(422, 'Please correct the highlighted fields.', {'active': 'Must be true or false.'})
            active = data['active']
        if uid == actor['id'] and (role != r['role'] or active != bool(r['active'])):
            raise ApiError(400, 'You cannot change your own role or disable your own account. Ask another administrator.')
        was_admin, will_be_admin = r['role'] == 'admin' and r['active'], role == 'admin' and active
        if was_admin and not will_be_admin and _active_admins(con) <= 1:
            raise ApiError(400, 'At least one active administrator must remain.')
        con.execute('UPDATE users SET full_name=?, role=?, active=? WHERE id=?', (full, role, 1 if active else 0, uid))
        if not active or role != r['role']:
            con.execute('DELETE FROM sessions WHERE user_id=?', (uid,))       # takes effect immediately
    changes = []
    if role != r['role']:
        changes.append(f"role {r['role']} -> {role}")
    if active != bool(r['active']):
        changes.append('enabled' if active else 'disabled')
    if full != r['full_name']:
        changes.append('name changed')
    audit(con, actor, 'user_updated', f'user:{uid}', f"{r['username']}: " + (', '.join(changes) or 'no change'), ip)
    return get_user(con, uid)


def reset_password(con, actor, uid, ip=''):
    if uid == actor['id']:
        raise ApiError(400, 'Use "Change password" for your own account.')
    pw = temp_password()
    with tx(con):
        r = con.execute('SELECT username FROM users WHERE id=?', (uid,)).fetchone()
        if not r:
            raise ApiError(404, 'Account not found.')
        con.execute('UPDATE users SET password_hash=?, must_change=1, failed_attempts=0, locked_until=NULL WHERE id=?', (hash_password(pw), uid))
        con.execute('DELETE FROM sessions WHERE user_id=?', (uid,))
    audit(con, actor, 'password_reset', f'user:{uid}', r['username'], ip)
    return {'user': get_user(con, uid), 'tempPassword': pw}


def change_password(con, user, current, new, keep_token=None, ip=''):
    """Own password. Needs the current one. Ends every other session of this user."""
    row = con.execute('SELECT * FROM users WHERE id=?', (user['id'],)).fetchone()
    if not row or not isinstance(current, str) or not verify_password(current, row['password_hash']):
        raise ApiError(422, 'Please correct the highlighted fields.', {'current': 'The current password is not correct.'})
    problem = password_problem(new, row['username'])
    if problem:
        raise ApiError(422, 'Please correct the highlighted fields.', {'password': problem})
    if new == current:
        raise ApiError(422, 'Please correct the highlighted fields.', {'password': 'Choose a password different from the current one.'})
    with tx(con):
        con.execute('UPDATE users SET password_hash=?, must_change=0 WHERE id=?', (hash_password(new), user['id']))
        if keep_token:
            con.execute('DELETE FROM sessions WHERE user_id=? AND token_hash<>?', (user['id'], _hash_token(keep_token)))
        else:
            con.execute('DELETE FROM sessions WHERE user_id=?', (user['id'],))
    audit(con, user, 'password_changed', f"user:{user['id']}", '', ip)
    return get_user(con, user['id'])


# ----------------------------------------------------------------------- sessions
def _hash_token(token):
    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def create_session(con, uid):
    token, now = secrets.token_urlsafe(32), _now()
    con.execute('DELETE FROM sessions WHERE expires_at < ?', (_iso(now),))        # tidy up old rows
    con.execute('INSERT INTO sessions(token_hash,user_id,created_at,last_seen,expires_at) VALUES(?,?,?,?,?)',
                (_hash_token(token), uid, _iso(now), _iso(now), _iso(now + IDLE)))
    return token


def user_for_session(con, token):
    """The signed-in user for this cookie value, or None. Refreshes the idle timer (at most once a minute)."""
    if not token or not isinstance(token, str) or len(token) > 200:
        return None
    r = con.execute('SELECT s.*, u.username, u.full_name, u.role, u.active, u.must_change '
                    'FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token_hash=?', (_hash_token(token),)).fetchone()
    if not r:
        return None
    now = _now()
    if not r['active'] or _parse(r['expires_at']) <= now or _parse(r['created_at']) + ABSOLUTE <= now:
        con.execute('DELETE FROM sessions WHERE token_hash=?', (r['token_hash'],))
        return None
    if now - _parse(r['last_seen']) > timedelta(minutes=1):
        exp = min(now + IDLE, _parse(r['created_at']) + ABSOLUTE)
        con.execute('UPDATE sessions SET last_seen=?, expires_at=? WHERE token_hash=?', (_iso(now), _iso(exp), r['token_hash']))
    return {'id': r['user_id'], 'username': r['username'], 'fullName': r['full_name'], 'role': r['role'], 'mustChange': bool(r['must_change'])}


def end_session(con, token):
    if token and isinstance(token, str):
        con.execute('DELETE FROM sessions WHERE token_hash=?', (_hash_token(token),))


# ------------------------------------------------------------------------- sign in
def login(con, username, password, ip=''):
    """Returns (user, token). Wrong username and wrong password give the same message."""
    uname = username.strip() if isinstance(username, str) else ''
    pw = password if isinstance(password, str) else ''
    r = con.execute('SELECT * FROM users WHERE username=?', (uname,)).fetchone() if uname else None
    now = _now()
    if r and r['locked_until'] and _parse(r['locked_until']) > now:
        verify_password(pw, _dummy_hash())
        mins = max(1, int((_parse(r['locked_until']) - now).total_seconds() // 60) + 1)
        audit(con, None, 'login_failed', f"user:{r['id']}", 'account is locked', ip)
        raise ApiError(429, f'Too many wrong passwords. This account is locked; try again in {mins} minute{"s" if mins != 1 else ""}.', code='locked')
    ok = verify_password(pw, r['password_hash'] if r else _dummy_hash())
    if not (r and ok):
        if r:
            fails = r['failed_attempts'] + 1
            if fails >= LOCK_AFTER:
                con.execute('UPDATE users SET failed_attempts=0, locked_until=? WHERE id=?', (_iso(now + timedelta(minutes=LOCK_MINUTES)), r['id']))
                audit(con, None, 'account_locked', f"user:{r['id']}", f'{LOCK_AFTER} wrong passwords', ip)
            else:
                con.execute('UPDATE users SET failed_attempts=? WHERE id=?', (fails, r['id']))
        audit(con, None, 'login_failed', f"user:{r['id']}" if r else '', '' if r else 'unknown username', ip)
        raise ApiError(401, 'Wrong username or password.', code='bad_credentials')
    if not r['active']:
        audit(con, None, 'login_failed', f"user:{r['id']}", 'account disabled', ip)
        raise ApiError(403, 'This account has been disabled. Please contact an administrator.', code='disabled')
    con.execute('UPDATE users SET failed_attempts=0, locked_until=NULL, last_login_at=? WHERE id=?', (_iso(now), r['id']))
    token = create_session(con, r['id'])
    actor = {'id': r['id'], 'username': r['username']}
    audit(con, actor, 'login', f"user:{r['id']}", '', ip)
    return get_user(con, r['id']), token


def logout(con, user, token, ip=''):
    end_session(con, token)
    if user:
        audit(con, user, 'logout', f"user:{user['id']}", '', ip)


# ------------------------------------------------------------------------ first run
_setup = {'code': None, 'fails': 0}
_setup_lock = threading.Lock()
_CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'


def _new_code():
    return os.environ.get('OSTEOCARE_SETUP_CODE') or ''.join(secrets.choice(_CODE_ALPHABET) for _ in range(8))


def setup_code():
    """The code the person who started the server must type to create the first administrator.
    Printed in the server's terminal. Anyone who can only reach the website cannot know it."""
    with _setup_lock:
        if not _setup['code']:
            _setup['code'] = _new_code()
        return _setup['code']


def create_first_admin(con, code, username, full_name, password, ip=''):
    if not needs_setup(con):
        raise ApiError(409, 'Setup has already been completed. Please sign in.', code='setup_done')
    errors = {}
    uname, full = None, None
    try:
        uname = _clean_username(username)
    except ApiError as e:
        errors.update(e.errors)
    try:
        full = _clean_full_name(full_name)
    except ApiError as e:
        errors.update(e.errors)
    problem = password_problem(password, uname or '')
    if problem:
        errors['password'] = problem
    with _setup_lock:
        expected = _setup['code'] or _new_code()
        _setup['code'] = expected
        if not isinstance(code, str) or not hmac.compare_digest(code.strip().upper().encode(), expected.upper().encode()):
            _setup['fails'] += 1
            if _setup['fails'] >= 5 and not os.environ.get('OSTEOCARE_SETUP_CODE'):
                _setup.update(code=_new_code(), fails=0)
                print('\n  Setup code changed after 5 wrong attempts. New setup code: %s\n' % _setup['code'], flush=True)
            raise ApiError(403, 'The setup code is not correct. It is printed in the terminal where the server was started.', {'code': 'Wrong setup code.'}, code='bad_setup_code')
    if errors:
        raise ApiError(422, 'Please correct the highlighted fields.', errors)
    with tx(con):
        if not needs_setup(con):
            raise ApiError(409, 'Setup has already been completed. Please sign in.', code='setup_done')
        cur = con.execute("INSERT INTO users(username,full_name,role,password_hash,active,must_change,created_at) VALUES(?,?,'admin',?,1,0,?)",
                          (uname, full, hash_password(password), _iso(_now())))
        uid = cur.lastrowid
    with _setup_lock:
        _setup.update(code=None, fails=0)
    actor = {'id': uid, 'username': uname}
    audit(con, actor, 'setup', f'user:{uid}', 'first administrator', ip)
    token = create_session(con, uid)
    return get_user(con, uid), token
