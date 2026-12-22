"""Session history in SQLite."""
import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).resolve().parent / "sessions.db"

def run(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.row_factory = sqlite3.Row
        con.execute("CREATE TABLE IF NOT EXISTS sessions (id INTEGER PRIMARY KEY,"
                    "date TEXT DEFAULT (datetime('now','localtime')),"
                    "duration INTEGER, rom REAL, count INTEGER)")
        return [dict(r) for r in con.execute(sql, args)]

def save(duration, rom, count):
    run("INSERT INTO sessions (duration, rom, count) VALUES (?, ?, ?)", (duration, rom, count))

def history():
    return run("SELECT * FROM sessions ORDER BY id DESC LIMIT 20")
