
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
    var li = $$('.recipe__ing .ri'), src = li.map(function (l) { return l.textContent; });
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
