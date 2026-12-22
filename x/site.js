/* אול אורגני: home effects, shelf-to-product transition, where-to-buy. No libraries, no tracking. */
(function () {
  var D = document, H = D.documentElement, $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); };
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, fine = matchMedia('(hover:hover) and (pointer:fine)').matches;
  function calm() { return reduce || H.classList.contains('a11y-pause'); }
  function seen(el, cb, m) { if (!el) return; if (!('IntersectionObserver' in window)) return cb(); var o = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { o.disconnect(); cb(); } }, { rootMargin: m || '0px 0px -18% 0px' }); o.observe(el); }

  // hero: photos open through the house shape
  var hx = $('[data-hx]');
  if (hx) {
    var s = $$('.hs', hx), i = 0, paused = false, btn = $('[data-hx-pause]'), t0;
    var load = function (d) { var t = $('template', d); if (t) d.replaceChildren(t.content.cloneNode(true)); return $('img', d); };
    var next = function () {
      if (paused || calm() || D.hidden || scrollY > innerHeight) return;
      var n = (i + 1) % s.length, im = load(s[n]);
      var go = function () { s.forEach(function (x) { x.classList.remove('is-was', 'enter'); }); s[i].classList.remove('is-on'); s[i].classList.add('is-was'); i = n; s[i].classList.add('is-on', 'enter'); load(s[(i + 1) % s.length]); };
      (im.decode ? im.decode() : Promise.resolve()).then(go, go);
    };
    if (!reduce) addEventListener('load', function () { setTimeout(function () { load(s[1]); }, 1200); t0 = setInterval(next, 4200); });
    btn.addEventListener('click', function () { paused = !paused; btn.setAttribute('aria-pressed', paused); $('.visually-hidden', btn).textContent = paused ? 'המשך החלפת התמונות' : 'עצירת החלפת התמונות'; });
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

  // conveyor: slow, speeds up with the scroll, stops under the pointer or keyboard focus
  var bw = $('[data-belt]');
  if (bw && !reduce) {
    var x = 0, last = 0, hold = false, stop = false, vis = false, sy = scrollY, boost = 0, pb = $('[data-belt-pause]'), w = 0;
    var size = function () { w = bw.firstElementChild.offsetWidth; }; size(); addEventListener('resize', size); addEventListener('load', size);
    if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { vis = e[0].isIntersecting; if (vis) { last = 0; requestAnimationFrame(run); } }).observe(bw.parentNode); else vis = true;
    var run = function (t) {
      if (!vis) return; var dt = last ? Math.min(50, t - last) : 0; last = t; boost += (Math.min(6, Math.abs(scrollY - sy) / 12) - boost) * .08; sy = scrollY;
      if (!hold && !stop && !calm() && w) { x = (x + dt * .034 * (1 + boost)) % w; bw.style.transform = 'translate3d(' + x + 'px,0,0)'; }
      requestAnimationFrame(run);
    };
    bw.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') hold = true; }); bw.addEventListener('pointerleave', function () { hold = false; });
    bw.addEventListener('focusin', function () { hold = true; }); bw.addEventListener('focusout', function () { hold = false; });
    pb.addEventListener('click', function () { stop = !stop; pb.setAttribute('aria-pressed', stop); pb.textContent = stop ? 'המשך התנועה' : 'עצירת התנועה'; });
  }

  // the pack you press travels to its own page
  D.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-pack-link],a.pcard__link[href^="/products/"]'); if (!a || reduce) return;
    $$('.pdp__img').forEach(function (p) { p.style.viewTransitionName = 'none'; });
    var im = $('img', a); if (im) im.style.viewTransitionName = 'pack';
  });
  addEventListener('pageshow', function (e) { if (e.persisted) $$('a img').forEach(function (m) { m.style.viewTransitionName = ''; }); });

  // where to buy
  if ($('.wtbp')) {
    var id = new URLSearchParams(location.search).get('p');
    var get = function (u) { return fetch(u).then(function (r) { return r.json(); }); };
    if (id) get('/x/products.json').then(function (m) {
      var p = m[id]; if (!p) return; var b = $('[data-prod]');
      $('img', b).src = '/images/products/' + p[3] + '.webp'; $('h2', b).textContent = p[0]; $('p', b).textContent = [p[1], p[2]].filter(Boolean).join(', ');
      $('[data-askid]').value = id; $('[data-ask2]').href = '/contact/?ask=' + encodeURIComponent(id); b.hidden = false;
    }).catch(function () {});
    // city search switches itself on when approved branches exist in stores.json: [{name,address,city,products:[slug]}]
    get('/x/stores.json').then(function (all) {
      if (!all.length) return; var box = $('[data-find]'), out = $('[data-find-r]'), st = $('[data-find-s]'); box.hidden = false;
      $('form', box).addEventListener('submit', function (e) {
        e.preventDefault(); var q = $('input', box).value.trim(); out.textContent = ''; if (!q) return;
        var r = all.filter(function (z) { return z.city.indexOf(q) > -1 && (!id || !z.products || z.products.indexOf(id) > -1); });
        st.textContent = r.length ? (r.length === 1 ? 'סניף אחד ב' : r.length + ' סניפים ב') + q : 'לא מצאנו סניף ב' + q + '. נסו עיר סמוכה או כתבו לנו.';
        r.forEach(function (z) { var li = D.createElement('li'), n = D.createElement('strong'), a = D.createElement('a'); n.textContent = z.name; a.textContent = z.address + ', ' + z.city; a.href = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(z.name + ' ' + z.address + ' ' + z.city); a.rel = 'noopener'; a.target = '_blank'; li.append(n, ' ', a); out.append(li); });
      });
    }).catch(function () {});
  }
})();

