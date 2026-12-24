// Shared gait utilities: a clearly-synthetic signal generator (demo mode only) and
// feature extraction + a PLACEHOLDER rule-based screening used until a trained model is wired in.

const g = (x, m, s) => Math.exp(-((x - m) ** 2) / (2 * s * s));
const wrap = x => x - Math.floor(x);

export const GAIT_PERIOD = 1.1;                 // seconds per gait cycle (demo)
export const ZONE_NAMES = ['Heel', 'Midfoot', 'Forefoot'];

export function kneeAngle(ph, romScale = 1) {
  const a = 6 + 52 * g(ph, .72, .07) + 14 * g(ph, .15, .06);
  return 6 + (a - 6) * romScale;
}

/** One synthetic sample. params: { asym: 0..1 right-side unloading, romScale } */
export function sampleAt(t, p = {}) {
  const asym = p.asym || 0, rs = p.romScale ?? 1, T = GAIT_PERIOD;
  const ph = wrap(t / T), phR = wrap(ph + .5);
  const angle = kneeAngle(ph, rs) + (Math.random() - .5) * .8;
  const dt = .01, gy = (kneeAngle(wrap((t + dt) / T), rs) - kneeAngle(wrap((t - dt) / T), rs)) / (2 * dt);
  const w = 2 * Math.PI / T, n = () => (Math.random() - .5) * .06;
  const foot = (phase, load) => [
    load * 90 * g(phase, .08, .05), load * 55 * g(phase, .3, .09), load * 95 * g(phase, .5, .07)
  ].map(v => Math.max(0, v + (Math.random() - .5) * 2));
  return {
    t,
    angle,
    acc: [.35 * Math.sin(w * t) + n(), .2 * Math.cos(2 * w * t) + n(), 1 + .3 * Math.cos(2 * w * t) + n()],
    gyro: [(Math.random() - .5) * 8, gy + (Math.random() - .5) * 10, 12 * Math.sin(w * t) + (Math.random() - .5) * 6],
    fsr: [...foot(ph, 1), ...foot(phR, 1 - .45 * asym)]
  };
}

export function simulate(seconds = 30, hz = 20, params = {}) {
  const out = []; for (let i = 0; i < seconds * hz; i++) out.push(sampleAt(i / hz, params)); return out;
}

/* ---- feature extraction (works on real or simulated samples) ---- */
export function computeFeatures(s) {
  if (!s || s.length < 20) return null;
  const dur = s[s.length - 1].t - s[0].t; if (dur <= 0) return null;
  const angles = s.map(x => x.angle), rom = Math.max(...angles) - Math.min(...angles), peak = Math.max(...angles);
  const strikes = idx => { const out = []; let prev = s[0].fsr[idx]; for (const x of s) { const v = x.fsr[idx]; if (prev < 40 && v >= 40 && (!out.length || x.t - out[out.length - 1] > .3)) out.push(x.t); prev = v; } return out; };
  const L = strikes(0), R = strikes(3), steps = L.length + R.length;
  const cadence = steps / dur * 60;
  const mean = a => a.reduce((p, c) => p + c, 0) / (a.length || 1);
  const zoneMean = off => [0, 1, 2].map(z => mean(s.map(x => x.fsr[off + z])));
  const zl = zoneMean(0), zr = zoneMean(3), tl = zl.reduce((a, b) => a + b, 0), tr = zr.reduce((a, b) => a + b, 0);
  const si = (tl + tr) ? Math.abs(tl - tr) / (.5 * (tl + tr)) * 100 : 0;
  const ints = L.slice(1).map((v, i) => v - L[i]), im = mean(ints);
  const cv = ints.length > 2 ? Math.sqrt(mean(ints.map(v => (v - im) ** 2))) / im * 100 : null;
  return { duration: dur, rom, peak, steps, cadence, symmetry: si, zonesL: zl, zonesR: zr, loadL: tl, loadR: tr, strideCV: cv };
}

/* ---- PLACEHOLDER screening rules ----
 * These thresholds are NOT clinically validated. They exist so the pipeline runs end to end
 * and must be replaced by a trained, validated model (scikit-learn) before any real use. */
export const THRESHOLDS = { peakFlexionMin: 45, symmetryMax: 15, cadenceMin: 80, strideCVMax: 8 };

export function screen(f) {
  const T = THRESHOLDS, flags = [];
  if (f.peak < T.peakFlexionMin) flags.push({ k: 'Reduced peak knee flexion', v: `${f.peak.toFixed(0)}° (reference < ${T.peakFlexionMin}°)` });
  if (f.symmetry > T.symmetryMax) flags.push({ k: 'Left/right loading asymmetry', v: `${f.symmetry.toFixed(1)}% (reference > ${T.symmetryMax}%)` });
  if (f.cadence < T.cadenceMin) flags.push({ k: 'Low walking cadence', v: `${f.cadence.toFixed(0)} steps/min (reference < ${T.cadenceMin})` });
  if (f.strideCV != null && f.strideCV > T.strideCVMax) flags.push({ k: 'Variable stride timing', v: `${f.strideCV.toFixed(1)}% (reference > ${T.strideCVMax}%)` });
  const level = flags.length === 0 ? 'low' : flags.length === 1 ? 'mod' : 'high';
  const label = { low: 'Low indicators', mod: 'Moderate indicators', high: 'Elevated indicators' }[level];
  const rec = {
    low: 'No screening indicators were flagged in this session. Routine follow-up is reasonable; consult a clinician if there is knee pain or stiffness.',
    mod: 'One screening indicator was flagged. A clinical evaluation is recommended to interpret this and decide whether further assessment is needed.',
    high: 'Several screening indicators were flagged. A clinical evaluation by a physician or orthopaedic specialist is recommended.'
  }[level];
  return { level, label, flags, rec };
}

export const store = {
  get: (k, d = null) => { try { const v = localStorage.getItem('osteocare.' + k); return v ? JSON.parse(v) : d; } catch { return d; } },
  set: (k, v) => { try { localStorage.setItem('osteocare.' + k, JSON.stringify(v)); return true; } catch { return false; } }
};
