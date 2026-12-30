(function () {
  var d = document;
  d.documentElement.classList.add('js');

  // year
  d.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });

  // close the mobile menu after choosing a link
  var toggle = d.getElementById('menu');
  d.querySelectorAll('.nav a').forEach(function (a) {
    a.addEventListener('click', function () { if (toggle) toggle.checked = false; });
  });

  // preselect the enquiry type from ?enquiry=...
  var sel = d.getElementById('f-enquiry');
  function preselect(href) {
    if (!sel) return;
    var m = /[?&]enquiry=([a-z-]+)/.exec(href || location.search);
    if (m && sel.querySelector('option[value="' + m[1] + '"]')) sel.value = m[1];
  }
  preselect();
  d.querySelectorAll('a[href*="enquiry="]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      if (!sel) return;
      e.preventDefault();
      preselect(a.getAttribute('href'));
      d.getElementById('contact').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
      history.replaceState(null, '', '#contact');
    });
  });

  // reveal on scroll (content is visible without JS)
  var els = d.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach(function (el) { io.observe(el); });
  } else { els.forEach(function (el) { el.classList.add('in'); }); }

  // enquiry form: validate; delivery is connected once the business email is set up
  var form = d.getElementById('enquiry-form');
  if (form) form.addEventListener('submit', function (e) {
    e.preventDefault();
    var note = d.getElementById('form-note');
    var bad = Array.prototype.filter.call(form.querySelectorAll('[required]'), function (f) { return !f.checkValidity(); });
    form.querySelectorAll('[aria-invalid]').forEach(function (f) { f.removeAttribute('aria-invalid'); });
    if (bad.length) {
      bad.forEach(function (f) { f.setAttribute('aria-invalid', 'true'); });
      note.textContent = 'Please complete the highlighted fields.';
      note.hidden = false; bad[0].focus(); return;
    }
    note.textContent = 'Thank you. This is a preview: the form will send to your business email once it is connected.';
    note.hidden = false;
  });
})();
