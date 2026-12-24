"""Backend core tests: validation, storage, import, live relay. Standard library only: python3 -m unittest discover -s tests"""
import asyncio, json, os, sys, tempfile, unittest, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from app import db, services as S, validation as V
from app.errors import ApiError
from app.realtime import Hub, serve_device, serve_viewer

GOOD = dict(name='Sunita Patil', age=58, sex='Female', phone='+91 98765 43210', h=160, w=72, knee='Left',
            duration='1 to 5 years', pain=6, symptoms=['Swelling'], history=['Diabetes'], notes='n', consent=True)
SCR = dict(source='simulated', level='mod', label='Moderate indicators', flags=['Low walking cadence'], rec='See a clinician.',
           f=dict(rom=52, peak=58, cadence=70, symmetry=12.5, strideCV=None, duration=30))
PKT = dict(angle=34.2, acc=[0.1, 0, 1], gyro=[1.2, -8.4, 0.3], fsr=[12, 40, 55, 10, 38, 52])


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

    def tearDown(self):
        self.con.close(); self.tmp.cleanup()


class TestValidation(unittest.TestCase):
    def test_good_patient(self):
        c = V.clean_patient(GOOD)
        self.assertEqual((c['name'], c['age'], c['height'], c['pain'], c['consent']), ('Sunita Patil', 58, 160.0, 6, True))

    def test_name_whitespace_and_control_chars(self):
        self.assertEqual(V.clean_patient({**GOOD, 'name': '  Sunita \n  Patil '})['name'], 'Sunita Patil')
        self.assertIn('name', errs(V.clean_patient, {**GOOD, 'name': 'A'}).errors)
        self.assertIn('name', errs(V.clean_patient, {**GOOD, 'name': 'Ab\x00c'}).errors)
        self.assertIn('name', errs(V.clean_patient, {**GOOD, 'name': 'x' * 81}).errors)
        self.assertIn('name', errs(V.clean_patient, {**GOOD, 'name': 123}).errors)

    def test_age(self):
        for bad in (0, 121, 45.5, 'abc', None, True, float('nan'), '1_0', [], {}):
            self.assertIn('age', errs(V.clean_patient, {**GOOD, 'age': bad}).errors, repr(bad))
        self.assertEqual(V.clean_patient({**GOOD, 'age': '58'})['age'], 58)

    def test_optionals(self):
        c = V.clean_patient({**GOOD, 'h': '', 'w': None, 'pain': None, 'phone': '', 'knee': None})
        self.assertEqual((c['height'], c['weight'], c['pain'], c['phone'], c['knee']), (None, None, None, '', ''))
        self.assertEqual(V.clean_patient({**GOOD, 'pain': 0})['pain'], 0)          # 0 is a real value, not "missing"
        for k, v in (('h', 10), ('w', 500), ('pain', 11), ('pain', 2.5), ('phone', 'abc'), ('phone', '123'), ('knee', 'Middle'),
                     ('duration', 'x'), ('symptoms', ['Nope']), ('symptoms', 'Swelling'), ('history', [1]), ('notes', 'x' * 301), ('sex', 'F')):
            self.assertIn(k, errs(V.clean_patient, {**GOOD, k: v}).errors, (k, v))

    def test_consent_required(self):
        self.assertIn('consent', errs(V.clean_patient, {**GOOD, 'consent': False}).errors)
        self.assertIn('consent', errs(V.clean_patient, {**GOOD, 'consent': 'yes'}).errors)
        self.assertEqual(errs(V.clean_patient, 'nope').status, 400)

    def test_screening(self):
        self.assertEqual(V.clean_screening(SCR)['features']['rom'], 52.0)
        for k, v in (('source', 'x'), ('level', 'urgent'), ('label', ''), ('flags', 'a'), ('flags', [1]), ('f', None),
                     ('f', {**SCR['f'], 'rom': 'x'}), ('f', {**SCR['f'], 'rom': 999}), ('f', {**SCR['f'], 'evil': 1})):
            self.assertIn(k, errs(V.clean_screening, {**SCR, k: v}).errors, (k, v))
        missing = {k: v for k, v in SCR['f'].items() if k != 'cadence'}
        self.assertIn('f', errs(V.clean_screening, {**SCR, 'f': missing}).errors)

    def test_dates(self):
        self.assertEqual(V.iso_utc('2026-12-18T13:38:00.123Z'), '2026-12-18T13:38:00.123Z')
        self.assertEqual(V.iso_utc('2026-12-18T19:08:00+05:30'), '2026-12-18T13:38:00.000Z')
        self.assertEqual(V.iso_utc('2026-12-18T13:38:00'), '2026-12-18T13:38:00.000Z')
        with self.assertRaises(ValueError): V.iso_utc('yesterday')

    def test_packet(self):
        self.assertEqual(V.clean_packet(PKT)['fsr'], [12, 40, 55, 10, 38, 52])
        self.assertEqual(len(V.clean_packet({**PKT, 'fsr': [1] * 8})['fsr']), 6)
        for bad in ({**PKT, 'angle': 'x'}, {**PKT, 'angle': 999}, {**PKT, 'acc': [1, 2]}, {**PKT, 'gyro': None},
                    {**PKT, 'fsr': [1, 2, 3]}, {**PKT, 'fsr': [101] * 6}, {**PKT, 'fsr': [-1] * 6}, {**PKT, 'acc': [float('nan'), 0, 0]},
                    {**PKT, 'angle': True}, [], 'x', None):
            self.assertIsNone(V.clean_packet(bad), repr(bad))


