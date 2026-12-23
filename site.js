/* אול אורגני: home effects, shelf-to-product transition, where-to-buy. No libraries, no tracking. */
(function () {
  var D = document, H = D.documentElement, $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); };
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, fine = matchMedia('(hover:hover) and (pointer:fine)').matches;
  function calm() { return reduce || H.classList.contains('a11y-pause'); }
  function seen(el, cb, m) { if (!el) return; if (!('IntersectionObserver' in window)) return cb(); var o = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { o.disconnect(); cb(); } }, { rootMargin: m || '0px 0px -18% 0px' }); o.observe(el); }

  // hero: photos open through the house shape
  var hx = $('[data-hx]');
  if (hx) {
    var s = $$('.hs', hx), i = 0, btn = $('[data-hx-next]');
    var load = function (d) { var t = $('template', d); if (t) d.replaceChildren(t.content.cloneNode(true)); return $('img', d); };
    var next = function () {
            var n = (i + 1) % s.length, im = load(s[n]);
      var go = function () { s.forEach(function (x) { x.classList.remove('is-was', 'enter'); }); s[i].classList.remove('is-on'); s[i].classList.add('is-was'); i = n; s[i].classList.add('is-on', 'enter'); load(s[(i + 1) % s.length]); };
      (im.decode ? im.decode() : Promise.resolve()).then(go, go);
    };
    ['pointerenter', 'focus'].forEach(function (ev) { btn.addEventListener(ev, function () { load(s[(i + 1) % s.length]); }); }); btn.addEventListener('click', next);
  }

  // things that arrive once, when first seen
  $$('.shelf[data-land]').forEach(function (u) { if (calm()) return; u.classList.add('pre'); seen(u, function () { u.classList.remove('pre'); u.classList.add('land'); setTimeout(function () { u.classList.remove('land'); }, 1600); }, '0px 0px -4% 0px'); });
  var ic = $('[data-icons]');
  if (ic && !calm()) {
    $$('path,circle,rect', ic).forEach(function (p) { p.setAttribute('pathLength', 1); });
    $$('li', ic).forEach(function (l, k) { l.style.setProperty('--k', k); }); ic.classList.add('pre');
    seen(ic, function () {
      ic.classList.remove('pre'); ic.classList.add('draw');
      $$('b[data-n]', ic).forEach(function (b) { var n = +b.dataset.n, a = performance.now(); (function f(t) { var q = Math.min(1, Math.max(0, (t - a) / 1300)); b.textContent = Math.round(n * (1 - Math.pow(1 - q, 3))); if (q < 1) requestAnimationFrame(f); })(a); });
    });
  }
  var pins = $('[data-pins]');
  if (pins) { $$('[data-road]').forEach(function (p) { p.setAttribute('pathLength', 1); }); if (!calm()) { $$('li', pins).forEach(function (l, k) { l.style.setProperty('--k', (k * 7) % 16); }); pins.classList.add('pre'); seen(pins, function () { pins.classList.remove('pre'); pins.classList.add('land'); pins.closest('.where').classList.add('draw'); }); } }

  // packs turn a little toward the pointer
  if (fine && !reduce) $$('[data-tilt]').forEach(function (c) {
    c.parentNode.addEventListener('pointermove', function (e) { if (calm()) return; var r = c.getBoundingClientRect(); c.style.setProperty('--mx', ((e.clientX - r.left) / r.width * 2 - 1).toFixed(3)); c.style.setProperty('--my', Math.max(-1, Math.min(1, (e.clientY - r.top) / r.height * 2 - 1)).toFixed(3)); });
    c.parentNode.addEventListener('pointerleave', function () { c.style.setProperty('--mx', 0); c.style.setProperty('--my', 0); });
  });

  // the house builds itself while scrolling
  var hs = $('[data-house]');
  if (hs) {
    var panes = $$('.pane', hs), from = { harduf: [0, -330, -14], hasade: [-30, 330, 16], vega: [330, 150, 24], ecover: [-340, -30, -22], 'dr-bronner': [-300, 260, -30], 'natures-path': [320, -230, 32], 'less-and-more': [-300, -260, -34] };
    var ord = ['dr-bronner', 'hasade', 'vega', 'ecover', 'harduf', 'less-and-more', 'natures-path'], tick = false;
    var draw = function () {
      tick = false; var still = calm(), r = hs.getBoundingClientRect(), span = r.height - innerHeight, p = still ? 1 : Math.max(0, Math.min(1, (-r.top + innerHeight * .7) / (span * .8 + innerHeight * .7)));
      if (r.bottom < -200 || r.top > innerHeight + 200) return;
      panes.forEach(function (g) {
        var k = ord.indexOf(g.dataset.pane), q = Math.max(0, Math.min(1, (p - k * .085) / .42)), e = 1 - Math.pow(1 - q, 3), f = from[g.dataset.pane], v = 1 - e;
        g.style.transform = q >= 1 ? 'none' : 'translate(' + f[0] * v + 'px,' + f[1] * v + 'px) rotate(' + f[2] * v + 'deg) scale(' + (1 - .35 * v) + ')';
        g.style.opacity = Math.min(1, q * 4);
      });
    };
    var ask = function () { if (!tick) { tick = true; requestAnimationFrame(draw); } };
    addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); new MutationObserver(ask).observe(H, { attributes: true, attributeFilter: ['class'] }); draw(); panes.forEach(function (g) { if (!g.style.transform) g.style.opacity = calm() ? 1 : 0; });
    var links = $$('[data-for]', hs), on = function (b) { hs.classList.toggle('has-on', !!b); panes.forEach(function (g) { g.classList.toggle('on', g.dataset.pane === b); }); links.forEach(function (a) { a.classList.toggle('on', a.dataset.for === b); }); };
    links.forEach(function (a) { ['pointerenter', 'focus'].forEach(function (ev) { a.addEventListener(ev, function () { on(a.dataset.for); }); }); ['pointerleave', 'blur'].forEach(function (ev) { a.addEventListener(ev, function () { on(''); }); }); });
    panes.forEach(function (g) { g.addEventListener('pointerenter', function () { on(g.dataset.pane); }); g.addEventListener('pointerleave', function () { on(''); }); g.addEventListener('click', function () { location.href = '/brands/' + g.dataset.pane + '/'; }); });
  }

  // the pack you press travels to its own page
  D.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-pack-link],a.pcard__link[href^="/products/"]'); if (!a || reduce) return;
    $$('.pdp__img').forEach(function (p) { p.style.viewTransitionName = 'none'; });
    var im = $('img', a); if (im) im.style.viewTransitionName = 'pack';
  });
  addEventListener('pageshow', function (e) { if (e.persisted) $$('a img').forEach(function (m) { m.style.viewTransitionName = ''; }); });

})();
