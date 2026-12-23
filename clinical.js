// Clinical check from registration answers. A rule based on the NICE NG226 criteria, NOT a machine-learning model.
export function clinicalCheck(p) {
  const s = p.symptoms || [], h = p.history || [];
  const age = p.age >= 45;
  const pain = s.includes('Pain during walking or activity');
  const longStiff = s.includes('Morning stiffness over 30 minutes');
  const met = age && pain && !longStiff;

  const factors = [];
  const bmi = p.h && p.w ? p.w / (p.h / 100) ** 2 : null;
  if (bmi >= 25) factors.push(`BMI ${bmi.toFixed(1)}`);
  ['Previous knee injury', 'Previous knee surgery', 'Family history of arthritis', 'Physically demanding work']
    .forEach(x => { if (h.includes(x)) factors.push(x); });

  return {
    met, factors,
    label: met ? 'Matches clinical OA criteria' : 'Criteria not matched',
    advice: met
      ? 'Please refer to a doctor to confirm. This is not a diagnosis.'
      : 'Based only on what was recorded. This does not rule out osteoarthritis. See a doctor if knee trouble continues.'
  };
}
