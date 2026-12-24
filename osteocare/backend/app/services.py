"""Patient and screening logic. Plain functions over a sqlite3 connection, so they run (and are tested) without a web server.
JSON shapes match what the frontend already uses (h, w, f, consentAt, created ...)."""
import json

from . import validation as V
from .db import tx
from .errors import ApiError

MAX_IMPORT = 2000


# ------------------------------------------------------------- row mapping
def _screening(r):
    return {'id': r['id'], 'date': r['date'], 'source': r['source'], 'level': r['level'], 'label': r['label'],
            'flags': json.loads(r['flags']), 'rec': r['rec'], 'f': json.loads(r['features'])}


def _patient(r, screenings, names=None):
    return {'id': r['id'], 'name': r['name'], 'age': r['age'], 'sex': r['sex'], 'phone': r['phone'],
            'h': r['height'], 'w': r['weight'], 'knee': r['knee'], 'duration': r['duration'], 'pain': r['pain'],
            'symptoms': json.loads(r['symptoms']), 'history': json.loads(r['history']), 'notes': r['notes'],
            'consent': bool(r['consent']), 'consentAt': r['consent_at'], 'created': r['created_at'],
            'updated': r['updated_at'], 'createdBy': (names or {}).get(r['created_by']), 'screenings': screenings}


