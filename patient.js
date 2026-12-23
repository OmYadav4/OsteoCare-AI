// Patient record page: read-only detail view, and an edit form for the clinical details.
// Works in both modes (server database / this browser only). Consent, ID and screenings are never edited here.
import { getMode, getPatient, updatePatient, listPatients, deletePatient, whoAmI } from './api.js';
import { findDuplicate } from './patients.js';
import { printReport } from './report.js';
import { clinicalCheck } from './clinical.js';

const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const cls = l => ({ low: 'risk-low', mod: 'risk-mod', high: 'risk-high' }[l]);

// Same lists as the registration form and the server's validation.
const KNEE = ['Left', 'Right', 'Both', 'Not sure'];
const DURATION = ['Less than 1 month', '1 to 6 months', '6 to 12 months', '1 to 5 years', 'More than 5 years'];
const SYMPTOMS = [['Knee pain'], ['Morning stiffness'], ['Swelling'], ['Clicking or grinding'], ['Knee gives way'], ['Pain on stairs'], ['Pain standing up from a chair', 'Pain standing up'], ['Pain during walking or activity'], ['Morning stiffness over 30 minutes']];
const HISTORY = [['Previous knee injury'], ['Previous knee surgery'], ['Family history of arthritis'], ['Diabetes'], ['Physically demanding work']];

const pid = new URLSearchParams(location.search).get('id') || '';
let patient = null, me = null, server = false, dirty = false;

const show = (sel, on) => $(sel).classList.toggle('hidden', !on);
function msg(text, kind) { const m = $('#p-msg'); m.textContent = text || ''; m.classList.toggle('err-box', kind === 'err'); show('#p-msg', !!text); }
const row = (k, v) => `<dt>${esc(k)}</dt><dd>${v === '' || v == null ? '<span style="color:var(--muted)">Not stated</span>' : v}</dd>`;
const when = iso => iso ? new Date(iso).toLocaleString() : '';
const bmi = p => (p.h && p.w) ? (p.w / ((p.h / 100) ** 2)).toFixed(1) : '';

/* ---------------------------------------------------------------- view */
function renderView() {
  const p = patient, sc = (p.screenings || []).slice().reverse(), l = sc[0];
  $('#p-h1').innerHTML = esc(p.name);
  $('#p-sub').textContent = `${p.id} · ${p.age} y · ${p.sex}`;
  document.title = `${p.name} · OsteoCare AI`;
  $('#v-risk').innerHTML = l
    ? `<span class="risk-badge ${cls(l.level)}" style="font-size:.75rem;padding:.3rem .8rem">${esc(l.label)}</span> <small style="color:var(--muted)">latest screening ${new Date(l.date).toLocaleDateString()}${l.source === 'simulated' ? ' · simulated' : ''}</small>`
    : '<small style="color:var(--muted)">Not screened yet</small>';
  $('#v-basic').innerHTML = row('Name', esc(p.name)) + row('Age', esc(p.age) + ' years') + row('Sex', esc(p.sex)) + row('Phone', esc(p.phone))
    + row('Height', p.h ? esc(p.h) + ' cm' : '') + row('Weight', p.w ? esc(p.w) + ' kg' : '') + row('BMI', esc(bmi(p)));
  $('#v-knee').innerHTML = row('Affected knee', esc(p.knee)) + row('Duration', esc(p.duration)) + row('Pain today', p.pain != null ? esc(p.pain) + ' / 10' : '')
    + row('Symptoms', (p.symptoms || []).length ? `<div class="tags">${p.symptoms.map(s => `<span class="tag">${esc(s)}</span>`).join('')}</div>` : '');
  $('#v-hist').innerHTML = (p.history || []).length ? `<div class="tags">${p.history.map(s => `<span class="tag">${esc(s)}</span>`).join('')}</div>` : '<span style="color:var(--muted)">No history ticked.</span>';
  const c = clinicalCheck(p);
  $('#v-clin').innerHTML = `<span class="risk-badge ${c.met ? 'risk-mod' : 'risk-low'}" style="font-size:.75rem;padding:.3rem .8rem">${esc(c.label)}</span>
    <p style="margin-top:.6rem">${esc(c.advice)}</p>
    <p style="margin-top:.4rem">Risk factors: ${c.factors.length ? c.factors.map(esc).join(', ') : 'none recorded'}</p>
    <small style="color:var(--muted)">Rule based on NICE NG226: age 45 or over, pain with activity, and no morning stiffness longer than 30 minutes.</small>`;
  $('#v-notes').innerHTML = row('Notes', esc(p.notes));
  $('#v-meta').innerHTML = row('Patient ID', esc(p.id)) + row('Registered', esc(when(p.created)))
    + (p.createdBy ? row('Registered by', esc(p.createdBy)) : '')
    + row('Last edited', p.updated && p.updated !== p.created ? esc(when(p.updated)) : '')
    + row('Consent', p.consent ? 'Recorded' + (p.consentAt ? ' on ' + esc(when(p.consentAt)) : '') : 'Not recorded');
  $('#v-scr').innerHTML = sc.length ? sc.map(s => `<div class="glass" style="padding:.9rem;margin-bottom:.6rem"><span class="risk-badge ${cls(s.level)}" style="font-size:.7rem;padding:.2rem .7rem">${esc(s.label)}</span>
      <small style="color:var(--muted)">${esc(when(s.date))}${s.source === 'simulated' ? ' · simulated' : ''}</small>
      <p style="font-size:.85rem;margin-top:.4rem">Peak flexion ${s.f.peak.toFixed(0)}° · ROM ${s.f.rom.toFixed(0)}° · cadence ${s.f.cadence.toFixed(0)}/min · L/R asymmetry ${s.f.symmetry.toFixed(1)}%</p>
      <p style="font-size:.85rem">${s.flags.length ? 'Flags: ' + s.flags.map(esc).join('; ') : 'No indicators flagged.'}</p></div>`).join('')
    : '<p class="empty">No screenings recorded yet. Run one from the live monitor and AI analysis pages.</p>';
  $('#b-screen').href = 'monitor.html?patient=' + encodeURIComponent(p.id);
  $('#b-pdf').disabled = !sc.length;
  $('#b-del').classList.toggle('hidden', !(!me || me.role === 'admin'));
}