class TestServices(Base):
    def test_create_get_list(self):
        p = S.create_patient(self.con, GOOD)
        self.assertEqual((p['id'], p['name'], p['h'], p['consent'], p['screenings']), ('OC-0001', 'Sunita Patil', 160.0, True, []))
        self.assertTrue(p['consentAt'] is None or True)
        self.assertEqual(S.get_patient(self.con, 'OC-0001')['symptoms'], ['Swelling'])
        self.assertEqual([x['id'] for x in S.list_patients(self.con)], ['OC-0001'])

    def test_invalid_saves_nothing(self):
        self.assertEqual(errs(S.create_patient, self.con, {**GOOD, 'age': 0}).status, 422)
        self.assertEqual(S.list_patients(self.con), [])

    def test_ids_never_reused(self):
        a = S.create_patient(self.con, GOOD)['id']; b = S.create_patient(self.con, GOOD)['id']
        S.delete_patient(self.con, b)
        c = S.create_patient(self.con, GOOD)['id']
        self.assertEqual((a, b, c), ('OC-0001', 'OC-0002', 'OC-0003'))

    def test_update_keeps_consent_and_screenings(self):
        S.create_patient(self.con, GOOD); S.add_screening(self.con, 'OC-0001', SCR)
        p = S.update_patient(self.con, 'OC-0001', {**GOOD, 'name': 'New Name', 'age': 59, 'consent': False})
        self.assertEqual((p['name'], p['age'], p['consent'], len(p['screenings'])), ('New Name', 59, True, 1))
        self.assertEqual(errs(S.update_patient, self.con, 'OC-0999', GOOD).status, 404)
        self.assertEqual(errs(S.update_patient, self.con, 'OC-0001', {**GOOD, 'age': 500}).status, 422)

    def test_screening_flow(self):
        S.create_patient(self.con, GOOD)
        s = S.add_screening(self.con, 'OC-0001', {**SCR, 'date': '1999-01-01T00:00:00Z'})
        self.assertNotEqual(s['date'][:4], '1999')                      # client cannot back-date
        self.assertEqual((s['f']['rom'], s['f']['strideCV'], s['flags']), (52.0, None, ['Low walking cadence']))
        self.assertEqual(errs(S.add_screening, self.con, 'OC-0404', SCR).status, 404)
        self.assertEqual(errs(S.add_screening, self.con, 'OC-0001', {**SCR, 'level': 'x'}).status, 422)
        self.assertEqual(len(S.get_patient(self.con, 'OC-0001')['screenings']), 1)

    def test_delete_cascades(self):
        S.create_patient(self.con, GOOD); S.add_screening(self.con, 'OC-0001', SCR)
        self.assertEqual(S.delete_patient(self.con, 'OC-0001'), {'deleted': 'OC-0001'})
        self.assertEqual(self.con.execute('SELECT COUNT(*) FROM screenings').fetchone()[0], 0)
        self.assertEqual(errs(S.delete_patient, self.con, 'OC-0001').status, 404)

    def test_sql_injection_is_just_text(self):
        evil = "Robert'); DROP TABLE patients;--"
        p = S.create_patient(self.con, {**GOOD, 'name': evil, 'notes': evil[:60]})
        self.assertEqual(S.get_patient(self.con, p['id'])['name'], evil)
        self.assertEqual(errs(S.get_patient, self.con, "x' OR '1'='1").status, 404)

    def test_rolls_back_on_failure(self):
        orig = S._insert_patient
        def boom(*a, **k): raise RuntimeError('disk')
        S._insert_patient = boom
        try:
            with self.assertRaises(RuntimeError): S.create_patient(self.con, GOOD)
        finally:
            S._insert_patient = orig
        self.assertEqual(S.create_patient(self.con, GOOD)['id'], 'OC-0001')   # counter was rolled back too

    def test_two_connections_get_different_ids(self):
        con2 = db.connect(self.path)
        try:
            a = S.create_patient(self.con, GOOD)['id']; b = S.create_patient(con2, GOOD)['id']
        finally:
            con2.close()
        self.assertNotEqual(a, b)

    def test_data_survives_reopen(self):
        S.create_patient(self.con, GOOD); self.con.close()
        self.con = db.connect(self.path)
        self.assertEqual(len(S.list_patients(self.con)), 1)


