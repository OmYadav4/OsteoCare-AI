// Procedural 3D knee (femur, tibia, fibula, patella, cartilage, menisci, joint space)
// with holographic rings, AI scan beam, glowing anatomical points and projected annotations.
// If assets/models/knee.glb exists it is loaded instead of the procedural model.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const mobile = matchMedia('(pointer: coarse)').matches || innerWidth < 760;

const boneMat = () => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  uniforms: { c: { value: new THREE.Color(0x00D9FF) }, scanY: { value: -9 } },
  vertexShader: `varying vec3 vN; varying vec3 vW; void main(){ vN = normalize(normalMatrix*normal); vec4 w = modelMatrix*vec4(position,1.); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform vec3 c; uniform float scanY; varying vec3 vN; varying vec3 vW;
    void main(){ float f = pow(1. - abs(dot(normalize(vN), vec3(0.,0.,1.))), 2.2);
      float scan = smoothstep(.35, 0., abs(vW.y - scanY));
      vec3 col = c * (.12 + f*1.1) + vec3(.6,1.,1.)*scan*.9;
      gl_FragColor = vec4(col, .22 + f*.6 + scan*.5); }`
});

function wire(geo, color = 0x00D9FF, o = .18) {
  return new THREE.LineSegments(new THREE.WireframeGeometry(geo), new THREE.LineBasicMaterial({ color, transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false }));
}

function buildKnee(mats) {
  const g = new THREE.Group();
  const add = (geo, pos, scale = [1, 1, 1], rot = [0, 0, 0], mat) => {
    const m = new THREE.Mesh(geo, mat || (() => { const x = boneMat(); mats.push(x); return x; })());
    m.position.set(...pos); m.scale.set(...scale); m.rotation.set(...rot);
    const w = wire(geo); w.position.copy(m.position); w.scale.copy(m.scale); w.rotation.copy(m.rotation);
    g.add(m, w); return m;
  };
  // femur: tapered shaft + two condyles
  add(new THREE.CylinderGeometry(.5, .72, 3.2, 20, 8), [0, 2.1, 0]);
  add(new THREE.SphereGeometry(.62, 20, 16), [-.46, .35, 0], [1, .95, 1.15]);
  add(new THREE.SphereGeometry(.62, 20, 16), [.46, .35, 0], [1, .95, 1.15]);
  add(new THREE.SphereGeometry(.7, 18, 14), [0, .85, -.1], [1.4, .8, 1]);
  // tibia: plateau + shaft, fibula alongside
  add(new THREE.CylinderGeometry(1.0, .85, .34, 24, 1), [0, -.62, 0], [1, 1, .9]);
  add(new THREE.CylinderGeometry(.46, .56, 3.4, 18, 8), [0, -2.4, .02]);
  add(new THREE.CylinderGeometry(.14, .17, 3.1, 12, 6), [.95, -2.1, -.18]);
  add(new THREE.SphereGeometry(.2, 12, 10), [.95, -.8, -.18]);
  // patella
  add(new THREE.SphereGeometry(.5, 18, 14), [0, .25, 1.0], [.95, 1.1, .45]);
  // cartilage (teal) on condyles + plateau, menisci
  const cart = new THREE.MeshBasicMaterial({ color: 0x00C9A7, transparent: true, opacity: .55, blending: THREE.AdditiveBlending, depthWrite: false });
  add(new THREE.SphereGeometry(.64, 20, 12, 0, 6.283, 1.9, 1.2), [-.46, .35, 0], [1, .95, 1.15], [0, 0, 0], cart);
  add(new THREE.SphereGeometry(.64, 20, 12, 0, 6.283, 1.9, 1.2), [.46, .35, 0], [1, .95, 1.15], [0, 0, 0], cart);
  add(new THREE.CylinderGeometry(.98, .98, .05, 24), [0, -.42, 0], [1, 1, .9], [0, 0, 0], cart);
  const men = new THREE.MeshBasicMaterial({ color: 0x7fffe8, transparent: true, opacity: .45, blending: THREE.AdditiveBlending, depthWrite: false });
  add(new THREE.TorusGeometry(.42, .1, 10, 28, Math.PI * 1.55), [-.48, -.3, 0], [1, 1, 1], [Math.PI / 2, 0, -.4], men);
  add(new THREE.TorusGeometry(.42, .1, 10, 28, Math.PI * 1.55), [.48, -.3, 0], [1, 1, 1], [Math.PI / 2, 0, Math.PI + .4], men);
  return g;
}

