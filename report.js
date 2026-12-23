// Shared by the dashboard and the patient page: fills #print-report and opens the browser's print dialog (Save as PDF).
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export function printReport(p) {
  if (!p) return;
  const sc = p.screenings || [];
  document.getElementById('print-report').innerHTML = `<h1 style="font-size:22pt">OsteoCare AI: screening report</h1>
    <p><b>${esc(p.name)}</b> · ${esc(p.id)} · ${esc(p.age)} y · ${esc(p.sex)}</p><p>Generated ${new Date().toLocaleString()}</p><hr>
    ${sc.map(s => `<h3 style="margin-top:14pt">${new Date(s.date).toLocaleString()}: ${esc(s.label)}${s.source === 'simulated' ? ' (SIMULATED DATA, NOT A REAL PATIENT MEASUREMENT)' : ''}</h3>
      <p>Peak flexion ${s.f.peak.toFixed(0)}° · ROM ${s.f.rom.toFixed(0)}° · cadence ${s.f.cadence.toFixed(0)}/min · L/R asymmetry ${s.f.symmetry.toFixed(1)}%</p>
      <p>${s.flags.length ? 'Flags: ' + s.flags.map(esc).join('; ') : 'No indicators flagged.'}</p><p><i>${esc(s.rec)}</i></p>`).join('')}
    <hr><p style="font-size:9pt">Preliminary, sensor-based screening only. Not a diagnosis and not an X-ray severity grade. Thresholds are placeholders and not clinically validated. Consult a qualified clinician.</p>`;
  document.body.classList.add('printing'); document.getElementById('print-report').classList.remove('hidden');
  window.print();
  setTimeout(() => { document.body.classList.remove('printing'); document.getElementById('print-report').classList.add('hidden'); }, 500);
}