/* round 2 */
(function () {
  var D = document, $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); };
  var Q = new URLSearchParams(location.search), get = function (u) { return fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }); };

  // campaign banner: x/campaigns.json = [{title,text,link,button,image,alt,start,end}], dates YYYY-MM-DD, the last day included
  var cb = $('[data-campaign]');
  if (cb) get('/x/campaigns.json').then(function (l) {
    var n = new Date(), t = n.getFullYear() + '-' + ('0' + (n.getMonth() + 1)).slice(-2) + '-' + ('0' + n.getDate()).slice(-2), c = l.filter(function (x) { return x.start <= t && t <= x.end; })[0]; if (!c) return;
    var s = D.createElement('section'), b = D.createElement('div'), h = D.createElement('h2'), p = D.createElement('p'), a = D.createElement('a'); s.className = 'w'; var g = D.createElement('div'); g.className = 'camp'; h.textContent = c.title; p.textContent = c.text; a.className = 'b1'; a.href = c.link; a.textContent = c.button; b.append(h, p, a); g.append(b);
    if (c.image) { var i = new Image(); i.src = c.image; i.alt = c.alt || ''; g.append(i); } s.append(g); cb.append(s); cb.hidden = false;
  }).catch(function () {});

  // recipes: amounts, print, share
  var rt = $('[data-rtools]');
  if (rt) {
    var li = $$('.recipe__ing li'), src = li.map(function (l) { return l.textContent; });
    var pl = [['כוסות', 'כוס'], ['כפות', 'כף'], ['כפיות', 'כפית'], ['חבילות', 'חבילה'], ['חופנים', 'חופן'], ['גבעולים', 'גבעול'], ['בצלים קצוצים', 'בצל קצוץ'], ['בצלים גדולים קצוצים', 'בצל גדול קצוץ'], ['בצלים גדולים פרוסים', 'בצל גדול פרוס'], ['בצלים', 'בצל'], ['בצלים ירוקים', 'בצל ירוק'], ['בצלים סגולים קטנים', 'בצל סגול קטן'], ['גזרים קצוצים', 'גזר קצוץ'], ['כרישות קצוצות', 'כרישה קצוצה'], ['פלפלים אדומים', 'פלפל אדום'], ['פלפלים צהובים', 'פלפל צהוב'], ['ביצים', 'ביצה'], ['בננות בשלות', 'בננה בשלה'], ['ראשי סלק בינוניים חתוכים', 'ראש סלק בינוני חתוך'], ['אבוקדו בשלים', 'אבוקדו בשל']];
    var num = function (t) { if (t.indexOf('/') > 0) { var a = t.split('/'); return a[0] / a[1]; } return +t; };
    var show = function (v) { var w = Math.floor(v + .001), f = v - w, m = [[0, ''], [.125, '1/8'], [.1667, '1/6'], [.25, '1/4'], [.333, '1/3'], [.375, '3/8'], [.5, '1/2'], [.667, '2/3'], [.75, '3/4'], [1, '1']], b = m.reduce(function (x, y) { return Math.abs(y[0] - f) < Math.abs(x[0] - f) ? y : x; }); if (Math.abs(b[0] - f) > .03) return String(Math.round(v * 100) / 100); if (b[0] === 1) return String(w + 1); return b[1] ? (w ? w + ' ו-' + b[1] : b[1]) : String(w); };
    var scale = function (t, x) {
      if (x === 1) return t; var m = t.match(/^(\d+(?:\.\d+)?(?:\/\d+)?)(?:-(\d+(?:\.\d+)?))?\s+(.*)$/); if (!m) return t;
      var a = num(m[1]) * x, z = m[2] ? num(m[2]) * x : null, r = m[3], many = (z || a) > 1.01;
      pl.forEach(function (p, i) { var up = i < 6 ? many : (z || a) >= 1.99, to = up ? 0 : 1, w = p[1 - to]; if (r === w || (p[1] !== 'בצל' && r.indexOf(w + ' ') === 0)) r = p[to] + r.slice(w.length); });
      return show(a) + (z ? '-' + show(z) : '') + ' ' + r;
    };
    var srv = $$('.recipe__meta li').filter(function (l) { return /מנות/.test($('strong', l).textContent); })[0], s0 = srv && srv.lastChild.textContent;
    rt.addEventListener('click', function (e) {
      var b = e.target.closest('[data-x]'); if (b) { var x = +b.dataset.x; $$('[data-x]', rt).forEach(function (o) { o.setAttribute('aria-pressed', o === b); }); li.forEach(function (l, i) { l.textContent = scale(src[i], x); }); if (srv) srv.lastChild.textContent = s0.replace(/\d+/, function (n) { return Math.round(n * x * 10) / 10; }); }
      if (e.target.closest('[data-print]')) window.print();
    });
    $('[data-wa]', rt).href = 'https://wa.me/?text=' + encodeURIComponent($('h1').textContent + '\n' + location.origin + location.pathname);
  }

  // forms: contact and business
  var F = $('[data-form]');
  if (/^\/contact\//.test(location.pathname) && (Q.get('topic') === 'join' || location.hash === '#join')) { Q.delete('topic'); location.replace('/business/' + (Q.toString() ? '?' + Q : '')); return; }
  if (!F) return;
  var kind = F.dataset.form, KEY = 'draft-' + kind, el = F.elements, out = $('[data-fmsg]', F), top = el.topic;
  var sync = function () { if (top) $$('[data-on]', F).forEach(function (d) { var on = d.dataset.on.split(' ').indexOf(top.value) > -1; d.hidden = !on; $$('input', d).forEach(function (i) { i.disabled = !on; }); }); };
  var data = function () { var o = { form: kind }; new FormData(F).forEach(function (v, k) { if (k === 'consent' || k === 'bot-field' || !v) return; o[k] = o[k] ? o[k] + ', ' + v : v; }); return o; };
  // what was typed waits in this tab only, so a visit to the policy page does not erase it
  var fresh = Q.toString() !== '';
  try { var dr = JSON.parse(sessionStorage.getItem(KEY) || 'null'); if (dr && (!fresh || dr._q === Q.toString())) Object.keys(dr).forEach(function (k) { if (k === 'need') $$('[name=need]', F).forEach(function (c) { c.checked = dr.need.split(', ').indexOf(c.value) > -1; }); else if (el[k] && el[k].type !== 'checkbox') el[k].value = dr[k]; }); else dr = null; } catch (e) {}
  if (top) { top.addEventListener('change', sync); }
  F.addEventListener('input', function (e) { var d = data(); d._q = Q.toString(); try { sessionStorage.setItem(KEY, JSON.stringify(d)); } catch (x) {} clearErr(e.target); });
  sync();
  var pid = Q.get('ask') || Q.get('product'), bid = Q.get('brand');
  if (!dr && pid) get('/x/products.json').then(function (m) {
    var p = m[pid]; if (!p) return; var t = p[0] + (p[2] ? ', ' + p[2] : '') + ' (' + p[1] + ')';
    if (kind === 'contact') { top.value = 'product'; sync(); el.product.value = t; el.city.value = Q.get('city') || ''; el.message.value = 'איפה אפשר לקנות את המוצר' + (Q.get('city') ? ' ב' + Q.get('city') : '') + '?'; }
    else { el.message.value = 'בקשת מחירון: ' + t; el.brands.value = p[1]; $$('[name=need]', F).forEach(function (c) { if (c.value === 'מחירון') c.checked = true; }); }
  }).catch(function () {});
  if (!dr && bid) get('/x/brands.json').then(function (m) { if (!m[bid]) return; if (kind === 'business') el.brands.value = m[bid]; else el.message.value = 'שאלה על המותג ' + m[bid] + ': '; }).catch(function () {});
  function clearErr(i) { if (!i || !i.id) return; var x = D.getElementById(i.id + '-e'); if (x) { x.remove(); i.removeAttribute('aria-invalid'); i.removeAttribute('aria-describedby'); } }
  var say = function (bad, list) { out.className = 'f-msg' + (bad ? ' bad' : ''); out.textContent = ''; list.forEach(function (t) { var p = D.createElement('p'); p.textContent = t; out.append(p); }); };
  F.addEventListener('submit', function (e) {
    e.preventDefault(); if (el['bot-field'].value) return; out.textContent = ''; out.className = 'f-msg';
    var bad = $$('input,textarea', F).filter(function (i) { clearErr(i); return !i.disabled && !i.checkValidity(); });
    bad.forEach(function (i) { if (!i.id) i.id = 'f-' + i.name; var p = D.createElement('p'); p.className = 'err'; p.id = i.id + '-e'; p.textContent = i.type === 'checkbox' ? 'צריך לסמן כדי שנוכל לחזור אליכם' : i.validity.valueMissing ? 'צריך למלא את השדה' : i.type === 'email' ? 'הכתובת לא תקינה, למשל name@mail.co.il' : 'הערך לא תקין'; i.setAttribute('aria-invalid', 'true'); i.setAttribute('aria-describedby', p.id); (i.closest('label') || i).insertAdjacentElement('afterend', p); });
    if (bad.length) { bad[0].focus(); return; }
    var btn = $('[type=submit]', F), d = data(); btn.disabled = true;
    get('/x/config.json').then(function (c) {
      if (!c.formEndpoint) throw 'off';
      return fetch(c.formEndpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(d) }).then(function (r) { if (!r.ok) throw 0; });
    }).then(function () { try { sessionStorage.removeItem(KEY); } catch (x) {} F.reset(); sync(); say(false, ['הפנייה נשלחה. נחזור אליכם.']); })
      .catch(function (x) { say(true, x === 'off' ? ['הפנייה לא נשלחה: קבלת הפניות באתר עוד לא הופעלה.', 'מה שכתבתם נשאר בטופס.'] : ['הפנייה לא נשלחה. בדקו את החיבור לאינטרנט ונסו שוב.', 'מה שכתבתם נשאר בטופס.']); })
      .then(function () { btn.disabled = false; });
  });
})();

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
