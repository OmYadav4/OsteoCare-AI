"""Accounts, sessions, lockout, roles and the audit log. Standard library only: python3 -m unittest discover -s tests"""
import os, sqlite3, sys, tempfile, unittest, pathlib
from datetime import timedelta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from app import auth as A, db, services as S
from app.errors import ApiError

GOOD_PW = 'correct-horse-77'
PAT = dict(name='Sunita Patil', age=58, sex='Female', consent=True)


def errs(fn, *a, **k):
    try:
        fn(*a, **k)
    except ApiError as e:
        return e
    return None


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, 't.db')
        db.init_db(self.path)
        self.con = db.connect(self.path)
        A._setup.update(code='SETUP123', fails=0)

    def tearDown(self):
        self.con.close(); self.tmp.cleanup()

    def admin(self, name='boss'):
        u, tok = A.create_first_admin(self.con, 'SETUP123', name, 'The Boss', GOOD_PW)
        return u, tok

    def doctor(self, admin_user, name='dr.rao', pw=GOOD_PW):
        """Creates a doctor and completes the forced password change; returns (user, token)."""
        made = A.create_user(self.con, admin_user, {'username': name, 'fullName': 'Dr Rao', 'role': 'doctor'})
        u, tok = A.login(self.con, name, made['tempPassword'])
        A.change_password(self.con, u, made['tempPassword'], pw, tok)
        return A.get_user(self.con, u['id']), tok


class TestPasswords(unittest.TestCase):
    def test_hash_and_verify(self):
        h = A.hash_password('a-long-enough-pass')
        self.assertTrue(h.startswith('scrypt$') and 'a-long-enough-pass' not in h)
        self.assertTrue(A.verify_password('a-long-enough-pass', h))
        self.assertFalse(A.verify_password('a-long-enough-pasS', h))
        self.assertNotEqual(h, A.hash_password('a-long-enough-pass'))      # random salt
        self.assertFalse(A.verify_password('x', 'garbage')); self.assertFalse(A.verify_password('x', ''))

    def test_policy(self):
        self.assertIsNotNone(A.password_problem('short'))
        self.assertIsNotNone(A.password_problem('password123'))
        self.assertIsNotNone(A.password_problem('aaaaaaaaaaaa'))
        self.assertIsNotNone(A.password_problem('myboss-is-great', 'boss'))
        self.assertIsNotNone(A.password_problem(None)); self.assertIsNotNone(A.password_problem('x' * 201))
        self.assertIsNone(A.password_problem(GOOD_PW, 'boss'))

    def test_temp_password_is_acceptable_and_random(self):
        a, b = A.temp_password(), A.temp_password()
        self.assertNotEqual(a, b); self.assertIsNone(A.password_problem(a)); self.assertEqual(len(a), 14)


class TestSetup(Base):
    def test_first_admin_flow(self):
        self.assertTrue(A.needs_setup(self.con))
        self.assertEqual(errs(A.create_first_admin, self.con, 'WRONG', 'boss', 'Boss', GOOD_PW).status, 403)
        self.assertTrue(A.needs_setup(self.con))
        u, tok = self.admin()
        self.assertEqual((u['role'], u['active'], u['mustChange']), ('admin', True, False))
        self.assertFalse(A.needs_setup(self.con))
        self.assertEqual(A.user_for_session(self.con, tok)['username'], 'boss')

    def test_setup_cannot_run_twice(self):
        self.admin()
        A._setup.update(code='SETUP123')
        e = errs(A.create_first_admin, self.con, 'SETUP123', 'again', 'Again', GOOD_PW)
        self.assertEqual((e.status, e.code), (409, 'setup_done'))

    def test_setup_validates_fields_but_only_after_code(self):
        e = errs(A.create_first_admin, self.con, 'SETUP123', 'b', '', 'short')
        self.assertEqual(e.status, 422); self.assertTrue({'username', 'fullName', 'password'} <= set(e.errors))
        self.assertTrue(A.needs_setup(self.con))
        e = errs(A.create_first_admin, self.con, 'NOPE', 'b', '', 'short')
        self.assertEqual(e.status, 403)          # a wrong code reveals nothing about the other fields

    def test_code_is_case_and_space_tolerant(self):
        u, _ = A.create_first_admin(self.con, '  setup123 ', 'boss', 'The Boss', GOOD_PW)
        self.assertEqual(u['username'], 'boss')

    def test_code_rotates_after_five_wrong_guesses(self):
        import os; from unittest import mock
        with mock.patch.dict(os.environ):
            os.environ.pop('OSTEOCARE_SETUP_CODE', None)       # a fixed code (as used by the browser tests) deliberately never rotates, so ignore it here
            for _ in range(5):
                errs(A.create_first_admin, self.con, 'WRONG', 'boss', 'Boss', GOOD_PW)
            self.assertNotEqual(A._setup['code'], 'SETUP123')
            self.assertEqual(errs(A.create_first_admin, self.con, 'SETUP123', 'boss', 'Boss', GOOD_PW).status, 403)


