(function () {
  var d = document, t0 = Date.now();
  d.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });

  // mobile menu: close after choosing a link, keyboard support on the toggle
  var toggle = d.getElementById('menu'), mbtn = d.querySelector('.menu-btn');
  function syncMenu() { if (mbtn) mbtn.setAttribute('aria-expanded', toggle && toggle.checked ? 'true' : 'false'); }
  if (toggle) toggle.addEventListener('change', syncMenu);
  if (mbtn) mbtn.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle.checked = !toggle.checked; syncMenu(); }
  });
  d.querySelectorAll('.nav a').forEach(function (a) { a.addEventListener('click', function () { if (toggle) { toggle.checked = false; syncMenu(); } }); });
  syncMenu();

  var form = d.getElementById('enquiry-form');
  if (!form) return;
  var hasSupport = false;
  try { hasSupport = CSS.supports('selector(:has(*))'); } catch (e) {}
  if (!hasSupport) form.classList.add('no-has');

  var CATS = { owner: 'cat-owner', agent: 'cat-agent', partner: 'cat-partner' };
  function current() { var r = form.querySelector('.cats input:checked'); return r ? r.id.replace('cat-', '') : 'owner'; }
  function apply() {
    var c = current();
    form.querySelectorAll('.group').forEach(function (g) {
      var on = g.getAttribute('data-cat') === c;
      if (on) g.setAttribute('data-active', ''); else g.removeAttribute('data-active');
      g.querySelectorAll('input,select,textarea').forEach(function (f) { f.disabled = !on; });
    });
    hideNote();
  }
  function select(cat) { var r = CATS[cat] && d.getElementById(CATS[cat]); if (r) { r.checked = true; apply(); } }
  form.querySelectorAll('.cats input').forEach(function (r) { r.addEventListener('change', apply); });

  var m = /[?&]enquiry=(owner|agent|partner)\b/.exec(location.search);
  select(m ? m[1] : current());
  d.querySelectorAll('a[href*="enquiry="]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var mm = /enquiry=(owner|agent|partner)\b/.exec(a.getAttribute('href'));
      if (!mm) return;
      e.preventDefault();
      if (toggle) { toggle.checked = false; syncMenu(); }
      select(mm[1]);
      var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
      d.getElementById('contact').scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' });
      history.replaceState(null, '', '?enquiry=' + mm[1] + '#contact');
      setTimeout(function () { var f = form.querySelector('.group[data-active] input'); if (f) f.focus({ preventScroll: true }); }, reduce ? 0 : 500);
    });
  });

  var note = d.getElementById('form-note');
  function hideNote() { if (note) { note.hidden = true; note.classList.remove('err'); } }
  function show(msg, err) { note.textContent = msg; note.hidden = false; note.classList.toggle('err', !!err); note.scrollIntoView({ block: 'nearest' }); }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    hideNote();
    form.querySelectorAll('[aria-invalid]').forEach(function (f) { f.removeAttribute('aria-invalid'); });
    var fields = Array.prototype.filter.call(form.querySelectorAll('input,select,textarea'), function (f) { return !f.disabled && f.required; });
    var bad = fields.filter(function (f) { return f.type === 'checkbox' ? !f.checked : !f.checkValidity(); });
    if (bad.length) {
      bad.forEach(function (f) { f.setAttribute('aria-invalid', 'true'); });
      show('Please complete the highlighted fields' + (bad.some(function (f) { return f.type === 'checkbox'; }) ? ' and confirm the privacy consent.' : '.'), true);
      bad[0].focus(); return;
    }
    var hp = form.querySelector('[name="botcheck"]');
    if ((hp && hp.checked) || Date.now() - t0 < 3000) { show('Thank you. Your enquiry has been received.'); return; } // silently drop bots

    var labels = { owner: 'Property owner', agent: 'Estate agent', partner: 'Investment partner' };
    var data = {};
    Array.prototype.forEach.call(form.elements, function (f) {
      if (!f.name || f.disabled || f.name === 'botcheck') return;
      if ((f.type === 'radio' || f.type === 'checkbox') && !f.checked) return;
      if (f.value !== '') data[f.name] = f.value;
    });
    data.subject = 'New website enquiry: ' + labels[current()];
    delete data.redirect; // only used by the no-JavaScript fallback
    var em = form.querySelector('.group[data-active] input[type=email]');
    if (em) data.email = em.value;

    if (form.getAttribute('data-live') !== '1') {
      show('Thank you. This is a preview: the form will send to the business email once it is connected.');
      return;
    }
    var btn = form.querySelector('button[type=submit]'); btn.disabled = true;
    fetch('https://api.web3forms.com/submit', {
      method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data)
    }).then(function (r) { return r.json().catch(function () { return { success: false }; }); })
      .then(function (j) {
        if (j && j.success) { form.reset(); select('owner'); show('Thank you. Your enquiry has been sent and we will be in touch.'); }
        else show('Sorry, your enquiry could not be sent. Please try again, or message us on WhatsApp.', true);
      })
      .catch(function () {
        // The background request was blocked (network, privacy tools or a security check on the form service).
        // Fall back to a normal form submission: the browser goes to the form service and returns to our thank-you page.
        var sub = form.querySelector('[name="subject"]'); if (sub) sub.value = data.subject;
        var rt = form.querySelector('[name="email"][type="hidden"]');
        if (!rt) { rt = d.createElement('input'); rt.type = 'hidden'; rt.name = 'email'; form.appendChild(rt); }
        rt.value = data.email || '';
        show('Sending your enquiry…');
        HTMLFormElement.prototype.submit.call(form);
      })
      .then(function () { btn.disabled = false; });
  });
})();
