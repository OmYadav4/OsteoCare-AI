// Help & support page: language switch, search, accordion, diagnostics. All text is set with textContent (no HTML injection).
import { store } from './gait.js';
import { SUPPORT } from './config.js';
import { HELP, LANGS } from './help-content.js';

const $ = (s) => document.querySelector(s);
const h = (tag, attrs = {}, ...kids) => {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) { if (v !== false && v != null) n.setAttribute(k, v === true ? '' : v); }
  for (const k of kids.flat()) n.append(k);
  return n;
};
const fmt = (s, vars) => s.replace(/\{(\w+)\}/g, (_, k) => vars[k]);
const norm = (s) => s.toLowerCase().normalize('NFC');

/* ---------- state ---------- */
const valid = (c) => LANGS.some((l) => l.code === c);
function initialLang() {
  const fromUrl = new URLSearchParams(location.search).get('lang');
  if (valid(fromUrl)) return fromUrl;
  const saved = store.get('helpLang');
  if (valid(saved)) return saved;
  for (const l of navigator.languages || [navigator.language || 'en']) {
    const c = (l || '').slice(0, 2).toLowerCase();
    if (c === 'hi' || c === 'mr') return c;
  }
  return 'en';
}
let lang = initialLang();
let query = '';
const open = new Set();
const hashId = decodeURIComponent(location.hash.slice(1));
if (hashId) open.add(hashId);

/* ---------- language buttons ---------- */
const seg = $('#h-lang-seg');
for (const l of LANGS) {
  const b = h('button', { type: 'button', lang: l.code, 'data-lang': l.code }, l.label);
  b.addEventListener('click', () => setLang(l.code));
  seg.append(b);
}
function setLang(code) {
  lang = code; store.set('helpLang', code);
  const u = new URL(location.href); u.searchParams.delete('lang'); history.replaceState(null, '', u);
  render();
}

/* ---------- render ---------- */
function blocks(list) {
  return list.map((b) => {
    if (b.p) return h('p', {}, b.p);
    const items = (b.ul || b.ol).map((t) => h('li', {}, t));
    return h(b.ul ? 'ul' : 'ol', {}, items);
  });
}

function render() {
  const D = HELP[lang], ui = D.ui;
  document.documentElement.lang = lang;
  document.title = `${ui.eyebrow} · OsteoCare AI`;
  seg.querySelectorAll('button').forEach((b) => { const on = b.dataset.lang === lang; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });

  $('#h-eyebrow').textContent = ui.eyebrow;
  const t = $('#h-title'); t.textContent = ui.title1 + ' '; t.append(h('span', { class: 'grad' }, ui.title2));
  $('#h-lang-label').textContent = ui.langLabel;
  $('#h-search-label').textContent = ui.searchLabel;
  $('#h-search').placeholder = ui.searchPh;
  $('#h-lead').textContent = ui.lead;
  $('#h-safety').textContent = ui.safety;
  $('#h-quick-title').textContent = ui.quickTitle;
  $('#h-faq-title').textContent = ui.faqTitle;
  $('#h-contact-title').textContent = ui.contactTitle;
  $('#h-contact-intro').textContent = ui.contactIntro;
  $('#h-diag-label').textContent = ui.diagLabel;
  $('#h-copy').textContent = ui.copy;
  $('#h-copy-msg').textContent = '';

  $('#h-steps').replaceChildren(...D.steps.map((s) => h('li', {}, h('b', {}, s.t), h('span', {}, s.d))));

  // FAQ with search: every word must appear in question, answer or keywords
  const words = norm(query).split(/\s+/).filter(Boolean);
  const text = (f) => norm([f.q, f.tags, ...f.a.flatMap((b) => b.p ? [b.p] : (b.ul || b.ol))].join(' '));
  const shown = D.faqs.filter((f) => words.every((w) => text(f).includes(w)));
  $('#h-faq').replaceChildren(...shown.map((f) => {
    const isOpen = open.has(f.id);
    const btn = h('button', { type: 'button', id: `q-${f.id}`, 'aria-expanded': String(isOpen), 'aria-controls': `a-${f.id}` }, f.q);
    const ans = h('div', { class: 'ans', id: `a-${f.id}`, role: 'region', 'aria-labelledby': `q-${f.id}`, hidden: !isOpen }, blocks(f.a));
    btn.addEventListener('click', () => {
      const now = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', String(now)); ans.hidden = !now;
      now ? open.add(f.id) : open.delete(f.id);
      history.replaceState(null, '', now ? `#${f.id}` : location.pathname + location.search);
    });
    return h('div', { class: 'faq', 'data-id': f.id }, h('h4', {}, btn), ans);
  }));
  $('#h-count').textContent = fmt(ui.count, { n: shown.length, total: D.faqs.length });
  const empty = $('#h-empty');
  empty.classList.toggle('hidden', shown.length > 0);
  empty.textContent = shown.length ? '' : fmt(ui.noResults, { q: query.trim() });

  renderContact(ui);
  $('#h-diag').value = diagnostics();
}

