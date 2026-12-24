# OsteoCare AI backend

FastAPI + SQLite. One process serves the API, the live-sensor relay **and** the website.

## Run it
```bash
cd backend
pip install -r requirements.txt
python3 run.py                 # then open http://127.0.0.1:8000
```
The database is created at `backend/data/osteocare.db` on first start (override with `OSTEOCARE_DB=/path/file.db`).
It listens on **127.0.0.1 only** by default. Sign-in protects patient data, but the traffic is **not encrypted**: before using the server from other computers (`OSTEOCARE_HOST=0.0.0.0`) put it behind HTTPS and set `OSTEOCARE_SECURE_COOKIES=1`, and set `OSTEOCARE_DEVICE_KEY` so only your ESP32 can feed the live monitor.

The frontend detects the server automatically. Opened any other way (e.g. `python3 -m http.server`) it keeps working in
local mode with data in the browser.

## First sign-in
On the very first start there are no accounts. The server prints a box in its terminal with a **setup code**. Open http://127.0.0.1:8000, enter the code on the login page and create the administrator. The code stops working once an administrator exists, and a new one is generated after 5 wrong guesses. Then use **Admin** to add doctor accounts.

| Variable | Meaning |
|---|---|
| `OSTEOCARE_DB` | database file (default `backend/data/osteocare.db`) |
| `OSTEOCARE_HOST`, `OSTEOCARE_PORT` | where to listen (127.0.0.1, 8000) |
| `OSTEOCARE_DEVICE_KEY` | password the ESP32 must send: `/ws/ingest?key=...` |
| `OSTEOCARE_SETUP_CODE` | fixed first-run code (for tests only; normally a random one is printed) |
| `OSTEOCARE_SECURE_COOKIES=1` | mark the session cookie Secure (use when serving over HTTPS) |

An old Stage 1 database is upgraded in place on the next start (a `created_by` column is added); existing patients stay and show no "registered by".

## First-run check (please run this once)
The FastAPI layer could not be executed where it was written (no internet to install it), so verify it on your machine:
```bash
OSTEOCARE_DB=/tmp/test.db OSTEOCARE_SETUP_CODE=TESTCODE python3 run.py          # terminal 1, throwaway database, fixed setup code
pip install websockets                             # optional: enables the relay tests
OSTEOCARE_SETUP_CODE=TESTCODE python3 tests/contract_test.py http://127.0.0.1:8000   # terminal 2: API, sign-in and role checks (+2 relay checks)
OSTEOCARE_SETUP_CODE=TESTCODE python3 ../tests/test_server_mode.py http://127.0.0.1:8000   # browser test (needs playwright)
```
Both tests need a **fresh** database (the setup code only works before any account exists). `contract_test.py` creates a test administrator and a test doctor, and disables the doctor again at the end (accounts cannot be deleted), so use a throwaway database. It is the same file that passes against the stand-in server, so any difference is a bug in `app/main.py`.
Report the first failing line and it can be fixed quickly.

## Tests that need nothing installed
```bash
python3 -m unittest discover -s tests      # 56 tests: validation, storage, import, live relay, accounts, sessions, lockout, audit
python3 tests/check_main_wiring.py         # imports main.py against a stubbed FastAPI, calls every route and permission check (47 checks)
```

## API
Everything except the rows marked *public* needs a signed-in session. *admin* rows need an administrator. A request with no session gets `401` with `"code": "auth_required"`; a doctor on an admin route gets `403` `"forbidden"`; an account that still has a temporary password gets `403` `"password_change_required"` everywhere except `/api/auth/me` and `/api/auth/password`.

