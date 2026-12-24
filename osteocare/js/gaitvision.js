const CDN = 'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14';
const MODEL = 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task';
const LEGS = { left: [23, 25, 27], right: [24, 26, 28] };   // hip, knee, ankle

const $ = id => document.getElementById(id);
const video = $('video'), canvas = $('overlay'), ctx = canvas.getContext('2d');
let landmarker, recorder, recording = false, samples = [], chunks = [], started = 0, lastTime = -1;
const results = {};

function flexion(p, [h, k, a]) {
  const w = canvas.width, ht = canvas.height;
  const u = [(p[h].x - p[k].x) * w, (p[h].y - p[k].y) * ht];
  const v = [(p[a].x - p[k].x) * w, (p[a].y - p[k].y) * ht];
  const cos = (u[0] * v[0] + u[1] * v[1]) / (Math.hypot(...u) * Math.hypot(...v));
  return 180 - Math.acos(Math.max(-1, Math.min(1, cos))) * 180 / Math.PI;
}

function frame() {
  if (video.currentTime !== lastTime) {
    lastTime = video.currentTime;
    const pose = landmarker.detectForVideo(video, performance.now()).landmarks[0];
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    let best = null;
    if (pose) {
      // side view: use the leg the camera sees best
      for (const [side, ids] of Object.entries(LEGS)) {
        const seen = Math.min(...ids.map(i => pose[i].visibility));
        if (seen > 0.6 && (!best || seen > best.seen)) best = { side, ids, seen };
      }
    }
    if (best) {
      const angle = flexion(pose, best.ids);
      ctx.strokeStyle = '#00D9FF';
      ctx.lineWidth = 6;
      ctx.beginPath();
      best.ids.forEach(i => ctx.lineTo(pose[i].x * canvas.width, pose[i].y * canvas.height));
      ctx.stroke();
      $('angle').textContent = `${Math.round(angle)}° (${best.side})`;
      if (recording) samples.push({ t: (performance.now() - started) / 1000, side: best.side, angle });
    } else $('angle').textContent = '--';
  }
  requestAnimationFrame(frame);
}

function analyse() {
  const count = side => samples.filter(s => s.side === side).length;
  const side = count('left') >= count('right') ? 'left' : 'right';
  const data = samples.filter(s => s.side === side);
  if (data.length < 45) return 'Not enough of the leg was visible. Move back and record again.';
  const sorted = data.map(s => s.angle).sort((a, b) => a - b);
  const low = sorted[Math.floor(sorted.length * 0.05)], high = sorted[Math.floor(sorted.length * 0.95)];
  // one stride = knee bends past 35 degrees, then straightens below 20
  const strides = [];
  let bent = false;
  for (const s of data) {
    if (!bent && s.angle > 35) { bent = true; strides.push(s.t); }
    else if (bent && s.angle < 20) bent = false;
  }
  const n = strides.length;
  const cadence = n > 1 ? Math.round((n - 1) * 120 / (strides[n - 1] - strides[0])) : '--';
  results[side] = high - low;
  const cells = $(side).children;
  cells[1].textContent = `${Math.round(high - low)}°`;
  cells[2].textContent = `${Math.round(high)}°`;
  cells[3].textContent = cadence;
  if (results.left != null && results.right != null)
    $('diff').textContent = `${Math.round(Math.abs(results.left - results.right))}°`;
  return `Recorded the ${side} leg.`;
}

$('cam').onclick = async () => {
  $('cam').disabled = true;
  $('msg').textContent = 'Loading camera and pose model…';
  try {
    const { FilesetResolver, PoseLandmarker } = await import(`${CDN}/vision_bundle.mjs`);
    const files = await FilesetResolver.forVisionTasks(`${CDN}/wasm`);
    landmarker = await PoseLandmarker.createFromOptions(files, { baseOptions: { modelAssetPath: MODEL }, runningMode: 'VIDEO' });
    video.srcObject = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment', width: 1280 }, audio: false });
    await video.play();
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    $('rec').disabled = false;
    $('msg').textContent = 'Camera is on.';
    frame();
  } catch (e) {
    $('cam').disabled = false;
    $('msg').textContent = 'Could not start. Allow camera access, check the internet and open on localhost or HTTPS. ' + e.message;
  }
};

$('rec').onclick = () => {
  recording = !recording;
  $('rec').textContent = recording ? 'Stop recording' : 'Start recording';
  if (recording) {
    samples = []; chunks = []; started = performance.now(); recorder = null;
    $('csv').disabled = true;
    $('vid').hidden = true;
    if ($('consent').checked) {
      recorder = new MediaRecorder(video.srcObject);
      recorder.ondataavailable = e => chunks.push(e.data);
      recorder.onstop = () => {
        const type = recorder.mimeType;
        $('vid').href = URL.createObjectURL(new Blob(chunks, { type }));
        $('vid').download = 'gait.' + (type.includes('mp4') ? 'mp4' : 'webm');
        $('vid').hidden = false;
      };
      recorder.start();
    }
    $('msg').textContent = 'Recording. Walk across the frame.';
  } else {
    if (recorder) recorder.stop();
    $('csv').disabled = !samples.length;
    $('msg').textContent = analyse();
  }
};

$('csv').onclick = () => {
  const text = 'seconds,leg,knee_flexion_deg\n' + samples.map(s => `${s.t.toFixed(2)},${s.side},${s.angle.toFixed(1)}`).join('\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], { type: 'text/csv' }));
  a.download = 'gait_angles.csv';
  a.click();
};