class TestLogin(Base):
    def setUp(self):
        super().setUp(); self.admin()

    def test_good_login_creates_session_and_stores_only_a_hash(self):
        u, tok = A.login(self.con, 'BOSS', GOOD_PW)           # usernames are case-insensitive
        self.assertEqual(u['username'], 'boss')
        stored = [r[0] for r in self.con.execute('SELECT token_hash FROM sessions')]
        self.assertNotIn(tok, stored); self.assertTrue(all(len(h) == 64 for h in stored))
        self.assertIsNotNone(self.con.execute('SELECT last_login_at FROM users WHERE username=?', ('boss',)).fetchone()[0])

    def test_wrong_password_and_unknown_user_look_identical(self):
        a = errs(A.login, self.con, 'boss', 'nope-nope-nope'); b = errs(A.login, self.con, 'ghost', 'nope-nope-nope')
        self.assertEqual((a.status, a.message, a.code), (b.status, b.message, b.code)); self.assertEqual(a.status, 401)
        for bad in (None, 5, '', {'a': 1}):
            self.assertEqual(errs(A.login, self.con, bad, bad).status, 401)

    def test_lockout_after_five_failures_blocks_even_the_right_password(self):
        for i in range(5):
            self.assertEqual(errs(A.login, self.con, 'boss', 'wrong-pass-%d' % i).status, 401)
        e = errs(A.login, self.con, 'boss', GOOD_PW)
        self.assertEqual((e.status, e.code), (429, 'locked')); self.assertIn('minute', e.message)
        past = A._iso(A._now() - timedelta(minutes=1))
        self.con.execute('UPDATE users SET locked_until=?', (past,))              # time passes
        u, _ = A.login(self.con, 'boss', GOOD_PW); self.assertEqual(u['username'], 'boss')

    def test_success_resets_the_failure_counter(self):
        for _ in range(4): errs(A.login, self.con, 'boss', 'wrong-wrong-1')
        A.login(self.con, 'boss', GOOD_PW)
        for _ in range(4): errs(A.login, self.con, 'boss', 'wrong-wrong-1')
        self.assertEqual(errs(A.login, self.con, 'boss', 'wrong-wrong-1').status, 401)      # 5th since the reset, not yet locked out before this call

    def test_disabled_account_cannot_sign_in(self):
        boss = A.list_users(self.con)[0]
        made = A.create_user(self.con, boss, {'username': 'drx', 'fullName': 'Dr X', 'role': 'doctor'})
        A.update_user(self.con, boss, made['user']['id'], {'active': False})
        e = errs(A.login, self.con, 'drx', made['tempPassword'])
        self.assertEqual((e.status, e.code), (403, 'disabled'))