/* ---------- contact (only what the team configured) ---------- */
function renderContact(ui) {
  const ul = $('#h-contact'); const rows = [];
  const body = encodeURIComponent(diagnostics().slice(0, 1500));
  if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(SUPPORT.email || '')) rows.push(h('li', {}, h('a', { href: `mailto:${SUPPORT.email}?subject=${encodeURIComponent('OsteoCare AI support')}&body=${body}` }, `${ui.email}: ${SUPPORT.email}`)));
  const tel = (SUPPORT.phone || '').replace(/[^\d+]/g, '');
  if (tel.length >= 6) rows.push(h('li', {}, h('a', { href: `tel:${tel}` }, `${ui.phone}: ${SUPPORT.phone}`)));
  if (SUPPORT.hours) rows.push(h('li', { class: 'help-muted' }, `${ui.hours}: ${SUPPORT.hours}`));
  if (!rows.length) rows.push(h('li', { class: 'help-muted' }, ui.contactNone));
  ul.replaceChildren(...rows);
}

/* ---------- diagnostics: environment only, never patient data ---------- */
function diagnostics() {
  const patients = store.get('patients', []);
  const dev = store.get('device'), last = store.get('lastSession');
  let ts = ''; try { ts = localStorage.getItem('osteocare.tscale') ?? ''; } catch { /* storage blocked */ }
  return [
    'OsteoCare AI diagnostics',
    `Time: ${new Date().toISOString()}`,
    `Page: ${location.origin}${location.pathname}`,
    `Help language: ${lang}`,
    `Browser language: ${navigator.language}`,
    `Browser: ${navigator.userAgent}`,
    `Online: ${navigator.onLine}`,
    `Window: ${innerWidth}x${innerHeight} @${devicePixelRatio}`,
    `Patients stored: ${Array.isArray(patients) ? patients.length : 0}`,
    `Last session stored: ${last ? last.source || 'yes' : 'no'}`,
    `Device: ${dev ? `${dev.mode} / ${dev.state}` : 'none'}`,
    `Text size step: ${ts || 'default'}`
  ].join('\n');
}

async function copyDiagnostics() {
  const ta = $('#h-diag'), msg = $('#h-copy-msg'), ui = HELP[lang].ui;
  ta.value = diagnostics();
  try { await navigator.clipboard.writeText(ta.value); msg.textContent = ui.copied; return; } catch { /* fall back below */ }
  ta.focus(); ta.select();
  let ok = false; try { ok = document.execCommand('copy'); } catch { /* ignore */ }
  msg.textContent = ok ? ui.copied : ui.copyFail;
}

/* ---------- events ---------- */
$('#h-search').addEventListener('input', (e) => { query = e.target.value; render(); });
$('#h-copy').addEventListener('click', copyDiagnostics);
addEventListener('hashchange', () => {
  const id = decodeURIComponent(location.hash.slice(1));
  if (id && HELP[lang].faqs.some((f) => f.id === id)) { open.add(id); render(); document.getElementById(`q-${id}`)?.scrollIntoView({ block: 'center' }); }
});

render();
if (hashId) document.getElementById(`q-${hashId}`)?.scrollIntoView({ block: 'center' });