| Method & path | Who | Purpose |
|---|---|---|
| `GET /api/health` | public | `{ok, service, version}`, used by the frontend to detect the server |
| `GET /api/auth/status` | public | `{setupRequired}`: true until the first administrator exists |
| `POST /api/auth/setup` | public | first run only: `{setupCode, username, fullName, password}` creates the administrator and signs in (409 afterwards) |
| `POST /api/auth/login` · `POST /api/auth/logout` | public | sign in / out. Wrong password and unknown user give the same answer; 5 wrong passwords lock the account for 15 minutes (429) |
| `GET /api/auth/me` · `POST /api/auth/password` | signed in | who am I; change own password `{current, new}` (other sessions end) |
| `GET/POST /api/users`, `PUT /api/users/{id}`, `POST /api/users/{id}/reset-password` | admin | list, create (returns a one-time temporary password), edit name / role / active, reset password. You cannot disable or demote yourself, or the last administrator |
| `GET /api/audit?limit=&before=&action=` | admin | activity log, newest first |
| `GET /api/patients` | doctor, admin | all patients with their screenings (each shows `createdBy`) |
| `POST /api/patients` | doctor, admin | register (201), 422 `{error, errors:{field:msg}}` if invalid. Consent is required |
| `GET/PUT /api/patients/{id}` | doctor, admin | one patient. PUT edits details only (not consent or screenings) |
| `DELETE /api/patients/{id}` | **admin** | delete a patient and their screenings |
| `POST /api/patients/{id}/screenings` | doctor, admin | save a screening (201). The **server** sets the date |
| `POST /api/import` | doctor, admin | move browser-saved patients to the server (keeps IDs/dates, renumbers clashes, safe to retry) |
| `GET /api/device` | doctor, admin | relay counters: devices, viewers, accepted/rejected packets, age of last packet |
| `WS /ws/ingest` | device key | **the ESP32 connects here** and sends packets (`?key=…` if `OSTEOCARE_DEVICE_KEY` is set) |
| `WS /ws/device` | doctor, admin | the live-monitor page connects here (needs the session cookie, same-site only) and receives validated packets |

Interactive docs: `http://127.0.0.1:8000/docs`.

### ESP32 packet (JSON text frame, about 20 per second)
```json
{"angle": 34.2, "acc": [0.1, 0.0, 1.0], "gyro": [1.2, -8.4, 0.3], "fsr": [12, 40, 55, 10, 38, 52]}
```
`angle` degrees (-30 to 200), `acc` g (±32), `gyro` °/s (±4000), `fsr` six values 0 to 100. A packet that is malformed or out of
range is **dropped, never repaired**, and counted in `rejected`. Nothing is ever invented when no device is connected.
In the monitor page choose ESP32 mode; the address `ws://<server>:8000/ws/device` is the default.

## Data rules
* IDs `OC-0001…` only go up. A deleted patient's number is never given to someone else.
* Everything is validated again on the server. Browser checks are for convenience only.
* Only `css/ js/ vendor/ assets/` and the page files are public. `backend/`, `tests/` and the database file are not downloadable.
* Foreign keys cascade: deleting a patient deletes their screenings.
* Passwords are stored as salted scrypt hashes; session tokens are stored only as SHA-256 hashes. Writes carrying a foreign `Origin` header are refused.
* The activity log holds account names, actions and record numbers, never patient names or clinical values. Accounts are disabled, never deleted, so the log always points at someone.

## Known limits (by design, for later stages)
* Patient data is **not encrypted at rest** in the SQLite file, and the server does not do HTTPS itself (use a reverse proxy).
* Any doctor sees every patient (by design for this version); per-doctor restrictions can be added later.
* There is no self-service password reset: an administrator resets it. If the **only** administrator forgets their password, stop the server and recover with a new database or by editing the database directly.
* The login lockout and setup-code counters are kept in the server process; restarting the server clears the setup-code counter.
* The screening *result* is still computed in the browser and the server trusts it (after range checks). Server-side scoring comes with the real model.
* Raw sensor recordings stay in the browser (`lastSession`); only the summary of a screening is stored on the server.
* The dashboard's "Device" tile still reads browser state, not `/api/device`.
* Backups: stop the server and copy `osteocare.db` (and any `-wal`/`-shm` files next to it).
