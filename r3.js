
/* round 3: the topic list beside the contact form */
(function () {
  var t = document.getElementById('c-topic'); if (!t) return;
  document.querySelectorAll('[data-topic]').forEach(function (b) { b.addEventListener('click', function () {
    t.value = b.dataset.topic; t.dispatchEvent(new Event('change', { bubbles: true })); t.dispatchEvent(new Event('input', { bubbles: true }));
    var f = t.form, first = [].filter.call(f.querySelectorAll('.f input'), function (i) { return !i.disabled && i.offsetParent; })[0]; f.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); first.focus({ preventScroll: true });
  }); });
  var mark = function () { document.querySelectorAll('[data-topic]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.topic === t.value); }); };
  t.addEventListener('change', mark); setTimeout(mark, 400); mark();
})();