// points on the knee that carry glowing markers and labels (world-space inside the knee group)
const POINTS = [
  { id: 'fem', p: [-.9, 1.3, 0], label: 'Femoral condyle', sub: 'Distal femur', side: 'left' },
  { id: 'pat', p: [.3, .3, 1.3], label: 'Patella', sub: 'Kneecap', side: 'right' },
  { id: 'cart', p: [.55, -.1, .7], label: 'Articular cartilage', sub: 'Gliding surface', side: 'right' },
  { id: 'joint', p: [-1.0, -.45, .6], label: 'Joint space', sub: 'Between femur and tibia', side: 'left' },
  { id: 'tib', p: [.5, -1.8, .5], label: 'Tibial plateau', sub: 'Proximal tibia', side: 'right' }
];

export function mountKnee(container, opts = {}) {
  const o = Object.assign({ scan: true, rings: true, annotations: true, interactive: true, zoom: 1, rotateSpeed: .18 }, opts);
  const renderer = new THREE.WebGLRenderer({ antialias: !mobile, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, mobile ? 1.25 : 2));
  container.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(36, 1, .1, 100); camera.position.set(0, .2, 11 / o.zoom);

  const rig = new THREE.Group(); scene.add(rig);
  const kneeHolder = new THREE.Group(); rig.add(kneeHolder);
  const mats = [];
  let kneeGroup = buildKnee(mats); kneeHolder.add(kneeGroup);

  // optional photoreal model: drop a glTF at assets/models/knee.glb
  new GLTFLoader().load('assets/models/knee.glb', gltf => {
    kneeHolder.remove(kneeGroup);
    const m = gltf.scene; const box = new THREE.Box3().setFromObject(m), s = 6 / (box.max.y - box.min.y), c = box.getCenter(new THREE.Vector3());
    m.scale.setScalar(s); m.position.sub(c.multiplyScalar(s)); kneeHolder.add(m); kneeGroup = m;
  }, undefined, () => {});

  // glowing anatomical points
  const dotTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, '#fff'); r.addColorStop(.3, 'rgba(0,217,255,.8)'); r.addColorStop(1, 'rgba(0,217,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const sprites = POINTS.map(pt => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotTex, transparent: true, blending: THREE.AdditiveBlending, depthTest: false })); s.position.set(...pt.p); s.scale.setScalar(.45); kneeHolder.add(s); return s; });

  // holographic rings
  const rings = [];
  if (o.rings) [[2.6, .012, .9], [3.1, .008, -.6], [3.6, .006, .4]].forEach(([r, w, sp], i) => {
    const m = new THREE.Mesh(new THREE.TorusGeometry(r, w, 6, 120), new THREE.MeshBasicMaterial({ color: i === 1 ? 0x00C9A7 : 0x00D9FF, transparent: true, opacity: .45, blending: THREE.AdditiveBlending, depthWrite: false }));
    m.rotation.x = Math.PI / 2 + (i - 1) * .25; m.userData.sp = sp; m.position.y = -.2; rig.add(m); rings.push(m);
  });

  // AI scan beam
  let beam, beamMat;
  if (o.scan) {
    beamMat = new THREE.MeshBasicMaterial({ color: 0x00FFD5, transparent: true, opacity: .35, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false });
    beam = new THREE.Mesh(new THREE.RingGeometry(0, 2.5, 48), beamMat); beam.rotation.x = -Math.PI / 2;
    rig.add(beam);
    const edge = new THREE.Mesh(new THREE.TorusGeometry(2.5, .018, 6, 96), new THREE.MeshBasicMaterial({ color: 0x9fffee, transparent: true, opacity: .9, blending: THREE.AdditiveBlending }));
    edge.rotation.x = Math.PI / 2; beam.add(edge);
  }

  // floating dust around the knee
  const n = mobile ? 70 : 180, pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, r = 2 + Math.random() * 2.6; pos[i * 3] = Math.cos(a) * r; pos[i * 3 + 1] = (Math.random() - .5) * 8; pos[i * 3 + 2] = Math.sin(a) * r; }
  const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const dust = new THREE.Points(dg, new THREE.PointsMaterial({ size: .06, map: dotTex, transparent: true, opacity: .8, blending: THREE.AdditiveBlending, depthWrite: false, color: 0x7fe8ff }));
  rig.add(dust);

  // HTML annotations (projected every frame)
  const labels = [];
  if (o.annotations) POINTS.forEach(pt => {
    const el = document.createElement('div'); el.className = 'annot' + (pt.side === 'left' ? ' right' : '');
    el.innerHTML = `<div>${pt.label}<small>${pt.sub}</small></div>`; container.appendChild(el); labels.push({ el, pt, v: new THREE.Vector3() });
  });

  const mouse = { x: 0, y: 0 };
  if (o.interactive) addEventListener('pointermove', e => { const r = container.getBoundingClientRect(); mouse.x = ((e.clientX - r.left) / r.width - .5) * 2; mouse.y = ((e.clientY - r.top) / r.height - .5) * 2; }, { passive: true });

  function resize() { const w = container.clientWidth, h = container.clientHeight; if (!w || !h) return; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  new ResizeObserver(resize).observe(container); resize();

  let t = 0, last = performance.now(), visible = true, running = true;
  new IntersectionObserver(es => { visible = es[0].isIntersecting; }).observe(container);
  document.addEventListener('visibilitychange', () => { running = !document.hidden; if (running) { last = performance.now(); loop(); } });

  function frame(dt) {
    t += dt;
    kneeHolder.rotation.y = Math.sin(t * o.rotateSpeed) * .75 + t * .05;   // slow rotation, never a full spin so labels stay readable
    kneeHolder.position.y = Math.sin(t * .9) * .12;                         // gentle float
    if (o.still != null) { kneeHolder.rotation.y = o.still; kneeHolder.position.y = 0; }   // fixed pose (used to render still images)
    rig.rotation.y += (mouse.x * .35 - rig.rotation.y) * .04;
    camera.position.x += (mouse.x * 1.1 - camera.position.x) * .04;
    camera.position.y += (.2 - mouse.y * .8 - camera.position.y) * .04;
    camera.lookAt(0, 0, 0);
    rings.forEach(r => { r.rotation.z += r.userData.sp * dt; });
    dust.rotation.y += dt * .05;
    if (beam) {
      const p = (t * .22) % 1, y = -3.4 + Math.abs(Math.sin(p * Math.PI)) * 6.8 * (p < .5 ? 1 : 1);
      const yy = o.scanAt != null ? o.scanAt : -3.4 + (p < .5 ? p * 2 : 2 - p * 2) * 6.8; beam.position.y = yy; beamMat.opacity = .22 + .15 * Math.sin(t * 6);
      mats.forEach(m => m.uniforms.scanY.value = yy);
    }
    sprites.forEach((s, i) => s.scale.setScalar(.38 + .12 * Math.sin(t * 2.4 + i)));
    renderer.render(scene, camera);
    const w = container.clientWidth, h = container.clientHeight;
    labels.forEach(l => {
      l.v.set(...l.pt.p); kneeHolder.localToWorld(l.v); l.v.project(camera);
      const x = (l.v.x * .5 + .5) * w, y = (-l.v.y * .5 + .5) * h, front = l.v.z < 1;
      const off = l.pt.side === 'left' ? -(l.el.offsetWidth + 6) : 6;
      l.el.style.transform = `translate(${x + off}px,${y - 14}px)`;
      l.el.style.opacity = front && w > 380 ? '' : '0';
    });
  }
  function loop() {
    if (!running) return;
    const now = performance.now(), dt = Math.min(.05, (now - last) / 1000); last = now;
    if (visible) frame(dt);
    if (!reduced) requestAnimationFrame(loop);
  }
  if (reduced) { frame(.016); setTimeout(() => frame(.016), 400); } else loop();
  return { renderer, scene, camera };
}

window.mountKnee = mountKnee;   // used by tools/render-knee.html to render still images
document.querySelectorAll('[data-knee]').forEach(el => {
  const v = el.dataset.knee;
  mountKnee(el, v === 'scan' ? { zoom: 1, rotateSpeed: .25 } : v === 'about' ? { annotations: false, zoom: 1.05 } : {});
});
