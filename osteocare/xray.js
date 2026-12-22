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
    const body = new FormData();
    body.append('image', file.files[0]);
    button.disabled = file.disabled = true;
    message.textContent = 'Analyzing. The first run downloads the model and takes longer.';
    try {
      const r = await fetch('/api/xray', { method: 'POST', body });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error);
      $('x-label').textContent = d.prediction;
      $('x-probs').innerHTML = Object.entries(d.probabilities).map(([name, p]) =>
        `<li>${name} <meter value="${p}"></meter>${(p * 100).toFixed(1)}%</li>`).join('');
      $('x-heat').src = d.heatmap;
      $('x-result').hidden = $('x-heat').hidden = false;
      message.textContent = '';
    } catch (e) {
      message.textContent = 'Analysis failed. Check that the backend is running. ' + e.message;
    }
    button.disabled = file.disabled = false;
  };
})();