/* ---------------------------------------------------------------- edit form */
const F = { name: $('#e-name'), age: $('#e-age'), sex: $('#e-sex'), phone: $('#e-phone'), h: $('#e-h'), w: $('#e-w') };
const num = el => el.value === '' ? null : Number(el.value);
const RULES = {
  name:  () => F.name.value.trim().length < 2 ? 'Enter the patient’s full name.' : '',
  age:   () => { const v = num(F.age); return v === null ? 'Enter the age.' : !Number.isInteger(v) || v < 1 || v > 120 ? 'Age must be a whole number from 1 to 120.' : ''; },
  sex:   () => F.sex.value ? '' : 'Select the sex.',
  phone: () => { const v = F.phone.value.trim(); if (!v) return ''; const d = v.replace(/\D/g, ''); return /[^\d\s+()\-]/.test(v) || d.length < 7 || d.length > 15 ? 'Enter a valid phone number (7 to 15 digits) or leave it empty.' : ''; },
  h:     () => { const v = num(F.h); return v === null ? '' : v < 50 || v > 260 ? 'Height must be between 50 and 260 cm.' : ''; },
  w:     () => { const v = num(F.w); return v === null ? '' : v < 10 || v > 300 ? 'Weight must be between 10 and 300 kg.' : ''; }
};
function setErr(key, text) { $('#x-' + key).textContent = text; F[key].setAttribute('aria-invalid', text ? 'true' : 'false'); return !text; }
const check = k => setErr(k, RULES[k]());
Object.keys(RULES).forEach(k => {
  F[k].addEventListener('blur', () => check(k));
  F[k].addEventListener('input', () => { if (F[k].getAttribute('aria-invalid') === 'true') check(k); });
});

const chips = (sel, type, name, list, picked) => {
  $(sel).innerHTML = list.map(([v, label]) => `<label class="chip"><input type="${type}"${name ? ` name="${name}"` : ''} value="${esc(v)}"${picked.includes(v) ? ' checked' : ''}>${esc(label || v)}</label>`).join('');
};
const checkedIn = sel => [...document.querySelectorAll(sel + ' input:checked')].map(i => i.value);
const pain = $('#e-pain');
function setPain(v) { pain.dataset.touched = v == null ? '0' : '1'; pain.value = v == null ? 0 : v; $('#o-pain').textContent = v == null ? 'not stated' : v + ' / 10'; }
pain.addEventListener('input', () => { setPain(+pain.value); });
$('#e-pain-clear').addEventListener('click', () => { setPain(null); dirty = true; });
function updateBmi() { const h = num(F.h), w = num(F.w); $('#e-bmi').textContent = h && w && h >= 50 && h <= 260 && w >= 10 && w <= 300 ? (w / ((h / 100) ** 2)).toFixed(1) : '–'; }
F.h.addEventListener('input', updateBmi); F.w.addEventListener('input', updateBmi);
$('#ef').addEventListener('input', () => { dirty = true; $('#e-dup').classList.add('hidden'); dupOk = false; $('#e-save').textContent = 'Save changes'; });
let dupOk = false;