class TestSessions(Base):
    def setUp(self):
        super().setUp(); self.u, self.tok = self.admin()

    def test_logout_ends_session(self):
        A.logout(self.con, self.u, self.tok)
        self.assertIsNone(A.user_for_session(self.con, self.tok))

    def test_junk_tokens(self):
        for t in (None, '', 'x', 'a' * 500, 123):
            self.assertIsNone(A.user_for_session(self.con, t))

    def test_idle_expiry_and_sliding_refresh(self):
        old = A._iso(A._now() - timedelta(minutes=5))
        self.con.execute('UPDATE sessions SET last_seen=?, expires_at=?', (old, A._iso(A._now() + timedelta(hours=1))))
        before = self.con.execute('SELECT expires_at FROM sessions').fetchone()[0]
        self.assertIsNotNone(A.user_for_session(self.con, self.tok))
        self.assertGreater(self.con.execute('SELECT expires_at FROM sessions').fetchone()[0], before)      # refreshed
        self.con.execute('UPDATE sessions SET expires_at=?', (A._iso(A._now() - timedelta(seconds=1)),))
        self.assertIsNone(A.user_for_session(self.con, self.tok))
        self.assertEqual(self.con.execute('SELECT COUNT(*) FROM sessions').fetchone()[0], 0)

    def test_absolute_limit(self):
        self.con.execute('UPDATE sessions SET created_at=?', (A._iso(A._now() - A.ABSOLUTE - timedelta(minutes=1)),))
        self.assertIsNone(A.user_for_session(self.con, self.tok))

    def test_disabling_user_ends_sessions_immediately(self):
        d, dtok = self.doctor(self.u)
        self.assertIsNotNone(A.user_for_session(self.con, dtok))
        A.update_user(self.con, self.u, d['id'], {'active': False})
        self.assertIsNone(A.user_for_session(self.con, dtok))

    def doctor(self, a, name='dr.rao'):
        made = A.create_user(self.con, a, {'username': name, 'fullName': 'Dr Rao', 'role': 'doctor'})
        u, tok = A.login(self.con, name, made['tempPassword'])
        return u, tok