def _next_seq(con, at_least=0):
    """Patient numbers only go up, even after deletions, so an ID is never given to a second person."""
    row = con.execute("SELECT value FROM meta WHERE key='patient_seq'").fetchone()
    n = max(int(row['value']) if row else 0, at_least) + (0 if at_least else 1)
    con.execute("INSERT INTO meta(key,value) VALUES('patient_seq',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (str(n),))
    return n


def _names(con):
    """Account ID -> full name, so a record can say who registered it."""
    return {r['id']: r['full_name'] for r in con.execute('SELECT id, full_name FROM users')}


def _fmt_id(n):
    return 'OC-' + str(n).zfill(4)


def _insert_patient(con, pid, c, created, consent_at, actor_id=None):
    con.execute(
        'INSERT INTO patients(id,name,age,sex,phone,height,weight,knee,duration,pain,symptoms,history,notes,consent,consent_at,created_at,updated_at,created_by)'
        ' VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
        (pid, c['name'], c['age'], c['sex'], c['phone'], c['height'], c['weight'], c['knee'], c['duration'], c['pain'],
         json.dumps(c['symptoms']), json.dumps(c['history']), c['notes'], 1 if c.get('consent') else 0,
         consent_at, created, created, actor_id))


def _insert_screening(con, pid, s, date, created, actor_id=None):
    con.execute('INSERT INTO screenings(patient_id,date,source,level,label,flags,rec,features,created_at,created_by) VALUES(?,?,?,?,?,?,?,?,?,?)',
                (pid, date, s['source'], s['level'], s['label'], json.dumps(s['flags']), s['rec'],
                 json.dumps(s['features']), created, actor_id))


# ------------------------------------------------------------------ patients
def list_patients(con):
    by = {}
    for r in con.execute('SELECT * FROM screenings ORDER BY date, id'):
        by.setdefault(r['patient_id'], []).append(_screening(r))
    names = _names(con)
    return [_patient(r, by.get(r['id'], []), names) for r in con.execute('SELECT * FROM patients ORDER BY created_at, id')]


def get_patient(con, pid):
    r = con.execute('SELECT * FROM patients WHERE id=?', (pid,)).fetchone()
    if not r:
        raise ApiError(404, 'Patient not found.')
    scr = [_screening(x) for x in con.execute('SELECT * FROM screenings WHERE patient_id=? ORDER BY date, id', (pid,))]
    return _patient(r, scr, _names(con))


def create_patient(con, data, actor_id=None):
    c = V.clean_patient(data)
    now = V.now_iso()
    with tx(con):
        pid = _fmt_id(_next_seq(con))
        _insert_patient(con, pid, c, now, now, actor_id)
    return get_patient(con, pid)


def update_patient(con, pid, data):
    """Edits the clinical details. Consent and screenings are left untouched."""
    c = V.clean_patient(data, with_consent=False)
    with tx(con):
        cur = con.execute(
            'UPDATE patients SET name=?,age=?,sex=?,phone=?,height=?,weight=?,knee=?,duration=?,pain=?,symptoms=?,history=?,notes=?,updated_at=? WHERE id=?',
            (c['name'], c['age'], c['sex'], c['phone'], c['height'], c['weight'], c['knee'], c['duration'], c['pain'],
             json.dumps(c['symptoms']), json.dumps(c['history']), c['notes'], V.now_iso(), pid))
        if cur.rowcount == 0:
            raise ApiError(404, 'Patient not found.')
    return get_patient(con, pid)


def delete_patient(con, pid):
    with tx(con):
        if con.execute('DELETE FROM patients WHERE id=?', (pid,)).rowcount == 0:
            raise ApiError(404, 'Patient not found.')
    return {'deleted': pid}


# ---------------------------------------------------------------- screenings
def add_screening(con, pid, data, actor_id=None):
    """The server stamps the date itself; a wrong clock on a phone or laptop cannot back-date a record."""
    s = V.clean_screening(data)
    now = V.now_iso()
    with tx(con):
        if not con.execute('SELECT 1 FROM patients WHERE id=?', (pid,)).fetchone():
            raise ApiError(404, 'Patient not found.')
        _insert_screening(con, pid, s, now, now, actor_id)
        sid = con.execute('SELECT last_insert_rowid()').fetchone()[0]
    return _screening(con.execute('SELECT * FROM screenings WHERE id=?', (sid,)).fetchone())


# -------------------------------------------------------------------- import
def import_legacy(con, items, actor_id=None):
    """Moves records saved in a browser (localStorage) onto the server. Never loses a record:
    a clashing ID gets a new number; the same ID with the same name and age is treated as an earlier import and skipped."""
    if not isinstance(items, list):
        raise ApiError(400, 'Expected a list of patients.')
    if len(items) > MAX_IMPORT:
        raise ApiError(413, f'Too many patients in one import (limit {MAX_IMPORT}).')
    imported, skipped, scr_skipped = [], [], 0
    for item in items:
        legacy_id = item.get('id') if isinstance(item, dict) else None
        label = legacy_id if isinstance(legacy_id, str) else '?'
        try:
            c = V.clean_patient(item, with_consent=False, lenient=True)
        except ApiError as ex:
            skipped.append({'id': label, 'reason': '; '.join(ex.errors.values()) or ex.message})
            continue
        try:
            created, has_created = V.iso_utc(item.get('created')), True
        except (ValueError, TypeError):
            created, has_created = V.now_iso(), False
        scr = []
        for s in item.get('screenings') or []:
            try:
                scr.append(V.clean_screening(s, with_date=True))
            except ApiError:
                scr_skipped += 1
        c['consent'] = bool(item.get('consent'))
        consent_at = None
        if c['consent']:
            try:
                consent_at = V.iso_utc(item.get('consentAt'))
            except (ValueError, TypeError):
                consent_at = created
        m = V.LEGACY_ID.match(label)
        n = int(m.group(1)) if m else 0
        cand = _fmt_id(n) if n > 0 else None          # keep the old number when it is free
        with tx(con):
            existing = con.execute('SELECT name,age FROM patients WHERE id=?', (cand,)).fetchone() if cand else None
            same_id = existing and existing['name'] == c['name'] and existing['age'] == c['age']
            # An import keeps the original creation time, so the same person is recognised even if the ID was renumbered.
            same_person = has_created and con.execute('SELECT 1 FROM patients WHERE name=? AND age=? AND created_at=?',
                                                      (c['name'], c['age'], created)).fetchone()
            if same_id or same_person:
                skipped.append({'id': label, 'reason': 'Already on the server.'})
                continue
            if cand and not existing:
                pid = cand
                _next_seq(con, at_least=n)
            else:
                pid = _fmt_id(_next_seq(con))
            _insert_patient(con, pid, c, created, consent_at, actor_id)
            for s in scr:
                _insert_screening(con, pid, s, s['date'], V.now_iso(), actor_id)
        imported.append({'from': label, 'to': pid, 'screenings': len(scr)})
    return {'imported': imported, 'skipped': skipped, 'screeningsSkipped': scr_skipped}