function fillForm() {
  const p = patient;
  F.name.value = p.name || ''; F.age.value = p.age ?? ''; F.sex.value = p.sex || ''; F.phone.value = p.phone || '';
  F.h.value = p.h ?? ''; F.w.value = p.w ?? '';
  chips('#e-knee', 'radio', 'knee', KNEE.map(k => [k]), p.knee ? [p.knee] : []);
  $('#e-dur').innerHTML = '<option value="">Not stated</option>' + DURATION.map(d => `<option${d === p.duration ? ' selected' : ''}>${esc(d)}</option>`).join('');
  chips('#e-sym', 'checkbox', '', SYMPTOMS, p.symptoms || []);
  chips('#e-hist', 'checkbox', '', HISTORY, p.history || []);
  $('#e-notes').value = p.notes || '';
  setPain(p.pain ?? null); updateBmi();
  Object.keys(F).forEach(k => setErr(k, ''));
  $('#e-id').textContent = p.id; $('#e-err').classList.add('hidden'); $('#e-dup').classList.add('hidden');
  $('#e-save').textContent = 'Save changes'; dupOk = false; dirty = false;
  $('#e-note').textContent = server
    ? 'Changes are saved to the server database and written to the activity log.'
    : 'No server found: the change is saved only in this browser.';
}

function mode(edit) {
  show('#view', !edit); show('#edit', edit);
  $('#p-h1').innerHTML = edit ? `Edit <span class="grad">${esc(patient.name)}</span>` : esc(patient.name);
  if (edit) { fillForm(); F.name.focus(); } else renderView();
  history.replaceState(null, '', edit ? `?id=${encodeURIComponent(pid)}&edit=1` : `?id=${encodeURIComponent(pid)}`);
}

$('#b-edit').addEventListener('click', () => { msg(''); mode(true); });
$('#e-cancel').addEventListener('click', () => {
  if (dirty && !confirm('Discard your changes?')) return;
  dirty = false; mode(false);
});
window.addEventListener('beforeunload', e => { if (dirty && !$('#edit').classList.contains('hidden')) { e.preventDefault(); e.returnValue = ''; } });

$('#ef').addEventListener('submit', async e => {
  e.preventDefault();
  $('#e-err').classList.add('hidden');
  if (!Object.keys(RULES).map(check).every(Boolean)) { ($('#ef').querySelector('[aria-invalid="true"]') || {}).focus?.(); return; }
  const btn = $('#e-save'); btn.disabled = true;
  try {
    if (!dupOk) {                                    // warn (once) if the edit makes this look like another patient
      const lr = await listPatients();
      const dup = lr.ok && findDuplicate(F.name.value, F.age.value, F.phone.value, lr.patients.filter(x => x.id !== pid));
      if (dup) {
        const box = $('#e-dup');
        box.textContent = `Another patient has matching details: ${dup.name}, ${dup.id}. If these are two different people, press “Save anyway”.`;
        box.classList.remove('hidden'); btn.textContent = 'Save anyway'; dupOk = true; return;
      }
    }
    const res = await updatePatient(pid, {
      name: F.name.value.trim().replace(/\s+/g, ' '), age: +F.age.value, sex: F.sex.value, phone: F.phone.value.trim(),
      h: F.h.value === '' ? '' : +F.h.value, w: F.w.value === '' ? '' : +F.w.value,
      knee: (document.querySelector('#e-knee input:checked') || {}).value || '', duration: $('#e-dur').value,
      pain: pain.dataset.touched === '1' ? +pain.value : null,
      symptoms: checkedIn('#e-sym'), history: checkedIn('#e-hist'), notes: $('#e-notes').value.trim()
    });
    if (!res.ok) {
      const loose = [];
      Object.entries(res.errors || {}).forEach(([k, m]) => F[k] ? setErr(k, m) : loose.push(m));
      const b = $('#e-err'); b.textContent = [res.message, ...loose].filter(Boolean).join(' ');
      b.classList.remove('hidden'); b.scrollIntoView({ block: 'center', behavior: 'smooth' });
      return;
    }
    patient = res.patient; dirty = false;
    mode(false); msg('Details saved.'); $('#p-msg').focus?.();
  } finally { btn.disabled = false; }
});

/* ---------------------------------------------------------------- actions + start */
$('#b-pdf').addEventListener('click', () => printReport(patient));
$('#b-del').addEventListener('click', async () => {
  if (!confirm(`Delete ${patient.name} (${patient.id}) and all their screenings ${server ? 'from the server database' : 'from this browser'}? This cannot be undone.`)) return;
  const r = await deletePatient(pid);
  if (!r.ok) { msg(r.message, 'err'); return; }
  location.replace('dashboard.html');
});

(async () => {
  server = (await getMode()) === 'server'; me = await whoAmI();
  if (!/^OC-\d{4,}$/.test(pid)) { show('#p-missing', true); $('#p-h1').innerHTML = 'Patient <span class="grad">record</span>'; return; }
  const r = await getPatient(pid);
  if (!r.ok) {
    show('#p-missing', true); $('#p-h1').innerHTML = 'Patient <span class="grad">record</span>';
    if (r.status !== 404) $('#p-missing-t').textContent = r.message;
    return;
  }
  patient = r.patient;
  mode(new URLSearchParams(location.search).get('edit') === '1');
})();
