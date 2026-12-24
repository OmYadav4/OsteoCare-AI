/* OsteoCare AI — shared UI behaviour (loader, transitions, cursor, micro-interactions) */
const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const isTouch = window.matchMedia('(pointer: coarse)').matches;
const hasGSAP = typeof gsap !== 'undefined';
if (reduced) document.documentElement.classList.add('reduced');
if (hasGSAP && typeof ScrollTrigger !== 'undefined') gsap.registerPlugin(ScrollTrigger);

/* ---------- Loader + entrance ---------- */
function initLoader() {
  const loader = document.querySelector('.loader');
  const mask = document.querySelector('.transition-mask');
  const firstVisit = !sessionStorage.getItem('osteo.seen');
  if (!loader) return entrance();
  if (!firstVisit || reduced) { loader.remove(); return entrance(); }
  const bar = loader.querySelector('.loader-bar b');
  const pct = loader.querySelector('.loader-pct');
  const t0 = performance.now(), dur = 1300;
  (function tick(now) {
    const p = Math.min(1, (now - t0) / dur);
    bar.style.width = (p * 100) + '%';
    pct.textContent = String(Math.round(p * 100)).padStart(3, '0') + ' %';
    if (p < 1) requestAnimationFrame(tick);
    else {
      sessionStorage.setItem('osteo.seen', '1');
      loader.classList.add('hide');
      setTimeout(() => loader.remove(), 900);
      entrance();
    }
  })(t0);
}
function entrance() {
  document.body.classList.add('ready');
  if (!hasGSAP || reduced) { document.querySelectorAll('.hero h1 .line>span').forEach(s => s.style.transform = 'none'); return; }
  gsap.to('.hero h1 .line>span', { y: 0, duration: 1, ease: 'power4.out', stagger: .12, delay: .1 });
  gsap.from('.hero .eyebrow, .hero .lead, .hero-actions, .hero-stage', { opacity: 0, y: 30, duration: .9, stagger: .12, delay: .35, ease: 'power3.out' });
  gsap.from('.page-head > *', { opacity: 0, y: 30, duration: .8, stagger: .1, ease: 'power3.out' });
}

/* ---------- Circular page transition (kept short) ---------- */
function initTransitions() {
  const mask = document.querySelector('.transition-mask');
  if (!mask || reduced || !hasGSAP) return;
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (!a || a.target === '_blank' || e.metaKey || e.ctrlKey) return;
    const url = new URL(a.href, location.href);
    if (url.origin !== location.origin || url.pathname === location.pathname && url.hash) return;
    if (url.pathname === location.pathname) return;
    e.preventDefault();
    const x = (e.clientX / innerWidth * 100) + '%', y = (e.clientY / innerHeight * 100) + '%';
    gsap.set(mask, { clipPath: `circle(0% at ${x} ${y})` });
    gsap.to(mask, { clipPath: `circle(150% at ${x} ${y})`, duration: .55, ease: 'power3.in', onComplete: () => { location.href = a.href; } });
  });
  window.addEventListener('pageshow', e => { if (e.persisted) gsap.set(mask, { clipPath: 'circle(0% at 50% 50%)' }); });
}

/* ---------- Nav ---------- */
function initNav() {
  const nav = document.querySelector('.nav');
  const onScroll = () => nav && nav.classList.toggle('scrolled', scrollY > 30);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  const burger = document.querySelector('.burger'), menu = document.querySelector('.menu');
  if (burger) {
    // Wide screens with the account box: the burger opens the dropdown copy (#menu-pop) while the horizontal bar stays. Otherwise it opens #menu.
    const wide = matchMedia('(min-width:1381px)'), pop = () => document.getElementById('menu-pop');
    burger.addEventListener('click', () => { const t = (wide.matches && pop()) || menu; const o = t.classList.toggle('open'); burger.setAttribute('aria-expanded', o); });
    wide.addEventListener('change', () => { menu.classList.remove('open'); if (pop()) pop().classList.remove('open'); burger.setAttribute('aria-expanded', false); });
    menu.addEventListener('click', e => { if (e.target.closest('a')) menu.classList.remove('open'); });
  }
  // active link: page match, or section match on home page
  const links = [...document.querySelectorAll('.menu a')];
  const page = location.pathname.split('/').pop() || 'index.html';
  links.forEach(a => { const h = a.getAttribute('href'); if (h === page) a.classList.add('active'); });
  if (page === 'index.html' || page === '') {
    const secs = links.map(a => a.getAttribute('href')).filter(h => h && h.startsWith('#') || h && h.startsWith('index.html#'))
      .map(h => document.querySelector(h.slice(h.indexOf('#')))).filter(Boolean);
    const io = new IntersectionObserver(es => es.forEach(en => {
      if (en.isIntersecting) links.forEach(a => a.classList.toggle('active', (a.getAttribute('href') || '').endsWith('#' + en.target.id)));
    }), { rootMargin: '-45% 0px -50% 0px' });
    secs.forEach(s => io.observe(s));
  }
}

