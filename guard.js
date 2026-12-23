// Page guard. Add  <script type="module" src="js/guard.js" data-guard="any|admin|demo"></script>  to a page that needs a sign-in.
// any = staff sign-in required.  admin = administrators only.  demo = open to signed-out visitors (the page itself shows a demo-only version);
// a signed-in account that must still change its temporary password is sent to do that first.
// Only active when the OsteoCare server is running; in local mode (no server) pages open as before.
// This is a convenience for the visitor: the SERVER enforces access on every request, whatever a page does.
import { getMode, call, whoami } from './api.js';

const need = (document.querySelector('script[data-guard]') || {}).dataset?.guard || 'any';

function block(message, linkHref, linkText) {
  const main = document.getElementById('main'); if (!main) return;
  main.replaceChildren();
  const box = document.createElement('div'); box.className = 'glass card auth-card'; box.style.marginTop = '120px';
  const h = document.createElement('h3'); h.textContent = 'Not available';
  const p = document.createElement('p'); p.textContent = message;
  const a = document.createElement('a'); a.className = 'btn primary sm'; a.href = linkHref; a.textContent = linkText; a.style.marginTop = '1rem';
  box.append(h, p, a); main.append(box);
}

(async () => {
  if ((await getMode()) !== 'server') {
    if (need === 'admin') block('Account management needs the OsteoCare server. Start the backend and open this page from it.', 'index.html', 'Back to home');
    return;
  }
  if (need === 'demo') {                              // visitors stay; signed-in staff are still held to the password rule
    const w = await whoami();
    if (w.user && w.user.mustChange) location.replace('login.html?change=1&next=' + encodeURIComponent(location.pathname.split('/').pop()));
    return;
  }
  const r = await call('GET', '/auth/me');            // a 401 sends the visitor to the login page (see api.js)
  if (!r.ok) return;
  if (r.data.mustChange) { location.replace('login.html?change=1&next=' + encodeURIComponent(location.pathname.split('/').pop())); return; }
  if (need === 'admin' && r.data.role !== 'admin') block('This page is only for administrators. Your account is a doctor account.', 'dashboard.html', 'Go to the dashboard');
})();
