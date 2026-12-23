// Shared patient-record helpers (browser localStorage until the backend exists).
import { store } from './gait.js';

export const loadPatients = () => store.get('patients', []);

export function nextId(list = loadPatients()) {
  const n = list.reduce((m, p) => Math.max(m, +String(p.id).replace(/\D/g, '') || 0), 0) + 1;
  return 'OC-' + String(n).padStart(4, '0');
}

/** Adds a patient. Re-reads storage first so a second open tab cannot cause a duplicate ID.
 *  Returns { ok, patient } and ok=false if the browser refused to save (full / private mode). */
export function addPatient(fields) {
  const list = loadPatients();
  const patient = { ...fields, id: nextId(list), created: new Date().toISOString(), screenings: [] };
  list.push(patient);
  return store.set('patients', list) ? { ok: true, patient } : { ok: false, patient: null };
}

export const norm = s => String(s ?? '').trim().toLowerCase().replace(/\s+/g, ' ');
export const digits = s => String(s ?? '').replace(/\D/g, '');

/** Likely duplicate = same name (ignoring case/spacing) and same age, or same phone number. */
export function findDuplicate(name, age, phone, list = loadPatients()) {
  const ph = digits(phone);
  return list.find(p => (norm(p.name) === norm(name) && +p.age === +age) || (ph.length >= 7 && digits(p.phone) === ph)) || null;
}

/* ---- local (browser-only) versions of the other operations, used when no server is running ---- */
export function addScreeningLocal(id, scr) {
  const list = loadPatients(), p = list.find(x => x.id === id);
  if (!p) return { ok: false, message: 'Patient not found.' };
  (p.screenings = p.screenings || []).push({ date: new Date().toISOString(), ...scr });
  return store.set('patients', list) ? { ok: true } : { ok: false, message: 'This browser refused to save the screening (storage full or private mode).' };
}
export function deleteLocal(id) {
  const list = loadPatients();
  return store.set('patients', list.filter(p => p.id !== id)) ? { ok: true } : { ok: false, message: 'This browser refused to save the change.' };
}

export const getLocal = id => loadPatients().find(p => p.id === id) || null;
/** Edits clinical details only. ID, consent, creation time and screenings are never touched here. */
export function updateLocal(id, f) {
  const list = loadPatients(), p = list.find(x => x.id === id);
  if (!p) return { ok: false, message: 'Patient not found.' };
  ['name', 'age', 'sex', 'phone', 'h', 'w', 'knee', 'duration', 'pain', 'symptoms', 'history', 'notes'].forEach(k => { p[k] = f[k]; });
  p.updated = new Date().toISOString();
  return store.set('patients', list) ? { ok: true, patient: p } : { ok: false, message: 'This browser refused to save the change (storage full or private mode). Nothing was changed.' };
}
