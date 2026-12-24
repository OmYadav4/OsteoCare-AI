// Administrator page: accounts and the activity log. The server refuses everything here for non-admins; this page just uses it.
import { call, whoAmI } from './api.js';

const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const when = iso => { const d = new Date(iso); return isNaN(d) ? '' : d.toLocaleString(); };
let me = null, users = [], nextBefore = null;

const LABELS = {
  setup: 'First administrator created', login: 'Signed in', login_failed: 'Failed sign-in', account_locked: 'Account locked (too many wrong passwords)',
  logout: 'Signed out', password_changed: 'Changed own password', password_reset: 'Password reset by an admin', user_created: 'Account created',
  user_updated: 'Account changed', patient_created: 'Patient registered', patient_updated: 'Patient details edited', patient_deleted: 'Patient deleted',
  screening_added: 'Screening saved', patients_imported: 'Browser records imported'
};
const fail = m => { const b = $('#a-error'); b.textContent = m || ''; b.classList.toggle('hidden', !m); };

/* ---------- accounts ---------- */
function renderUsers() {
  $('#users').innerHTML = users.map(u => {
    const self = me && u.id === me.id;
    const status = (u.active ? '<span style="color:var(--teal)">Active</span>' : '<span style="color:var(--danger)">Disabled</span>') + (u.mustChange ? ' <small class="help-muted">· must choose a password</small>' : '');
    const acts = self ? '<small class="help-muted">this is you</small>' :
      `<button class="btn sm" data-reset="${u.id}">Reset password</button> <button class="btn sm" data-toggle="${u.id}">${u.active ? 'Disable' : 'Enable'}</button> <button class="btn sm" data-role="${u.id}">Make ${u.role === 'admin' ? 'doctor' : 'admin'}</button>`;
    return `<tr><td>${esc(u.username)}</td><td>${esc(u.fullName)}</td><td>${esc(u.role)}</td><td>${status}</td><td>${u.lastLoginAt ? esc(when(u.lastLoginAt)) : '<span class="help-muted">never</span>'}</td><td style="text-align:right;white-space:nowrap">${acts}</td></tr>`;
  }).join('');
}
async function loadUsers() {
  const r = await call('GET', '/users');
  if (!r.ok) { fail(r.message); return; }
  fail(''); users = r.data; renderUsers();
}
function secret(title, pw) {
  $('#secret-title').textContent = title; $('#secret-pw').textContent = pw; $('#secret').classList.remove('hidden');
  $('#secret-copy').textContent = 'Copy'; $('#secret').scrollIntoView({ block: 'nearest' });
}
$('#secret-close').addEventListener('click', () => { $('#secret').classList.add('hidden'); $('#secret-pw').textContent = ''; });
$('#secret-copy').addEventListener('click', async () => {
  const t = $('#secret-pw').textContent;
  try { await navigator.clipboard.writeText(t); $('#secret-copy').textContent = 'Copied'; } catch { $('#secret-copy').textContent = 'Select and copy it by hand'; }
});

$('#users').addEventListener('click', async e => {
  const reset = e.target.closest('[data-reset]'), tog = e.target.closest('[data-toggle]'), role = e.target.closest('[data-role]');
  const id = +(reset || tog || role || {}).dataset?.[reset ? 'reset' : tog ? 'toggle' : 'role'];
  const u = users.find(x => x.id === id); if (!u) return;
  fail('');
  if (reset) {
    if (!confirm(`Reset the password for ${u.fullName} (${u.username})? They will be signed out everywhere and must choose a new password.`)) return;
    const r = await call('POST', `/users/${id}/reset-password`);
    if (!r.ok) return fail(r.message);
    secret(`New temporary password for ${u.username}:`, r.data.tempPassword);
  } else if (tog) {
    if (u.active && !confirm(`Disable ${u.fullName} (${u.username})? They will be signed out immediately and cannot sign in until you enable the account again.`)) return;
    const r = await call('PUT', `/users/${id}`, { active: !u.active });
    if (!r.ok) return fail(r.message);
  } else if (role) {
    const to = u.role === 'admin' ? 'doctor' : 'admin';
    if (!confirm(`Make ${u.fullName} (${u.username}) ${to === 'admin' ? 'an administrator' : 'a doctor'}? They will be signed out and must sign in again.`)) return;
    const r = await call('PUT', `/users/${id}`, { role: to });
    if (!r.ok) return fail(r.message);
  }
  await loadUsers(); loadLog(true);
});

$('#f-user').addEventListener('submit', async e => {
  e.preventDefault(); fail('');
  document.querySelectorAll('[id^="e-n-"]').forEach(x => { x.textContent = ''; });
  const b = $('#n-save'); b.disabled = true;
  const r = await call('POST', '/users', { fullName: $('#n-name').value, username: $('#n-user').value, role: $('#n-role').value });
  b.disabled = false;
  if (!r.ok) {
    let any = false;
    for (const [k, v] of Object.entries(r.errors || {})) { const el = document.getElementById('e-n-' + k); if (el) { el.textContent = v; any = true; } }
    if (!any) fail(r.message);
    return;
  }
  $('#f-user').reset();
  secret(`Account created: ${r.data.user.username}. Temporary password:`, r.data.tempPassword);
  await loadUsers(); loadLog(true);
});

/* ---------- activity log ---------- */
async function loadLog(reset) {
  const action = $('#l-filter').value;
  const q = `?limit=50${!reset && nextBefore ? '&before=' + nextBefore : ''}${action ? '&action=' + encodeURIComponent(action) : ''}`;
  const r = await call('GET', '/audit' + q);
  if (!r.ok) { fail(r.message); return; }
  if (reset) $('#log').innerHTML = '';
  $('#log').insertAdjacentHTML('beforeend', r.data.items.map(i => `<tr><td>${esc(when(i.at))}</td><td>${esc(i.username || '—')}</td><td>${esc(LABELS[i.action] || i.action)}</td><td>${esc(i.target)}</td><td>${esc(i.detail)}</td><td>${esc(i.ip)}</td></tr>`).join(''));
  nextBefore = r.data.next;
  $('#l-more').classList.toggle('hidden', !nextBefore);
  $('#log-empty').classList.toggle('hidden', !!$('#log').children.length);
}
$('#l-filter').innerHTML = '<option value="">Everything</option>' + Object.entries(LABELS).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('');
$('#l-filter').addEventListener('change', () => loadLog(true));
$('#l-refresh').addEventListener('click', () => loadLog(true));
$('#l-more').addEventListener('click', () => loadLog(false));

(async () => {
  me = await whoAmI();
  if (!me || me.role !== 'admin') return;       // guard.js shows the explanation; the server would refuse these calls anyway
  await loadUsers(); await loadLog(true);
})();
