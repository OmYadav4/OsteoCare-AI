// One door to patient data. Server mode (backend running) or local mode (this browser only).
// The mode is decided once per page load. If the server stops mid-session we report an error rather than
// quietly switching to local storage, which would split a patient's records across two places.
import { store } from './gait.js';
import * as local from './patients.js';

let modePromise = null;

async function probe() {
  const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 2500);
  try {
    const r = await fetch('/api/health', { cache: 'no-store', signal: ctl.signal });
    if (!r.ok) return 'local';
    const j = await r.json();
    return j && j.ok === true && j.service === 'osteocare' ? 'server' : 'local';
  } catch { return 'local'; } finally { clearTimeout(t); }
}
export const getMode = () => (modePromise = modePromise || probe());

/* Who is looking at this page? Quiet check: unlike call(), a 401 here does NOT send the visitor to the login page.
   Returns { mode: 'local' | 'server', user: null | {username, fullName, role, mustChange} }.
   user === null in server mode means a signed-out VISITOR: demo pages stay open, patient data stays closed (the server enforces that). */
let whoPromise = null;
export const whoami = () => (whoPromise = whoPromise || (async () => {
  if ((await getMode()) !== 'server') return { mode: 'local', user: null };
  try {
    const r = await fetch('/api/auth/me', { cache: 'no-store' });
    if (r.ok) { const j = await r.json(); if (j && j.username) return { mode: 'server', user: j }; }
  } catch { /* unreachable: treated as signed out */ }
  return { mode: 'server', user: null };
})());
export const isVisitor = async () => { const w = await whoami(); return w.mode === 'server' && !w.user; };

/* Signing in. If the server says the session is missing/expired (401) or a temporary password must be changed, go to the login page. */
let leaving = false;
function toLogin(change) {
  if (leaving || /(^|\/)login\.html$/.test(location.pathname)) return;
  leaving = true;
  const here = (location.pathname.split('/').pop() || 'index.html') + location.search;
  location.replace('login.html?next=' + encodeURIComponent(here) + (change ? '&change=1' : ''));
}
const QUIET = ['/auth/login', '/auth/setup', '/auth/password'];      // these report 401/422 themselves on the login page

export async function call(method, path, body) {
  let r;
  try {
    r = await fetch('/api' + path, { method, cache: 'no-store', headers: body === undefined ? undefined : { 'Content-Type': 'application/json' }, body: body === undefined ? undefined : JSON.stringify(body) });
  } catch { return { ok: false, status: 0, message: 'Could not reach the server. Check that it is still running. Nothing was saved.', errors: {} }; }
  let j = null; try { j = await r.json(); } catch { /* non-JSON error page */ }
  if (r.ok) return { ok: true, status: r.status, data: j };
  if (r.status === 401 && !QUIET.includes(path)) toLogin();
  if (r.status === 403 && j && j.code === 'password_change_required') toLogin(true);
  return { ok: false, status: r.status, code: j && j.code, message: (j && j.error) || `The server rejected the request (${r.status}).`, errors: (j && j.errors) || {} };
}

export async function listPatients() {
  if ((await getMode()) !== 'server') return { ok: true, patients: local.loadPatients() };
  const r = await call('GET', '/patients');
  return r.ok ? { ok: true, patients: r.data } : { ok: false, message: r.message, patients: [] };
}

export async function createPatient(fields) {
  if ((await getMode()) !== 'server') {
    const r = local.addPatient(fields);
    return r.ok ? r : { ok: false, errors: {}, message: 'The patient could not be saved. This browser refused to store the data (storage may be full, or private browsing is on). Nothing was registered.' };
  }
  const r = await call('POST', '/patients', fields);
  return r.ok ? { ok: true, patient: r.data } : { ok: false, errors: r.errors, message: r.message };
}

export async function getPatient(id) {
  if ((await getMode()) !== 'server') { const p = local.getLocal(id); return p ? { ok: true, patient: p } : { ok: false, status: 404, message: 'Patient not found.' }; }
  const r = await call('GET', '/patients/' + encodeURIComponent(id));
  return r.ok ? { ok: true, patient: r.data } : { ok: false, status: r.status, message: r.message };
}

export async function updatePatient(id, fields) {
  if ((await getMode()) !== 'server') return local.updateLocal(id, fields);
  const r = await call('PUT', '/patients/' + encodeURIComponent(id), fields);
  return r.ok ? { ok: true, patient: r.data } : { ok: false, errors: r.errors, message: r.message };
}

export async function deletePatient(id) {
  if ((await getMode()) !== 'server') return local.deleteLocal(id);
  const r = await call('DELETE', '/patients/' + encodeURIComponent(id));
  return r.ok ? { ok: true } : { ok: false, message: r.message };
}

export async function addScreening(id, scr) {
  if ((await getMode()) !== 'server') return local.addScreeningLocal(id, scr);
  const r = await call('POST', `/patients/${encodeURIComponent(id)}/screenings`, scr);
  return r.ok ? { ok: true } : { ok: false, message: r.message };
}

/* ---- moving records saved in this browser onto the server ---- */
export const browserPatients = () => local.loadPatients();

export async function importBrowserData() {
  const items = local.loadPatients();
  const r = await call('POST', '/import', items);
  if (!r.ok) return { ok: false, message: r.message };
  const done = new Set([...r.data.imported.map(i => i.from), ...r.data.skipped.filter(s => s.reason === 'Already on the server.').map(s => s.id)]);
  const failed = r.data.skipped.filter(s => s.reason !== 'Already on the server.');
  // Only remove the browser copy when every record is safely on the server.
  let removed = false;
  if (!failed.length && items.every(p => done.has(p.id))) removed = store.set('patients', []);
  return { ok: true, imported: r.data.imported.length, already: r.data.skipped.length - failed.length, failed, screeningsSkipped: r.data.screeningsSkipped, removed };
}

/* ---- who is signed in (server mode only) ---- */
let mePromise = null;
export function whoAmI() {
  return (mePromise = mePromise || (async () => {
    if ((await getMode()) !== 'server') return null;
    const r = await call('GET', '/auth/me');
    return r.ok ? r.data : null;
  })());
}