class TestAccounts(Base):
    def setUp(self):
        super().setUp(); self.a, self.atok = self.admin()

    def test_create_user_gives_temp_password_and_forces_change(self):
        made = A.create_user(self.con, self.a, {'username': 'dr.rao', 'fullName': ' Dr   Rao ', 'role': 'doctor'})
        self.assertEqual((made['user']['fullName'], made['user']['mustChange']), ('Dr Rao', True))
        self.assertNotIn('password', str(made['user']).lower().replace('mustchange', ''))
        u, tok = A.login(self.con, 'dr.rao', made['tempPassword'])
        self.assertTrue(A.user_for_session(self.con, tok)['mustChange'])
        A.change_password(self.con, u, made['tempPassword'], GOOD_PW, tok)
        self.assertFalse(A.user_for_session(self.con, tok)['mustChange'])

    def test_create_user_validation(self):
        self.assertEqual(errs(A.create_user, self.con, self.a, {'username': 'x', 'fullName': 'X', 'role': 'doctor'}).status, 422)
        self.assertEqual(errs(A.create_user, self.con, self.a, {'username': 'okname', 'fullName': 'X', 'role': 'root'}).status, 422)
        self.assertEqual(errs(A.create_user, self.con, self.a, {'username': 'okname', 'fullName': '', 'role': 'doctor'}).status, 422)
        self.assertEqual(errs(A.create_user, self.con, self.a, 'nope').status, 400)
        A.create_user(self.con, self.a, {'username': 'okname', 'fullName': 'X', 'role': 'doctor'})
        e = errs(A.create_user, self.con, self.a, {'username': 'OKNAME', 'fullName': 'Y', 'role': 'doctor'})
        self.assertEqual(e.status, 422); self.assertIn('username', e.errors)           # duplicates, ignoring case

    def test_cannot_disable_or_demote_yourself_or_the_last_admin(self):
        self.assertEqual(errs(A.update_user, self.con, self.a, self.a['id'], {'active': False}).status, 400)
        self.assertEqual(errs(A.update_user, self.con, self.a, self.a['id'], {'role': 'doctor'}).status, 400)
        made = A.create_user(self.con, self.a, {'username': 'adm2', 'fullName': 'Second Admin', 'role': 'admin'})
        A.update_user(self.con, self.a, made['user']['id'], {'active': False})        # ok: another admin remains (self)
        # the second admin is now the only other candidate; promote then try to remove the last active admin via a third party
        d = A.create_user(self.con, self.a, {'username': 'drdoc', 'fullName': 'Doc', 'role': 'doctor'})['user']
        A.update_user(self.con, self.a, d['id'], {'role': 'admin'})
        d_actor = {'id': d['id'], 'username': 'drdoc'}
        A.update_user(self.con, d_actor, self.a['id'], {'active': False})             # two active admins -> allowed
        e = errs(A.update_user, self.con, self.a, d['id'], {'role': 'doctor'})        # 'a' is disabled now; d is the last active admin
        self.assertEqual(e.status, 400)

    def test_update_can_rename_self(self):
        self.assertEqual(A.update_user(self.con, self.a, self.a['id'], {'fullName': 'Chief'})['fullName'], 'Chief')

    def test_reset_password_flow(self):
        d, dtok = self.doctor_user()
        self.assertEqual(errs(A.reset_password, self.con, self.a, self.a['id']).status, 400)
        r = A.reset_password(self.con, self.a, d['id'])
        self.assertIsNone(A.user_for_session(self.con, dtok))                          # old sessions revoked
        self.assertEqual(errs(A.login, self.con, 'dr.rao', GOOD_PW).status, 401)       # old password dead
        u, tok = A.login(self.con, 'dr.rao', r['tempPassword'])
        self.assertTrue(A.user_for_session(self.con, tok)['mustChange'])
        self.assertEqual(errs(A.reset_password, self.con, self.a, 9999).status, 404)

    def test_reset_clears_lockout(self):
        d, _ = self.doctor_user()
        for _ in range(5): errs(A.login, self.con, 'dr.rao', 'bad-bad-bad-1')
        self.assertEqual(errs(A.login, self.con, 'dr.rao', GOOD_PW).status, 429)
        r = A.reset_password(self.con, self.a, d['id'])
        A.login(self.con, 'dr.rao', r['tempPassword'])

    def test_change_password_rules_and_other_sessions(self):
        d, t1 = self.doctor_user()
        _, t2 = A.login(self.con, 'dr.rao', GOOD_PW)                                   # second device
        for cur, new, field in (('wrong', 'brand-new-pass-1', 'current'), (GOOD_PW, 'short', 'password'),
                                (GOOD_PW, GOOD_PW, 'password'), (GOOD_PW, 'dr.rao-pass-1', 'password')):
            e = errs(A.change_password, self.con, d, cur, new, t1)
            self.assertTrue(e and field in e.errors, (cur, new, e and e.errors))
        A.change_password(self.con, d, GOOD_PW, 'brand-new-pass-1', t1)
        self.assertIsNotNone(A.user_for_session(self.con, t1)); self.assertIsNone(A.user_for_session(self.con, t2))
        A.login(self.con, 'dr.rao', 'brand-new-pass-1')

    def doctor_user(self):
        made = A.create_user(self.con, self.a, {'username': 'dr.rao', 'fullName': 'Dr Rao', 'role': 'doctor'})
        u, tok = A.login(self.con, 'dr.rao', made['tempPassword'])
        A.change_password(self.con, u, made['tempPassword'], GOOD_PW, tok)
        return A.get_user(self.con, u['id']), tok


