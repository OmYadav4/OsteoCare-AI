import { isVisitor, listPatients } from './api.js';
isVisitor().then(v => {
  if (!v) {
    listPatients().then(r => (r.patients || []).forEach(p => document.getElementById('x-pat').add(new Option(`${p.name} (${p.id})`, p.id))));
    return;
  }
  document.getElementById('x-controls').style.display = 'none';
  document.getElementById('x-note').hidden = false;
});
(() => {
  const $ = id => document.getElementById(id);
  const file = $('x-file'), button = $('x-run'), message = $('x-msg');
  file.onchange = () => {
    const f = file.files[0];
    button.disabled = !f;
    $('x-result').hidden = $('x-heat').hidden = true;
    $('x-preview').hidden = !f;
    if (f) $('x-preview').src = URL.createObjectURL(f);
    message.textContent = '';
  };
  button.onclick = async () => {
    const body = file.files[0];
    button.disabled = file.disabled = true;
    message.textContent = 'Analyzing. The first run downloads the model and takes longer.';
    try {
      const r = await fetch('/api/xray?patient=' + encodeURIComponent($('x-pat').value), { method: 'POST', body });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Server error');
      $('x-label').textContent = d.prediction;
      $('x-probs').innerHTML = Object.entries(d.probabilities).map(([name, p]) =>
        `<li>${name} <meter value="${p}"></meter>${(p * 100).toFixed(1)}%</li>`).join('');
      $('x-heat').src = d.heatmap;
      $('x-result').hidden = $('x-heat').hidden = false;
      message.textContent = d.saved ? 'Saved to the patient record.' : 'Not saved.';
    } catch (e) {
      message.textContent = 'Analysis failed. Check that the backend is running. ' + e.message;
    }
    button.disabled = file.disabled = false;
  };
})();