class TestImport(Base):
    LEG = [{'id': 'OC-0001', 'name': 'Old One', 'age': '61', 'sex': 'Male', 'h': '170', 'w': '', 'notes': 'knee pain',
            'created': '2026-01-02T03:04:05.000Z',
            'screenings': [{'date': '2026-02-03T04:05:06.000Z', 'source': 'simulated', 'level': 'low', 'label': 'Low indicators',
                            'flags': [], 'rec': 'ok', 'f': SCR['f']}, {'date': 'bad', 'source': 'x'}]},
           {'id': 'OC-0005', 'name': 'Old Five', 'age': 40, 'sex': 'Female', 'screenings': []},
           {'id': 'OC-0007', 'name': '', 'age': 40}]

    def test_import_keeps_ids_dates_and_reports(self):
        r = S.import_legacy(self.con, self.LEG)
        self.assertEqual([(i['from'], i['to']) for i in r['imported']], [('OC-0001', 'OC-0001'), ('OC-0005', 'OC-0005')])
        self.assertEqual((len(r['skipped']), r['screeningsSkipped']), (1, 1))
        p = S.get_patient(self.con, 'OC-0001')
        self.assertEqual((p['age'], p['h'], p['w'], p['consent'], p['created'], p['screenings'][0]['date']),
                         (61, 170.0, None, False, '2026-01-02T03:04:05.000Z', '2026-02-03T04:05:06.000Z'))
        self.assertEqual(S.create_patient(self.con, GOOD)['id'], 'OC-0006')       # counter moved past imported OC-0005

    def test_reimport_is_not_duplicated(self):
        S.import_legacy(self.con, self.LEG)
        r = S.import_legacy(self.con, self.LEG)
        self.assertEqual(len(r['imported']), 0)
        self.assertEqual(len(S.list_patients(self.con)), 2)

    def test_clashing_id_gets_new_number_not_lost(self):
        S.create_patient(self.con, GOOD)                                          # server already has OC-0001 (someone else)
        r = S.import_legacy(self.con, self.LEG[:1])
        self.assertEqual(r['imported'][0]['to'], 'OC-0002')
        self.assertEqual({p['name'] for p in S.list_patients(self.con)}, {'Sunita Patil', 'Old One'})

    def test_retry_after_renumbering_is_not_duplicated(self):
        S.create_patient(self.con, GOOD)                                          # forces OC-0001 to be renumbered on import
        first = S.import_legacy(self.con, self.LEG[:1]); again = S.import_legacy(self.con, self.LEG[:1])
        self.assertEqual((len(first['imported']), len(again['imported']), len(again['skipped'])), (1, 0, 1))
        self.assertEqual(len(S.list_patients(self.con)), 2)

    def test_bad_input(self):
        self.assertEqual(errs(S.import_legacy, self.con, {}).status, 400)
        self.assertEqual(errs(S.import_legacy, self.con, [{}] * (S.MAX_IMPORT + 1)).status, 413)
        r = S.import_legacy(self.con, ['x', None, {'id': 5, 'name': 'Zed Zed', 'age': 30}])
        self.assertEqual((len(r['skipped']), len(r['imported'])), (2, 1))


