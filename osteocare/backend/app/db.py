"""SQLite storage. One short-lived connection per request; writes run in explicit transactions."""
import os
import pathlib
import sqlite3
from contextlib import contextmanager

DEFAULT_PATH = pathlib.Path(__file__).resolve().parents[1] / 'data' / 'osteocare.db'


def db_path():
    return pathlib.Path(os.environ.get('OSTEOCARE_DB') or DEFAULT_PATH)


SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (
  key TEXT PRIMARY KEY, value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS patients (
  id         TEXT PRIMARY KEY,
  name       TEXT NOT NULL,
  age        INTEGER NOT NULL,
  sex        TEXT NOT NULL,
  phone      TEXT NOT NULL DEFAULT '',
  height     REAL,
  weight     REAL,
  knee       TEXT NOT NULL DEFAULT '',
  duration   TEXT NOT NULL DEFAULT '',
  pain       INTEGER,
  symptoms   TEXT NOT NULL DEFAULT '[]',
  history    TEXT NOT NULL DEFAULT '[]',
  notes      TEXT NOT NULL DEFAULT '',
  consent    INTEGER NOT NULL DEFAULT 0,
  consent_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  created_by INTEGER
);
CREATE TABLE IF NOT EXISTS screenings (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  patient_id TEXT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
  date       TEXT NOT NULL,
  source     TEXT NOT NULL CHECK (source IN ('simulated','esp32')),
  level      TEXT NOT NULL CHECK (level IN ('low','mod','high')),
  label      TEXT NOT NULL,
  flags      TEXT NOT NULL DEFAULT '[]',
  rec        TEXT NOT NULL DEFAULT '',
  features   TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL,
  created_by INTEGER
);
CREATE INDEX IF NOT EXISTS idx_screenings_patient ON screenings(patient_id, date);

CREATE TABLE IF NOT EXISTS users (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  username        TEXT NOT NULL UNIQUE COLLATE NOCASE,
  full_name       TEXT NOT NULL,
  role            TEXT NOT NULL CHECK (role IN ('admin','doctor')),
  password_hash   TEXT NOT NULL,
  active          INTEGER NOT NULL DEFAULT 1,
  must_change     INTEGER NOT NULL DEFAULT 0,
  failed_attempts INTEGER NOT NULL DEFAULT 0,
  locked_until    TEXT,
  created_at      TEXT NOT NULL,
  last_login_at   TEXT
);
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TEXT NOT NULL,
  last_seen  TEXT NOT NULL,
  expires_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
CREATE TABLE IF NOT EXISTS knee_sessions (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  patient_id TEXT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
  date       TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  duration   INTEGER NOT NULL,
  rom        REAL,
  count      INTEGER NOT NULL,
  demo       INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS xray_results (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  patient_id TEXT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
  date       TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  grade      TEXT NOT NULL,
  confidence REAL NOT NULL
);
-- Who did what. Holds IDs and account names only, never patient names or clinical values.
CREATE TABLE IF NOT EXISTS audit (
  id       INTEGER PRIMARY KEY AUTOINCREMENT,
  at       TEXT NOT NULL,
  user_id  INTEGER,
  username TEXT NOT NULL DEFAULT '',
  action   TEXT NOT NULL,
  target   TEXT NOT NULL DEFAULT '',
  detail   TEXT NOT NULL DEFAULT '',
  ip       TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_audit_at ON audit(id DESC);
"""


def connect(path=None):
    p = pathlib.Path(path) if path else db_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    # isolation_level=None: we issue BEGIN/COMMIT ourselves (see tx()).
    # check_same_thread=False: a web framework may run one request across threads; a connection is never shared between requests.
    con = sqlite3.connect(str(p), timeout=10, isolation_level=None, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    con.execute('PRAGMA busy_timeout = 10000')
    return con


def init_db(path=None):
    con = connect(path)
    try:
        con.execute('PRAGMA journal_mode = WAL')
        con.executescript(SCHEMA)
        if 'demo' not in [r['name'] for r in con.execute('PRAGMA table_info(knee_sessions)')]:
            con.execute('ALTER TABLE knee_sessions ADD COLUMN demo INTEGER NOT NULL DEFAULT 0')
        for table in ('patients', 'screenings'):          # Stage 1 databases lack created_by
            cols = [r['name'] for r in con.execute(f'PRAGMA table_info({table})')]
            if 'created_by' not in cols:
                con.execute(f'ALTER TABLE {table} ADD COLUMN created_by INTEGER')
    finally:
        con.close()


@contextmanager
def session(path=None):
    con = connect(path)
    try:
        yield con
    finally:
        con.close()


@contextmanager
def tx(con):
    """BEGIN IMMEDIATE takes the write lock up front, so two requests can never read the same ID counter."""
    con.execute('BEGIN IMMEDIATE')
    try:
        yield
        con.execute('COMMIT')
    except BaseException:
        con.execute('ROLLBACK')
        raise
