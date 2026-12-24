import { computeFeatures, screen, simulate, store, THRESHOLDS } from './gait.js';
import { getMode, listPatients, addScreening, isVisitor } from './api.js';

const $ = s => document.querySelector(s);
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
let session = store.get('lastSession');
let outcome = null;

/* ---------- neural network visual (decorative) ---------- */
(function nn() {
  const cv = $('#nn'), ctx = cv.getContext('2d'), layers = [6, 8, 8, 3]; let w, h, t = 0, active = false;
  const size = () => { w = cv.width = cv.offsetWidth * devicePixelRatio; h = cv.height = cv.offsetHeight * devicePixelRatio; }; size(); addEventListener('resize', size);
  const pos = () => layers.map((n, i) => Array.from({ length: n }, (_, j) => [w * (.1 + .8 * i / (layers.length - 1)), h * (.12 + .76 * (j + .5) / n)]));
  window.__nnActive = v => active = v;
  (function draw() {
    t += .02; ctx.clearRect(0, 0, w, h); const P = pos();
    for (let i = 0; i < P.length - 1; i++) P[i].forEach((a, ai) => P[i + 1].forEach((b, bi) => {
      const pulse = active ? (Math.sin(t * 3 - i * 1.2 + ai * .6 + bi * .4) + 1) / 2 : .1;
      ctx.strokeStyle = `rgba(0,217,255,${.05 + pulse * .35})`; ctx.lineWidth = devicePixelRatio * .6; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.stroke();
    }));
    P.forEach((L, i) => L.forEach((p, j) => { const a = active ? (Math.sin(t * 3 - i * 1.2 + j) + 1) / 2 : .2; ctx.fillStyle = `rgba(0,217,255,${.35 + a * .65})`; ctx.beginPath(); ctx.arc(p[0], p[1], 4 * devicePixelRatio, 0, 6.283); ctx.fill(); }));
    if (!reduced) requestAnimationFrame(draw);
  })();
})();

/* ---------- processing animation ---------- */
const stepsEl = [...document.querySelectorAll('#proc-steps li')], bar = $('#proc-bar');
async function process(sess) {
  window.__nnActive(true); $('#result').classList.add('hidden');
  const wait = ms => new Promise(r => setTimeout(r, reduced ? 0 : ms));
  for (let i = 0; i < stepsEl.length; i++) {
    stepsEl.forEach((s, k) => { s.classList.toggle('run', k === i); s.classList.toggle('done', k < i); });
    bar.style.width = (i / stepsEl.length * 100) + '%';
    await wait(450);
    if (i === 2) outcome = compute(sess);
  }
  stepsEl.forEach(s => { s.classList.remove('run'); s.classList.add('done'); }); bar.style.width = '100%';
  window.__nnActive(false);
  if (outcome) show(outcome);
}
function compute(sess) {
  const f = computeFeatures(sess.samples);
  if (!f) return null;
  return { f, r: screen(f), source: sess.source, savedAt: sess.savedAt };
}

/* ---------- result ---------- */
let charts = [];
function show({ f, r, source }) {
  $('#result').classList.remove('hidden');
  const b = $('#risk'); b.className = 'risk-badge risk-' + r.level; b.textContent = r.label;
  $('#rec').textContent = r.rec;
  $('#flags').innerHTML = r.flags.length ? r.flags.map(x => `<li><b>${x.k}</b>: ${x.v}</li>`).join('') : '<li>No indicators flagged against the placeholder thresholds.</li>';
  const m = (v, l) => `<div class="metric"><b>${v}</b><small>${l}</small></div>`;
  $('#metrics').innerHTML = m(f.rom.toFixed(0) + '°', 'range of motion') + m(f.peak.toFixed(0) + '°', 'peak flexion') + m(f.cadence.toFixed(0), 'cadence (steps/min)') + m(f.symmetry.toFixed(1) + '%', 'L/R load asymmetry') + m(f.strideCV == null ? 'n/a' : f.strideCV.toFixed(1) + '%', 'stride variability') + m(f.duration.toFixed(0) + ' s', 'test duration');
  charts.forEach(c => c.destroy());
  const opts = { responsive: true, maintainAspectRatio: false, plugins: { legend: { labels: { color: '#8FA6BC' } } }, scales: { x: { ticks: { color: '#8FA6BC' }, grid: { display: false } }, y: { ticks: { color: '#8FA6BC' }, grid: { color: 'rgba(255,255,255,.06)' }, beginAtZero: true } } };
  charts = [
    new Chart($('#sym-chart'), { type: 'bar', data: { labels: ['Left total load', 'Right total load'], datasets: [{ data: [f.loadL, f.loadR].map(v => +v.toFixed(1)), backgroundColor: ['#00D9FF', '#00C9A7'], borderRadius: 8 }] }, options: { ...opts, plugins: { legend: { display: false } } } }),
    new Chart($('#press-chart'), { type: 'bar', data: { labels: ['Heel', 'Midfoot', 'Forefoot'], datasets: [{ label: 'Left', data: f.zonesL.map(v => +v.toFixed(1)), backgroundColor: '#00D9FF', borderRadius: 6 }, { label: 'Right', data: f.zonesR.map(v => +v.toFixed(1)), backgroundColor: '#00C9A7', borderRadius: 6 }] }, options: opts })
  ];
  refreshPatients();
}

