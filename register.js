import { findDuplicate, nextId } from './patients.js';
import { getMode, listPatients, createPatient } from './api.js';

const $ = s => document.querySelector(s);
const form = $('#reg');
const F = { name: $('#f-name'), age: $('#f-age'), sex: $('#f-sex'), phone: $('#f-phone'), h: $('#f-h'), w: $('#f-w') };
let dupAcknowledged = false;

/* ---------- validation: one rule per field, message or '' ---------- */
const num = el => el.value === '' ? null : Number(el.value);
const RULES = {
  name:  () => { const v = F.name.value.trim(); return v.length < 2 ? 'Enter the patient’s full name.' : ''; },
  age:   () => { const v = num(F.age); return v === null ? 'Enter the age.' : !Number.isInteger(v) || v < 1 || v > 120 ? 'Age must be a whole number from 1 to 120.' : ''; },
  sex:   () => F.sex.value ? '' : 'Select the sex.',
  phone: () => { const v = F.phone.value.trim(); if (!v) return ''; const d = v.replace(/\D/g, ''); return /[^\d\s+()\-]/.test(v) || d.length < 7 || d.length > 15 ? 'Enter a valid phone number (7 to 15 digits) or leave it empty.' : ''; },
  h:     () => { const v = num(F.h); return v === null ? '' : v < 50 || v > 260 ? 'Height must be between 50 and 260 cm.' : ''; },
  w:     () => { const v = num(F.w); return v === null ? '' : v < 10 || v > 300 ? 'Weight must be between 10 and 300 kg.' : ''; },
  consent: () => $('#f-consent').checked ? '' : 'Consent is required to register the patient.'
};
const FIELD = { ...F, consent: $('#f-consent') };

function show(key, msg) {
  $('#e-' + key).textContent = msg;
  FIELD[key].setAttribute('aria-invalid', msg ? 'true' : 'false');
  return !msg;
}
const check = key => show(key, RULES[key]());
const checkAll = () => Object.keys(RULES).map(check).every(Boolean);

Object.keys(RULES).forEach(k => {
  FIELD[k].addEventListener('blur', () => check(k));
  FIELD[k].addEventListener('input', () => { if (FIELD[k].getAttribute('aria-invalid') === 'true') check(k); });
});
FIELD.consent.addEventListener('change', () => check('consent'));

/* ---------- live helpers ---------- */
function updateBmi() {
  const h = num(F.h), w = num(F.w), out = $('#bmi');
  if (h && w && h >= 50 && h <= 260 && w >= 10 && w <= 300) out.textContent = (w / ((h / 100) ** 2)).toFixed(1);
  else out.textContent = '–';
}
F.h.addEventListener('input', updateBmi); F.w.addEventListener('input', updateBmi);

const pain = $('#f-pain');
pain.addEventListener('input', () => { pain.dataset.touched = '1'; $('#o-pain').textContent = pain.value + ' / 10'; });

const age = F.age;
age.addEventListener('input', () => { $('#c-who').textContent = num(age) !== null && num(age) < 18 ? 'The patient’s parent or guardian' : 'The patient'; });

[F.name, F.age, F.phone].forEach(el => el.addEventListener('input', () => { dupAcknowledged = false; $('#dup').classList.add('hidden'); $('#btn-save').textContent = 'Register patient'; }));

async function refreshSide() {
  const r = await listPatients(), server = (await getMode()) === 'server';
  $('#count').textContent = r.patients.length;
  $('#next-id').textContent = server ? 'Assigned on save' : nextId(r.patients);
  $('#store-note').textContent = server
    ? 'Records are saved in the OsteoCare server database. You are signed in, and registrations are written to the activity log.'
    : 'No server found: records are stored only in this browser until the backend is started. Clearing site data removes them. Do not enter details you are not permitted to store.';
  if (!r.ok) { const b = $('#save-err'); b.textContent = r.message; b.classList.remove('hidden'); }
}

/* ---------- submit ---------- */
const checked = sel => [...document.querySelectorAll(sel + ' input:checked')].map(i => i.value);

form.addEventListener('submit', async e => {
  e.preventDefault();
  $('#save-err').classList.add('hidden');
  if (!checkAll()) { (form.querySelector('[aria-invalid="true"]') || {}).focus?.(); return; }
  const btn = $('#btn-save'); btn.disabled = true;               // stops a double-click registering the patient twice
  try {
    const lr = await listPatients();
    if (!lr.ok) { fail(lr.message); return; }
    const dup = findDuplicate(F.name.value, F.age.value, F.phone.value, lr.patients);
    if (dup && !dupAcknowledged) {
      const box = $('#dup');
      box.textContent = `A patient with matching details already exists: ${dup.name}, ${dup.id}. If this is a different person, press “Register anyway”.`;
      box.classList.remove('hidden');
      btn.textContent = 'Register anyway';
      dupAcknowledged = true;
      box.scrollIntoView({ block: 'center', behavior: 'smooth' });
      return;
    }
    const knee = (form.querySelector('input[name=knee]:checked') || {}).value || '';
    const res = await createPatient({
      name: F.name.value.trim().replace(/\s+/g, ' '),
      age: +F.age.value, sex: F.sex.value,
      phone: F.phone.value.trim(),
      h: F.h.value === '' ? '' : +F.h.value, w: F.w.value === '' ? '' : +F.w.value,
      knee, duration: $('#f-dur').value,
      pain: pain.dataset.touched === '1' ? +pain.value : null,
      symptoms: checked('#sym'), history: checked('#hist'),
      notes: $('#f-notes').value.trim(),
      consent: true, consentAt: new Date().toISOString()
    });
    if (!res.ok) {
      const unplaced = [];
      Object.entries(res.errors || {}).forEach(([k, msg]) => FIELD[k] ? show(k, msg) : unplaced.push(msg));
      fail(Object.keys(res.errors || {}).some(k => FIELD[k]) && !unplaced.length ? 'The server did not accept some fields. See the messages above.' : [res.message, ...unplaced].join(' '));
      return;
    }
    $('#d-name').textContent = res.patient.name;
    $('#d-id').textContent = res.patient.id;
    $('#reg').classList.add('hidden'); $('#done').classList.remove('hidden'); $('#done').focus();
    refreshSide();
  } finally { btn.disabled = false; }
});
function fail(msg) { const b = $('#save-err'); b.textContent = msg; b.classList.remove('hidden'); b.scrollIntoView({ block: 'center', behavior: 'smooth' }); }

form.addEventListener('reset', () => {
  setTimeout(() => {
    Object.keys(FIELD).forEach(k => show(k, ''));
    pain.dataset.touched = '0'; $('#o-pain').textContent = 'not stated'; updateBmi();
    $('#c-who').textContent = 'The patient'; $('#dup').classList.add('hidden'); $('#save-err').classList.add('hidden');
    dupAcknowledged = false; $('#btn-save').textContent = 'Register patient';
  });
});

$('#again').addEventListener('click', () => {
  form.reset(); $('#done').classList.add('hidden'); form.classList.remove('hidden'); F.name.focus();
});

refreshSide();
