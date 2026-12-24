import { store } from './gait.js';
import { printReport } from './report.js';
import { getMode, listPatients, deletePatient, browserPatients, importBrowserData, whoAmI, call } from './api.js';

const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
let patients = [], me = null;
const canDelete = () => !me || me.role === 'admin';      // local mode (no accounts): yes; server mode: administrators only
let riskChart, timeChart, current = null;
const last = p => (p.screenings || []).slice(-1)[0];
const cls = l => ({ low: 'risk-low', mod: 'risk-mod', high: 'risk-high' }[l]);

function filtered() {
  const q = $('#q').value.trim().toLowerCase(), d1 = $('#d1').value, d2 = $('#d2').value;
  return patients.filter(p => {
    if (q && !(p.name.toLowerCase().includes(q) || p.id.toLowerCase().includes(q))) return false;
    if (d1 || d2) {
      const ok = (p.screenings || []).some(s => { const d = s.date.slice(0, 10); return (!d1 || d >= d1) && (!d2 || d <= d2); });
      if (!ok) return false;
    }
    return true;
  });
}

function renderTable() {
  const list = filtered(), body = $('#rows');
  $('#none').classList.toggle('hidden', list.length > 0);
  $('#none').textContent = patients.length ? 'No patients match the current filters.' : 'No patients yet. Use “Register patient” to begin.';
  body.innerHTML = list.map(p => {
    const l = last(p);
    return `<tr><td>${esc(p.id)}</td><td>${esc(p.name)}</td><td>${esc(p.age)} / ${esc(p.sex)}</td>
      <td>${l ? new Date(l.date).toLocaleDateString() : '<span style="color:var(--muted)">None</span>'}</td>
      <td>${l ? `<span class="risk-badge ${cls(l.level)}" style="font-size:.7rem;padding:.25rem .7rem">${esc(l.label)}</span>${l.source === 'simulated' ? ' <small style="color:var(--warn)">simulated</small>' : ''}` : '<span style="color:var(--muted)">Not screened</span>'}</td>
      <td style="text-align:right"><a class="btn sm primary" href="monitor.html?patient=${encodeURIComponent(p.id)}" aria-label="Start screening for ${esc(p.name)}">Screen</a> <a class="btn sm" href="patient.html?id=${encodeURIComponent(p.id)}">Details</a> <a class="btn sm" href="patient.html?id=${encodeURIComponent(p.id)}&edit=1" aria-label="Edit ${esc(p.name)}">Edit</a> <button class="btn sm" data-hist="${esc(p.id)}">History</button> ${canDelete() ? `<button class="btn sm danger" data-del="${esc(p.id)}" aria-label="Delete ${esc(p.name)}">✕</button>` : ''}</td></tr>`;
  }).join('');
}

function renderStats() {
  const all = patients.flatMap(p => (p.screenings || []).map(s => ({ ...s })));
  $('#k-total').textContent = patients.length;
  $('#k-screened').textContent = patients.filter(p => (p.screenings || []).length).length;
  $('#k-count').textContent = all.length;
  const dev = store.get('device');
  const t = $('#k-dev-t'), s = $('#k-dev-s'), box = $('#k-dev');
  if (dev && dev.state === 'connected') { box.className = 'status ok'; t.textContent = 'ESP32 connected'; s.textContent = 'as of ' + new Date(dev.ts).toLocaleTimeString(); }
  else if (dev && dev.state === 'simulated') { box.className = 'status off'; t.textContent = 'Simulated source'; s.textContent = 'No hardware connected'; }
  else { box.className = 'status off'; t.textContent = 'Not connected'; s.textContent = 'Open the live monitor to connect'; }

  const counts = { low: 0, mod: 0, high: 0 };
  patients.forEach(p => { const l = last(p); if (l) counts[l.level]++; });
  const tick = { ticks: { color: '#8FA6BC', precision: 0 }, grid: { color: 'rgba(255,255,255,.06)' }, beginAtZero: true };
  riskChart && riskChart.destroy(); timeChart && timeChart.destroy();
  riskChart = new Chart($('#c-risk'), { type: 'bar', data: { labels: ['Low', 'Moderate', 'Elevated'], datasets: [{ label: 'Patients (latest screening)', data: [counts.low, counts.mod, counts.high], backgroundColor: ['#00C9A7', '#FFB84D', '#FF6B8A'], borderRadius: 8 }] }, options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { ticks: { color: '#8FA6BC' }, grid: { display: false } }, y: tick } } });
  const byDay = {}; all.forEach(s => { const d = s.date.slice(0, 10); byDay[d] = (byDay[d] || 0) + 1; });
  const days = Object.keys(byDay).sort();
  timeChart = new Chart($('#c-time'), { type: 'line', data: { labels: days, datasets: [{ label: 'Screenings', data: days.map(d => byDay[d]), borderColor: '#00D9FF', backgroundColor: 'rgba(0,217,255,.12)', fill: true, tension: .35, pointRadius: 3 }] }, options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { ticks: { color: '#8FA6BC' }, grid: { display: false } }, y: tick } } });
}
const refresh = () => { renderStats(); renderTable(); };