class TestAudit(Base):
    def test_events_are_recorded_without_patient_data(self):
        a, atok = self.admin()
        errs(A.login, self.con, 'boss', 'wrong-wrong-1')
        S.create_patient(self.con, PAT, a['id'])
        A.audit(self.con, a, 'patient_created', 'OC-0001', '', '10.0.0.5')
        A.logout(self.con, a, atok)
        rows = A.list_audit(self.con)['items']
        actions = [r['action'] for r in rows]
        self.assertEqual(actions[:2], ['logout', 'patient_created'])
        self.assertTrue({'setup', 'login_failed'} <= set(actions))
        blob = ' '.join(str(v) for r in rows for v in r.values())
        self.assertNotIn('Sunita', blob); self.assertNotIn('Patil', blob)
        self.assertEqual(rows[1]['target'], 'OC-0001'); self.assertEqual(rows[1]['ip'], '10.0.0.5')
        self.assertTrue(all(r['label'] for r in rows))

    def test_paging_and_filter(self):
        a, _ = self.admin()
        for i in range(7): A.audit(self.con, a, 'patient_updated', 'OC-%04d' % i)
        p1 = A.list_audit(self.con, limit=3); self.assertEqual(len(p1['items']), 3); self.assertIsNotNone(p1['next'])
        p2 = A.list_audit(self.con, limit=3, before=p1['next']); self.assertLess(p2['items'][0]['id'], p1['items'][-1]['id'])
        f = A.list_audit(self.con, action='setup'); self.assertEqual([r['action'] for r in f['items']], ['setup'])
        self.assertEqual(len(A.list_audit(self.con, limit=10 ** 6)['items']), 8)        # limit is capped, not an error

    def test_long_detail_is_trimmed(self):
        a, _ = self.admin(); A.audit(self.con, a, 'x', 't' * 500, 'd' * 900)
        r = A.list_audit(self.con)['items'][0]; self.assertEqual((len(r['target']), len(r['detail'])), (60, 300))


class TestCreatedBy(Base):
    def test_records_say_who_registered_them(self):
        a, _ = self.admin()
        p = S.create_patient(self.con, PAT, a['id'])
        self.assertEqual(p['createdBy'], 'The Boss')
        S.add_screening(self.con, p['id'], dict(source='simulated', level='low', label='Low', flags=[], rec='',
                                                f=dict(rom=1, peak=1, cadence=1, symmetry=1, duration=1)), a['id'])
        self.assertEqual(self.con.execute('SELECT created_by FROM screenings').fetchone()[0], a['id'])
        self.assertIsNone(S.create_patient(self.con, PAT)['createdBy'])                 # anonymous (old code path / tests)


class TestMigration(unittest.TestCase):
    def test_stage1_database_is_upgraded_in_place(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'old.db')
            con = sqlite3.connect(path)
            con.executescript("""CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
              CREATE TABLE patients (id TEXT PRIMARY KEY, name TEXT NOT NULL, age INTEGER NOT NULL, sex TEXT NOT NULL,
                phone TEXT NOT NULL DEFAULT '', height REAL, weight REAL, knee TEXT NOT NULL DEFAULT '', duration TEXT NOT NULL DEFAULT '',
                pain INTEGER, symptoms TEXT NOT NULL DEFAULT '[]', history TEXT NOT NULL DEFAULT '[]', notes TEXT NOT NULL DEFAULT '',
                consent INTEGER NOT NULL DEFAULT 0, consent_at TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
              CREATE TABLE screenings (id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id TEXT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
                date TEXT NOT NULL, source TEXT NOT NULL, level TEXT NOT NULL, label TEXT NOT NULL, flags TEXT NOT NULL DEFAULT '[]',
                rec TEXT NOT NULL DEFAULT '', features TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL);
              INSERT INTO patients(id,name,age,sex,consent,created_at,updated_at) VALUES('OC-0001','Old Record',70,'Male',1,'2026-01-01T00:00:00.000Z','2026-01-01T00:00:00.000Z');""")
            con.commit(); con.close()
            db.init_db(path); db.init_db(path)                                          # twice: must be repeatable
            con = db.connect(path)
            p = S.list_patients(con)
            self.assertEqual((p[0]['name'], p[0]['createdBy']), ('Old Record', None))
            self.assertTrue(A.needs_setup(con))
            con.close()


if __name__ == '__main__':
    unittest.main()
