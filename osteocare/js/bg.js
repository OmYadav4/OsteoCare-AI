// Layered 3D background: particles, moving grid, floating medical objects.
// Responds to mouse (gentle parallax) and scroll (depth + light intensity).
import * as THREE from 'three';

const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const mobile = matchMedia('(pointer: coarse)').matches || innerWidth < 760;
const canvas = document.getElementById('bg-canvas');
if (canvas) init();

function sprite() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'), grd = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  grd.addColorStop(0, 'rgba(255,255,255,1)'); grd.addColorStop(.25, 'rgba(255,255,255,.55)'); grd.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grd; g.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
}

function init() {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: true, powerPreference: 'low-power' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, mobile ? 1.25 : 1.75));
  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x050B14, 0.035);
  const camera = new THREE.PerspectiveCamera(60, 1, .1, 200);
  camera.position.set(0, 0, 14);
  const tex = sprite();

  /* A. particles in three depth layers */
  const layers = [];
  const total = mobile ? 220 : 700;
  [[.5, .06, 0x4fc3ff], [.38, .11, 0x00D9FF], [.25, .2, 0x7fe8ff]].forEach(([share, size, color], i) => {
    const n = Math.floor(total * share), pos = new Float32Array(n * 3), seed = new Float32Array(n);
    for (let k = 0; k < n; k++) { pos[k * 3] = (Math.random() - .5) * 50; pos[k * 3 + 1] = (Math.random() - .5) * 34; pos[k * 3 + 2] = -22 + Math.random() * 34; seed[k] = Math.random() * 6.28; }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({ size: size * 3, map: tex, color, transparent: true, opacity: .75, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true }));
    pts.userData = { seed, base: pos.slice(), depth: .4 + i * .5 };
    scene.add(pts); layers.push(pts);
  });

  /* B. perspective grid with glowing intersections */
  const grid = new THREE.Group(); grid.position.y = -8; scene.add(grid);
  const size = 60, div = 30, step = size / div;
  const lv = [];
  for (let i = 0; i <= div; i++) { const p = -size / 2 + i * step; lv.push(p, 0, -size / 2, p, 0, size / 2, -size / 2, 0, p, size / 2, 0, p); }
  const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(lv, 3));
  const gridMat = new THREE.LineBasicMaterial({ color: 0x00D9FF, transparent: true, opacity: .13 });
  grid.add(new THREE.LineSegments(lg, gridMat));
  const iv = [];
  for (let x = 0; x <= div; x += 2) for (let z = 0; z <= div; z += 2) iv.push(-size / 2 + x * step, 0, -size / 2 + z * step);
  const ig = new THREE.BufferGeometry(); ig.setAttribute('position', new THREE.Float32BufferAttribute(iv, 3));
  const nodeMat = new THREE.PointsMaterial({ size: .35, map: tex, color: 0x00C9A7, transparent: true, opacity: .55, depthWrite: false, blending: THREE.AdditiveBlending });
  grid.add(new THREE.Points(ig, nodeMat));

  /* D. floating medical objects */
  const glow = c => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: .5, blending: THREE.AdditiveBlending, depthWrite: false });
  const floaters = [];
  const place = (o, x, y, z, s = 1) => { o.position.set(x, y, z); o.scale.setScalar(s); o.userData.f = { x, y, z, sp: .15 + Math.random() * .25, ph: Math.random() * 6.28, rot: (Math.random() - .5) * .4 }; scene.add(o); floaters.push(o); };
  const cross = () => { const g = new THREE.Group(); const m = glow(0x00D9FF); g.add(new THREE.Mesh(new THREE.BoxGeometry(1, .3, .12), m), new THREE.Mesh(new THREE.BoxGeometry(.3, 1, .12), m)); return g; };
  const helix = () => { const g = new THREE.Group(), a = glow(0x00D9FF), b = glow(0x00C9A7), s = new THREE.SphereGeometry(.07, 8, 8), l = new THREE.LineBasicMaterial({ color: 0x4fc3ff, transparent: true, opacity: .3 });
    for (let i = 0; i < 28; i++) { const t = i * .42, y = i * .22 - 3; const p1 = new THREE.Mesh(s, a), p2 = new THREE.Mesh(s, b); p1.position.set(Math.cos(t), y, Math.sin(t)); p2.position.set(Math.cos(t + Math.PI), y, Math.sin(t + Math.PI)); g.add(p1, p2);
      g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([p1.position, p2.position]), l)); } return g; };
  const molecule = () => { const g = new THREE.Group(), pts = [[0, 0, 0], [1, .5, 0], [-.8, .7, .3], [.2, -1, .4], [1.4, -.6, -.3]], m = glow(0x00C9A7), l = new THREE.LineBasicMaterial({ color: 0x00C9A7, transparent: true, opacity: .4 });
    pts.forEach((p, i) => { const s = new THREE.Mesh(new THREE.SphereGeometry(i ? .13 : .22, 12, 12), m); s.position.set(...p); g.add(s); if (i) g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0, 0), s.position]), l)); }); return g; };
  const network = () => { const g = new THREE.Group(), ps = Array.from({ length: 9 }, () => new THREE.Vector3((Math.random() - .5) * 3, (Math.random() - .5) * 3, (Math.random() - .5) * 2)), m = glow(0x00D9FF), l = new THREE.LineBasicMaterial({ color: 0x00D9FF, transparent: true, opacity: .22 });
    ps.forEach(p => { const s = new THREE.Mesh(new THREE.SphereGeometry(.07, 8, 8), m); s.position.copy(p); g.add(s); });
    for (let i = 0; i < ps.length; i++) for (let j = i + 1; j < ps.length; j++) if (ps[i].distanceTo(ps[j]) < 1.8) g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([ps[i], ps[j]]), l)); return g; };
  const count = mobile ? 1 : 2;
  for (let i = 0; i < count; i++) {
    place(cross(), -14 + i * 3, 6 - i * 3, -6 - i * 2, .7 + i * .3); place(cross(), 13 - i * 2, -4 + i * 5, -8, .6 + i * .2);
  }
  place(helix(), -12, 0, -8, .9); if (!mobile) place(helix(), 13, 2, -12, .8);
  place(molecule(), 9, 7, -6, 1.1); if (!mobile) place(molecule(), -8, -6, -9, 1);
  place(network(), -5, 8, -10, 1.3); if (!mobile) place(network(), 6, -8, -10, 1.2);

  /* E + F. interaction state */
  const mouse = { x: 0, y: 0, sx: 0, sy: 0 };
  addEventListener('pointermove', e => { mouse.x = e.clientX / innerWidth - .5; mouse.y = e.clientY / innerHeight - .5; }, { passive: true });
  let scrollP = 0;
  const readScroll = () => { const h = document.documentElement.scrollHeight - innerHeight; scrollP = h > 0 ? scrollY / h : 0; };
  addEventListener('scroll', readScroll, { passive: true }); readScroll();

  const fogEl = document.querySelector('.fog');
  function resize() { renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); }
  resize(); addEventListener('resize', resize);

  let running = true, t = 0, last = performance.now();
  document.addEventListener('visibilitychange', () => { running = !document.hidden; if (running) { last = performance.now(); loop(); } });

  function frame(dt) {
    t += dt;
    mouse.sx += (mouse.x - mouse.sx) * .04; mouse.sy += (mouse.y - mouse.sy) * .04;
    // scroll: camera drifts forward into the scene, light pulses between sections
    const targetZ = 14 - scrollP * 9;
    camera.position.z += (targetZ - camera.position.z) * .05;
    camera.position.x = mouse.sx * 2.2; camera.position.y = -mouse.sy * 1.4 - scrollP * 3;
    camera.lookAt(0, -scrollP * 3, 0);
    const intensity = .55 + .45 * Math.sin(scrollP * Math.PI * 5 + .6) ** 2;
    gridMat.opacity = .08 + .12 * intensity; nodeMat.opacity = .3 + .4 * intensity;
    if (fogEl) fogEl.style.opacity = (.55 + .45 * intensity).toFixed(3);
    grid.position.z = (t * .6) % step;                         // grid slowly slides toward the viewer
    layers.forEach(p => {
      const a = p.geometry.attributes.position.array, { seed, base, depth } = p.userData;
      for (let i = 0; i < seed.length; i++) {
        a[i * 3] = base[i * 3] + Math.sin(t * .15 + seed[i]) * .6 * depth;
        a[i * 3 + 1] = base[i * 3 + 1] + Math.cos(t * .12 + seed[i] * 1.3) * .5 * depth + ((t * .12 * depth) % 34 > 17 ? 0 : 0);
      }
      p.geometry.attributes.position.needsUpdate = true;
      p.rotation.y = mouse.sx * .25 * depth; p.rotation.x = mouse.sy * .15 * depth;
    });
    floaters.forEach(o => { const f = o.userData.f; o.position.y = f.y + Math.sin(t * f.sp + f.ph) * .8; o.position.x = f.x + Math.cos(t * f.sp * .7 + f.ph) * .5; o.rotation.y += f.rot * dt; o.rotation.x += f.rot * .4 * dt; });
    renderer.render(scene, camera);
  }
  function loop() {
    if (!running) return;
    const now = performance.now(), dt = Math.min(.05, (now - last) / 1000); last = now;
    frame(dt); requestAnimationFrame(loop);
  }
  if (reduced) frame(0.016); else loop();   // reduced motion: a single still frame
}