/* ---------- history + PDF ---------- */
function openHist(id) {
  const p = patients.find(x => x.id === id); if (!p) return; current = p;
  $('#h-title').textContent = p.name;
  $('#h-sub').textContent = `${p.id} · ${p.age} y · ${p.sex}${p.h ? ' · ' + p.h + ' cm' : ''}${p.w ? ' · ' + p.w + ' kg' : ''}${p.knee ? ' · Knee: ' + p.knee : ''}${p.pain != null ? ' · Pain ' + p.pain + '/10' : ''}${(p.symptoms || []).length ? ' · Symptoms: ' + p.symptoms.join(', ') : ''}${p.notes ? ' · Notes: ' + p.notes : ''}${p.createdBy ? ' · Registered by ' + p.createdBy : ''}`;
  const sc = (p.screenings || []).slice().reverse();
  $('#h-list').innerHTML = sc.length ? sc.map(s => `<div class="glass" style="padding:.9rem;margin-bottom:.6rem"><span class="risk-badge ${cls(s.level)}" style="font-size:.7rem;padding:.2rem .7rem">${esc(s.label)}</span> <small style="color:var(--muted)">${new Date(s.date).toLocaleString()}${s.source === 'simulated' ? ' · <span style="color:var(--warn)">SIMULATED</span>' : ''}</small>
    <p style="font-size:.85rem;margin-top:.4rem">${s.flags.length ? 'Flags: ' + s.flags.map(esc).join('; ') : 'No indicators flagged.'}</p></div>`).join('') : '<p class="empty">No screenings recorded yet. Run one from the live monitor and AI analysis pages.</p>';
  $('#h-pdf').disabled = !sc.length;
  $('#dlg-hist').showModal();
}
/* ---------- events ---------- */
['#q', '#d1', '#d2'].forEach(s => $(s).addEventListener('input', renderTable));
$('#clr').addEventListener('click', () => { $('#q').value = $('#d1').value = $('#d2').value = ''; renderTable(); });
$('#rows').addEventListener('click', e => {
  const h = e.target.closest('[data-hist]'), d = e.target.closest('[data-del]');
  if (h) openHist(h.dataset.hist);
  if (d) removePatient(d.dataset.del);
});
$('#h-close').addEventListener('click', () => $('#dlg-hist').close());
$('#h-pdf').addEventListener('click', () => printReport(current));

async function removePatient(id) {
  const server = (await getMode()) === 'server', p = patients.find(x => x.id === id); if (!p) return;
  if (!confirm(`Delete ${p.name} (${p.id}) and all their screenings ${server ? 'from the server database' : 'from this browser'}? This cannot be undone.`)) return;
  const r = await deletePatient(id);
  if (!r.ok) note('err', r.message);
  load();
}

/* ---------- where the data lives ---------- */
function note(kind, text) { const n = $('#data-note'); n.textContent = text; n.classList.toggle('err-box', kind === 'err'); }
async function load() {
  const server = (await getMode()) === 'server'; me = await whoAmI();
  const r = await listPatients();
  patients = r.patients;
  if (!r.ok) note('err', r.message);
  else note('info', server ? `Signed in as ${me ? me.fullName + ' (' + me.role + ')' : 'a user'}. Records are stored in the server database and changes are written to the activity log.${me && me.role !== 'admin' ? ' Only an administrator can delete a patient.' : ''}`
                           : 'No server found: records are stored only in this browser (localStorage). Start the backend to store them in a database. Clearing site data removes them.');
  const n = server ? browserPatients().length : 0;
  $('#import-box').classList.toggle('hidden', !n);
  $('#import-text').textContent = n ? `${n} patient record${n > 1 ? 's were' : ' was'} saved in this browser before the server existed. Move ${n > 1 ? 'them' : 'it'} to the server database?` : '';
  refresh();
}
$('#import-btn').addEventListener('click', async e => {
  e.target.disabled = true;
  const r = await importBrowserData();
  e.target.disabled = false;
  if (!r.ok) { note('err', 'Import failed: ' + r.message + ' Your browser copy was not changed.'); return; }
  const bits = [`${r.imported} imported`, r.already ? `${r.already} already on the server` : '', r.failed.length ? `${r.failed.length} could not be imported (${r.failed.map(f => f.id + ': ' + f.reason).join(' | ')})` : '', r.screeningsSkipped ? `${r.screeningsSkipped} invalid screenings skipped` : ''].filter(Boolean);
  await load();
  note(r.failed.length ? 'err' : 'info', 'Import finished: ' + bits.join(', ') + '. ' + (r.removed ? 'The browser copy was removed.' : 'The browser copy was kept.'));
});
load();

/* ---------- live knee sessions from the server database ---------- */
getMode().then(async m => {
  if (m !== 'server') return;
  const r = await call('GET', '/live/sessions');
  $('#knee-rows').innerHTML = !r.ok ? `<tr><td colspan="5">${esc(r.message)}</td></tr>` : r.data.map(s => `<tr><td>${esc(new Date(s.date).toLocaleString())}</td><td>${esc(s.name)} (${esc(s.patient_id)})</td><td>${esc(s.duration)}${s.demo ? ' (demo)' : ''}</td><td>${s.rom == null ? '--' : Math.round(s.rom)}</td><td>${esc(s.count)}</td></tr>`).join('') || '<tr><td colspan="5">No sessions yet</td></tr>';
});
getMode().then(async m => {
  if (m !== 'server') return;
  const r = await call('GET', '/xray/results');
  $('#xray-rows').innerHTML = !r.ok ? `<tr><td colspan="4">${esc(r.message)}</td></tr>` : r.data.map(x => `<tr><td>${esc(new Date(x.date).toLocaleString())}</td><td>${esc(x.name)} (${esc(x.patient_id)})</td><td>${esc(x.grade)}</td><td>${(x.confidence * 100).toFixed(1)}%</td></tr>`).join('') || '<tr><td colspan="4">No X-ray results yet</td></tr>';
});
