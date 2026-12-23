// Login page: first-run setup, sign in, and (forced or voluntary) password change. Server mode only.
import { getMode, call } from './api.js';

const $ = s => document.querySelector(s);
const params = new URLSearchParams(location.search);
const PANELS = ['checking', 'local', 'setup', 'signin', 'change'];
// Only plain page names are allowed as the place to go next (never another website).
const safeNext = n => (/^[a-z]+\.html(\?[\w=&.%-]*)?$/i.test(n || '') && !/^login\.html/i.test(n) ? n : null);
const next = safeNext(params.get('next'));
const go = fallback => location.replace(next || fallback);

function show(name, title) {
  PANELS.forEach(p => $('#p-' + p).classList.toggle('hidden', p !== name));
  if (title) { $('#l-title').innerHTML = title; }
  const first = $('#p-' + name + ' input'); if (first) first.focus();
}
function clearErrors(prefix) { document.querySelectorAll(`[id^="e-${prefix}-"]`).forEach(e => { e.textContent = ''; }); }
function showErrors(prefix, errors, general, fallbackBox) {
  clearErrors(prefix);
  let shown = false;
  for (const [k, v] of Object.entries(errors || {})) { const el = document.getElementById(`e-${prefix}-${k}`); if (el) { el.textContent = v; shown = true; } }
  if (!shown || general) $(fallbackBox).textContent = general || 'Something went wrong.';
}
const busy = (btn, on, label) => { btn.disabled = on; if (label) btn.textContent = on ? 'Please wait…' : label; };

/* ---------- first-run setup ---------- */
$('#f-setup').addEventListener('submit', async e => {
  e.preventDefault(); clearErrors('s'); $('#e-setup').textContent = '';
  if ($('#s-pw').value !== $('#s-pw2').value) { $('#e-s-pw2').textContent = 'The two passwords are different.'; return; }
  const b = $('#b-setup'); busy(b, true, 'Create administrator');
  const r = await call('POST', '/auth/setup', { setupCode: $('#s-code').value, fullName: $('#s-name').value, username: $('#s-user').value, password: $('#s-pw').value });
  busy(b, false, 'Create administrator');
  if (r.ok) { $('#s-pw').value = $('#s-pw2').value = ''; go('admin.html'); return; }
  if (r.code === 'setup_done') { show('signin', 'Sign <span class="grad">in</span>'); $('#e-signin').textContent = r.message; return; }
  const errs = { ...r.errors }; if (errs.code) { errs['code'] = errs.code; }
  clearErrors('s');
  for (const [k, v] of Object.entries(errs)) { const el = document.getElementById(k === 'code' ? 'e-s-code' : `e-s-${k}`); if (el) el.textContent = v; }
  if (!Object.keys(errs).length) $('#e-setup').textContent = r.message;
});

/* ---------- sign in ---------- */
$('#f-signin').addEventListener('submit', async e => {
  e.preventDefault(); $('#e-signin').textContent = '';
  const b = $('#b-signin'); busy(b, true, 'Sign in');
  const r = await call('POST', '/auth/login', { username: $('#i-user').value, password: $('#i-pw').value });
  busy(b, false, 'Sign in');
  if (!r.ok) { $('#e-signin').textContent = r.message; $('#i-pw').value = ''; $('#i-pw').focus(); return; }
  $('#i-pw').value = '';
  if (r.data.mustChange) { startChange(true); return; }
  go('dashboard.html');
});

/* ---------- change password ---------- */
function startChange(forced) {
  $('#c-intro').textContent = forced ? 'You are using a temporary password. Choose your own before you continue.' : 'Enter your current password, then choose a new one. Your other sessions will be signed out.';
  $('#c-cancel').classList.toggle('hidden', forced);
  if (!forced) $('#c-cancel').setAttribute('href', next || 'dashboard.html');
  show('change', forced ? 'Set your <span class="grad">password</span>' : 'Change <span class="grad">password</span>');
}
$('#f-change').addEventListener('submit', async e => {
  e.preventDefault(); clearErrors('c'); $('#e-change').textContent = '';
  if ($('#c-new').value !== $('#c-new2').value) { $('#e-c-pw2').textContent = 'The two passwords are different.'; return; }
  const b = $('#b-change'); busy(b, true, 'Change password');
  const r = await call('POST', '/auth/password', { current: $('#c-cur').value, new: $('#c-new').value });
  busy(b, false, 'Change password');
  if (r.ok) { $('#c-cur').value = $('#c-new').value = $('#c-new2').value = ''; go('dashboard.html'); return; }
  showErrors('c', r.errors, r.status === 401 ? 'Your session ended. Please sign in again.' : '', '#e-change');
  if (r.status === 401) show('signin', 'Sign <span class="grad">in</span>');
});

/* ---------- start ---------- */
(async () => {
  if ((await getMode()) !== 'server') { show('local', 'Local <span class="grad">mode</span>'); return; }
  const st = await call('GET', '/auth/status');
  if (st.ok && st.data.setupRequired) { show('setup', 'Set up <span class="grad">OsteoCare</span>'); return; }
  const me = await call('GET', '/auth/me');
  if (me.ok) {
    if (me.data.mustChange) startChange(true);
    else if (params.has('change')) startChange(false);
    else go('dashboard.html');
    return;
  }
  show('signin', 'Sign <span class="grad">in</span>');
})();