/* ---------- Cursor, magnetic buttons, tilt ---------- */
function initCursor() {
  if (isTouch || reduced) return;
  const c = document.querySelector('.cursor'), d = document.querySelector('.cursor-dot');
  if (!c) return;
  document.body.classList.add('has-cursor');
  let x = innerWidth / 2, y = innerHeight / 2, cx = x, cy = y;
  addEventListener('mousemove', e => { x = e.clientX; y = e.clientY; d.style.transform = `translate(${x}px,${y}px)`; });
  (function loop() { cx += (x - cx) * .16; cy += (y - cy) * .16; c.style.transform = `translate(${cx}px,${cy}px)`; requestAnimationFrame(loop); })();
  document.addEventListener('mouseover', e => c.classList.toggle('big', !!e.target.closest('a,button,.comp,[data-tip],input,select')));
}
function initMagnetic() {
  if (isTouch || reduced) return;
  document.querySelectorAll('.btn, .magnetic').forEach(b => {
    b.addEventListener('mousemove', e => {
      const r = b.getBoundingClientRect();
      b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .25}px,${(e.clientY - r.top - r.height / 2) * .35}px)`;
    });
    b.addEventListener('mouseleave', () => { b.style.transform = ''; });
  });
}
function initTilt() {
  if (isTouch || reduced) return;
  document.querySelectorAll('.tilt').forEach(el => {
    el.addEventListener('mousemove', e => {
      const r = el.getBoundingClientRect();
      const px = (e.clientX - r.left) / r.width - .5, py = (e.clientY - r.top) / r.height - .5;
      el.style.transform = `perspective(900px) rotateY(${px * 10}deg) rotateX(${-py * 10}deg) translateZ(0)`;
    });
    el.addEventListener('mouseleave', () => { el.style.transform = ''; el.style.transition = 'transform .5s'; setTimeout(() => el.style.transition = '', 500); });
  });
}

/* ---------- Reveal, counters, progress bars ---------- */
function initReveal() {
  const els = document.querySelectorAll('.reveal');
  if (!hasGSAP || reduced || typeof ScrollTrigger === 'undefined') { els.forEach(e => { e.style.opacity = 1; e.style.transform = 'none'; }); }
  else els.forEach(el => gsap.to(el, { opacity: 1, y: 0, duration: .9, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 88%', once: true } }));

  const fmt = (v, dec) => dec ? v.toFixed(dec) : Math.round(v).toLocaleString();
  document.querySelectorAll('[data-count]').forEach(el => {
    const end = parseFloat(el.dataset.count), dec = +(el.dataset.dec || 0), suf = el.dataset.suffix || '';
    const run = () => {
      if (reduced) { el.textContent = fmt(end, dec) + suf; return; }
      const o = { v: 0 };
      gsap.to(o, { v: end, duration: 1.8, ease: 'power2.out', onUpdate: () => el.textContent = fmt(o.v, dec) + suf });
    };
    if (hasGSAP && typeof ScrollTrigger !== 'undefined') ScrollTrigger.create({ trigger: el, start: 'top 90%', once: true, onEnter: run });
    else el.textContent = fmt(end, dec) + suf;
  });
  document.querySelectorAll('.pbar b[data-w]').forEach(b => {
    const go = () => b.style.width = b.dataset.w + '%';
    if (hasGSAP && typeof ScrollTrigger !== 'undefined') ScrollTrigger.create({ trigger: b, start: 'top 92%', once: true, onEnter: go }); else go();
  });
}

/* ---------- Timeline (scroll progress + moving light) ---------- */
function initTimeline() {
  const tl = document.querySelector('.timeline');
  if (!tl) return;
  const fill = tl.querySelector('.tl-fill'), dot = tl.querySelector('.tl-dot'), steps = [...tl.querySelectorAll('.step')];
  const update = () => {
    const r = tl.getBoundingClientRect(), vh = innerHeight;
    const p = Math.max(0, Math.min(1, (vh * .55 - r.top) / r.height));
    fill.style.height = (p * 100) + '%';
    dot.style.top = (p * 100) + '%';
    steps.forEach(s => { const sr = s.getBoundingClientRect(); s.classList.toggle('active', sr.top < vh * .6 && sr.bottom > vh * .25 || sr.top < vh * .6 && s === steps[steps.length - 1]); });
  };
  addEventListener('scroll', update, { passive: true }); addEventListener('resize', update); update();
}

/* ---------- Technology panel ---------- */
const TECH = {
  esp32: { t: 'ESP32 controller', d: 'Dual-core microcontroller with built-in Wi-Fi. Reads the sensors over I²C and ADC, then streams JSON packets to the backend over WebSocket.', li: ['Wi-Fi + Bluetooth', 'I²C bus for MPU6050', 'ADC channels for FSR'], nodes: [0, 1] },
  mpu: { t: 'MPU6050 motion sensors', d: 'A 6-axis accelerometer and gyroscope. Placed on thigh and shank, the two orientations give the knee flexion angle.', li: ['3-axis accelerometer', '3-axis gyroscope', 'Thigh + shank placement'], nodes: [0, 1] },
  fsr: { t: 'FSR pressure sensors', d: 'Force-sensing resistors measure how load is spread across the foot during stance. Heel, midfoot and forefoot zones show loading patterns.', li: ['Heel / mid / forefoot zones', 'Left and right comparison', 'Analog output via ESP32 ADC'], nodes: [0, 1] },
  wear: { t: 'Smart knee wearable', d: 'A soft sleeve that holds the motion sensors against the thigh and shank so the knee angle can be tracked during movement tests.', li: ['Adjustable strap', 'Cable-managed sensor pockets', 'Used in the knee movement test'], nodes: [0, 1] },
  insole: { t: 'Smart insole', d: 'A thin insole carrying the FSR sensors. It records plantar pressure distribution while the person walks.', li: ['Left and right insoles', 'Gait symmetry input', 'Used in the walking assessment'], nodes: [0, 1] },
  cam: { t: 'Camera gait analysis', d: 'Optional camera path using pose estimation (MediaPipe) on the backend to read joint landmarks while walking. It complements the wearable sensors.', li: ['OpenCV capture', 'MediaPipe pose landmarks', 'Planned backend module'], nodes: [2, 3] }
};
function initTech() {
  const comps = document.querySelectorAll('.comp'); if (!comps.length) return;
  const nodes = [...document.querySelectorAll('.pnode')], lines = [...document.querySelectorAll('.pline')];
  const panel = document.querySelector('#tech-panel');
  const show = key => {
    const d = TECH[key]; if (!d) return;
    comps.forEach(c => c.classList.toggle('on', c.dataset.key === key));
    panel.querySelector('h3').textContent = d.t;
    panel.querySelector('p').textContent = d.d;
    panel.querySelector('ul').innerHTML = d.li.map(x => `<li>${x}</li>`).join('');
    // light the flow from the chosen entry node up to the dashboard
    const start = key === 'cam' ? 2 : 0;
    nodes.forEach((n, i) => n.classList.toggle('on', i >= start));
    lines.forEach((l, i) => l.classList.toggle('on', i >= start));
  };
  comps.forEach(c => { c.tabIndex = 0; c.addEventListener('mouseenter', () => show(c.dataset.key)); c.addEventListener('focus', () => show(c.dataset.key)); c.addEventListener('click', () => show(c.dataset.key)); });
  show('esp32');
}

/* ---------- Footer network canvas (lightweight 2D) ---------- */
function initNet() {
  const cv = document.getElementById('net-canvas'); if (!cv) return;
  const ctx = cv.getContext('2d'); let w, h, pts = [], raf;
  const resize = () => { w = cv.width = cv.offsetWidth; h = cv.height = cv.offsetHeight; const n = (isTouch || innerWidth < 700) ? 28 : 60; pts = Array.from({ length: n }, () => ({ x: Math.random() * w, y: Math.random() * h, vx: (Math.random() - .5) * .3, vy: (Math.random() - .5) * .3 })); };
  resize(); addEventListener('resize', resize);
  const draw = () => {
    ctx.clearRect(0, 0, w, h);
    pts.forEach(p => { if (!reduced) { p.x += p.vx; p.y += p.vy; } if (p.x < 0 || p.x > w) p.vx *= -1; if (p.y < 0 || p.y > h) p.vy *= -1; });
    for (let i = 0; i < pts.length; i++) for (let j = i + 1; j < pts.length; j++) {
      const dx = pts[i].x - pts[j].x, dy = pts[i].y - pts[j].y, d = Math.hypot(dx, dy);
      if (d < 150) { ctx.strokeStyle = `rgba(0,217,255,${(1 - d / 150) * .35})`; ctx.beginPath(); ctx.moveTo(pts[i].x, pts[i].y); ctx.lineTo(pts[j].x, pts[j].y); ctx.stroke(); }
    }
    ctx.fillStyle = 'rgba(0,217,255,.8)';
    pts.forEach(p => { ctx.beginPath(); ctx.arc(p.x, p.y, 1.8, 0, 6.283); ctx.fill(); });
    raf = requestAnimationFrame(draw);
  };
  new IntersectionObserver(es => { es[0].isIntersecting ? (cancelAnimationFrame(raf), draw()) : cancelAnimationFrame(raf); }).observe(cv);
}

/* ---------- Sign-in state in the nav (only appears when the OsteoCare server is running) ---------- */
async function initAuthNav() {
  const tools = document.querySelector('.nav-tools'); if (!tools) return;
  let r, j; const here = location.pathname.split('/').pop() || 'index.html';
  try { r = await fetch('/api/auth/me', { cache: 'no-store' }); j = await r.json(); } catch { return; }      // static server: not JSON -> local mode
  const box = document.createElement('div'); box.className = 'nav-user';
  if (r.status === 401 && j && j.code === 'auth_required') {
    // A signed-out visitor: staff-only pages (patient data) are not offered; the demo pages stay.
    document.querySelectorAll('a[href="register.html"], a[href="dashboard.html"]').forEach(l => { (l.parentElement && l.parentElement.tagName === 'LI' ? l.parentElement : l).style.display = 'none'; });
    if (here !== 'login.html') { const a = document.createElement('a'); a.className = 'nav-in'; a.href = 'login.html'; a.textContent = 'Staff sign-in'; a.title = 'For doctors and administrators'; box.append(a); }      // no button pointing at the page you are on
  } else if (r.ok && j && j.username) {
    const who = document.createElement('a'); who.className = 'nav-name'; who.href = 'login.html?change=1'; who.title = 'Change your password';
    who.textContent = j.fullName || j.username; who.setAttribute('aria-label', 'Signed in as ' + (j.fullName || j.username) + '. Change password');
    const out = document.createElement('button'); out.type = 'button'; out.className = 'nav-out'; out.textContent = 'Sign out';
    out.addEventListener('click', async () => { out.disabled = true; try { await fetch('/api/auth/logout', { method: 'POST' }); } catch { /* ignore */ } location.href = 'login.html'; });
    box.append(who, out);
    if (j.role === 'admin') {
      const menu = document.querySelector('.menu'), li = document.createElement('li'), a = document.createElement('a');
      a.href = 'admin.html'; a.textContent = 'Admin'; if (here === 'admin.html') a.classList.add('active');
      li.append(a); if (menu) menu.insertBefore(li, menu.querySelector('.tsize-m'));
    }
  } else return;
  if (box.children.length) tools.insertBefore(box, tools.firstChild);
  const nav = document.querySelector('.nav'); if (nav) nav.classList.add('acct');
  const bar = document.getElementById('menu');                       // the burger's dropdown on wide screens: a copy of the finished menu (Admin link, hidden staff links included)
  if (nav && bar && !document.getElementById('menu-pop')) {
    const pop = bar.cloneNode(true); pop.id = 'menu-pop'; pop.className = 'menu-pop'; nav.append(pop);
    const me = box.querySelector('.nav-name');                          // signed in: the name moves into the burger menu on mid-width screens
    if (me) { const li = document.createElement('li'); li.className = 'pop-who'; li.append('Signed in as '); const a = me.cloneNode(true); a.removeAttribute('class'); a.removeAttribute('aria-label'); li.append(a); pop.prepend(li); }
    pop.addEventListener('click', e => { if (e.target.closest('a')) { pop.classList.remove('open'); const b = document.querySelector('.burger'); if (b) b.setAttribute('aria-expanded', false); } });
  }
}

/* ---------- Boot ---------- */
document.addEventListener('DOMContentLoaded', () => {
  initNav(); initTransitions(); initCursor(); initMagnetic(); initTilt(); initReveal(); initTimeline(); initTech(); initNet(); initAuthNav();
  const yr = document.getElementById('yr'); if (yr) yr.textContent = new Date().getFullYear();
  initLoader();
});

/* ---------- Text size control (remembered) + subtle image parallax ---------- */
(function () {
  const KEY = 'osteocare.tscale', steps = [.9, 1, 1.12, 1.25, 1.4];
  let i = 1; try { const v = parseInt(localStorage.getItem(KEY)); if (v >= 0 && v < steps.length) i = v; } catch {}
  const apply = () => document.documentElement.style.setProperty('--tscale', steps[i]);
  apply();
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-ts]'); if (!b) return;
    i = Math.max(0, Math.min(steps.length - 1, i + +b.dataset.ts)); apply();
    try { localStorage.setItem(KEY, i); } catch {}
  });
  document.addEventListener('DOMContentLoaded', () => {
    if (reduced || !hasGSAP || typeof ScrollTrigger === 'undefined') return;
    document.querySelectorAll('.band img').forEach(img => gsap.fromTo(img, { yPercent: -6 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: img.closest('.band'), scrub: true } }));
  });
})();