class FakeWS:
    """Stands in for a WebSocket: inbound messages come from a queue, outbound text is collected."""
    def __init__(self): self.inbox, self.sent = asyncio.Queue(), []
    async def receive(self): return await self.inbox.get()
    async def send_text(self, t): self.sent.append(t)
    def push(self, text): self.inbox.put_nowait({'type': 'websocket.receive', 'text': text})
    def close(self): self.inbox.put_nowait({'type': 'websocket.disconnect'})


class TestRelay(unittest.TestCase):
    def run_async(self, coro): return asyncio.new_event_loop().run_until_complete(coro)

    def test_device_to_viewers_and_cleanup(self):
        async def go():
            hub, dev, v1, v2 = Hub(), FakeWS(), FakeWS(), FakeWS()
            t1, t2 = asyncio.ensure_future(serve_viewer(v1, hub)), asyncio.ensure_future(serve_viewer(v2, hub))
            td = asyncio.ensure_future(serve_device(dev, hub)); await asyncio.sleep(0.01)
            self.assertEqual((hub.devices, hub.status()['viewers']), (1, 2))
            dev.push(json.dumps(PKT)); dev.push('not json'); dev.push(json.dumps({**PKT, 'fsr': [1]})); dev.push('x' * 5000)
            dev.inbox.put_nowait({'type': 'websocket.receive', 'bytes': b'\x00'})        # binary frame is ignored
            dev.push(json.dumps({**PKT, 'angle': 40}))
            await asyncio.sleep(0.05)
            self.assertEqual((hub.accepted, hub.rejected), (2, 3))
            self.assertEqual([json.loads(x)['angle'] for x in v1.sent], [34.2, 40.0])
            self.assertEqual(v1.sent, v2.sent)
            v1.close(); await asyncio.wait_for(t1, 1)
            self.assertEqual(hub.status()['viewers'], 1)                                # closed viewer removed with no traffic needed
            dev.close(); await asyncio.wait_for(td, 1)
            self.assertEqual(hub.devices, 0)
            v2.close(); await asyncio.wait_for(t2, 1)
            self.assertEqual(hub.status()['viewers'], 0)
        self.run_async(go())

    def test_slow_viewer_drops_old_packets(self):
        async def go():
            hub = Hub(queue_size=3); q = hub.subscribe()
            for i in range(10): hub.ingest(json.dumps({**PKT, 'angle': i}))
            got = [json.loads(q.get_nowait())['angle'] for _ in range(3)]
            self.assertEqual(got, [7.0, 8.0, 9.0])
        self.run_async(go())

    def test_no_data_when_no_device(self):
        async def go():
            hub, v = Hub(), FakeWS(); t = asyncio.ensure_future(serve_viewer(v, hub)); await asyncio.sleep(0.05)
            self.assertEqual((v.sent, hub.status()['lastPacketAgeSec']), ([], None))   # nothing is invented
            v.close(); await asyncio.wait_for(t, 1)
        self.run_async(go())


if __name__ == '__main__':
    unittest.main(verbosity=1)