/* Visitors (signed out while the server runs) can run the analysis demo but cannot reach any patient record. */
async function visitorMode() {
  if (!(await isVisitor())) return false;
  const n = $('#visitor-note');
  n.innerHTML = 'You are viewing the public demo. This analysis uses simulated data only, and nothing is saved. <a href="login.html?next=analysis.html">Staff sign-in</a> is needed to save a screening to a patient.';
  n.classList.remove('hidden');
  $('#pat').innerHTML = '<option value="">Staff sign-in needed to save</option>'; $('#pat').disabled = true;
  $('#btn-save').disabled = true; $('#open-dash').classList.add('hidden');
  return true;
}
visitorMode();

async function refreshPatients() {
  if (await visitorMode()) return;                  // never ask the server for patients on behalf of a visitor (it would answer 401 and bounce them to sign-in)
  $('#pat').disabled = false; $('#open-dash').classList.remove('hidden');
  const r = await listPatients(), pts = r.patients;
  $('#pat').innerHTML = `<option value="">${pts.length ? 'Select patient…' : 'No patients yet: register one first'}</option>` + pts.map(p => `<option value="${esc(p.id)}">${esc(p.name)} (${esc(p.id)})</option>`).join('');
  // A session recorded on the monitor remembers its patient: preselect them. Otherwise nobody is preselected, so the first name in the list is never saved to by accident.
  const rec = session && session.patientId && pts.find(p => p.id === session.patientId);
  const note = $('#for-note');
  if (rec) { $('#pat').value = rec.id; note.textContent = `Recorded on the monitor for ${rec.name} (${rec.id}).`; }
  else if (session && session.patientId) note.textContent = `This session was recorded for ${session.patientName || session.patientId}, who is no longer in the records. Choose a patient.`;
  else note.textContent = 'This session is not linked to a patient. Choose who it belongs to.';
  note.classList.remove('hidden');
  syncSave();
  if (!r.ok) { const s = $('#saved'); s.textContent = r.message; s.classList.remove('hidden'); }
}
const syncSave = () => { $('#btn-save').disabled = !$('#pat').value; };
$('#pat').addEventListener('change', syncSave);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function banner() {
  const b = $('#src-banner');
  if (!session) { b.className = 'banner idle'; b.innerHTML = '<span class="dot"></span><span>No recorded session found in this browser.</span>'; return; }
  const sim = session.source === 'simulated';
  b.className = 'banner ' + (sim ? 'sim' : 'live');
  b.innerHTML = `<span class="dot"></span><span>${sim ? 'SIMULATED session. These values are synthetic and are not from any patient or sensor.' : 'Real ESP32 session'} · recorded ${new Date(session.savedAt).toLocaleString()}</span>`;
}

$('#btn-save').addEventListener('click', async () => {
  if (!outcome || !$('#pat').value || await isVisitor()) return;
  const pid = $('#pat').value, label = $('#pat').selectedOptions[0].textContent;
  if (session.patientId && session.patientId !== pid && !confirm(`This session was recorded for ${session.patientName || session.patientId}, but you are saving it to ${label}. Save it to ${label}?`)) return;
  if ((session.saved || []).some(x => x.id === pid) && !confirm(`This session was already saved to ${label}. Save it again as a second screening?`)) return;
  const btn = $('#btn-save'), s = $('#saved'); btn.disabled = true;      // one click = one saved screening
  const r = await addScreening($('#pat').value, { source: outcome.source, level: outcome.r.level, label: outcome.r.label, flags: outcome.r.flags.map(f => f.k), rec: outcome.r.rec,
    f: { rom: outcome.f.rom, peak: outcome.f.peak, cadence: outcome.f.cadence, symmetry: outcome.f.symmetry, strideCV: outcome.f.strideCV, duration: outcome.f.duration } });
  btn.disabled = false;
  const name = $('#pat').selectedOptions[0] ? $('#pat').selectedOptions[0].textContent : 'patient', server = (await getMode()) === 'server';
  if (r.ok) { (session.saved = session.saved || []).push({ id: pid, at: new Date().toISOString() }); if (!session.demo) store.set('lastSession', session); }
  s.textContent = r.ok ? `Saved to ${name} ${server ? 'in the server database' : 'in this browser'}${outcome.source === 'simulated' ? ' (marked simulated)' : ''}.` : 'Not saved: ' + r.message;
  s.classList.remove('hidden');
});
$('#btn-demo').addEventListener('click', () => {
  const asym = +$('#demo-kind').value / 100;
  session = { source: 'simulated', demo: true, savedAt: new Date().toISOString(), samples: simulate(30, 20, { asym }) };
  $('#empty').classList.add('hidden'); banner(); process(session);
});

banner();
if (session && session.samples && session.samples.length >= 100) process(session);
else { session = null; banner(); $('#empty').classList.remove('hidden'); }
