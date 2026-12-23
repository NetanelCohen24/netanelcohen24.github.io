
/* round 4: suggestions while typing, shelf buttons, cooking checklist, where to buy */
(function () {
  var D = document, $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); };
  var cacheP = {}, get = function (u) { return cacheP[u] || (cacheP[u] = fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); })); };
  var norm = function (t) { return (t || '').toLowerCase().replace(/["'׳״’]/g, '').replace(/[-–,.]/g, ' '); };

  // combobox: products, brands and categories. A 13-digit product code works once codes are in products.json (fifth value)
  $$('[data-sug-to]').forEach(function (inp, no) {
    var pick = inp.dataset.sugTo === 'pick', box = D.createElement('ul'), cur = -1, opts = [], idx; box.className = 'sg'; box.id = 'sg-' + no; box.setAttribute('role', 'listbox'); box.setAttribute('aria-label', 'הצעות'); box.hidden = true;
    var wrap = D.createElement('div'); wrap.className = 'sg-w'; inp.parentNode.insertBefore(wrap, inp); wrap.append(inp, box);
    inp.setAttribute('role', 'combobox'); inp.setAttribute('aria-autocomplete', 'list'); inp.setAttribute('aria-expanded', 'false'); inp.setAttribute('aria-controls', box.id);
    var load = function () { return idx ? Promise.resolve(idx) : Promise.all([get('/x/products.json'), get('/x/facets.json')]).then(function (a) {
      idx = []; var f = a[1]; if (!pick) { Object.keys(f.brands).forEach(function (b) { idx.push({ t: f.brands[b], s: 'מותג', k: norm(f.brands[b] + ' ' + (f.alias[b] || '')), u: '/brands/' + b + '/' }); }); f.cats.forEach(function (c) { idx.push({ t: c, s: 'קטגוריה', k: norm(c), u: '/products/?cat=' + encodeURIComponent(c) }); }); }
      var al = {}; Object.keys(f.brands).forEach(function (b) { al[f.brands[b]] = f.alias[b] || ''; });
      Object.keys(a[0]).forEach(function (id) { var p = a[0][id]; idx.push({ id: id, t: p[0], s: [p[1], p[2]].filter(Boolean).join(', '), k: norm(p[0] + ' ' + p[1] + ' ' + (al[p[1]] || '') + ' ' + (p[4] || '')), i: p[3], u: '/products/' + id + '/' }); }); return idx; }); };
    var close = function () { box.hidden = true; cur = -1; inp.setAttribute('aria-expanded', 'false'); inp.removeAttribute('aria-activedescendant'); };
    var mark = function (n) { cur = n; opts.forEach(function (o, i) { o.el.setAttribute('aria-selected', String(i === n)); }); if (n < 0) return inp.removeAttribute('aria-activedescendant'); inp.setAttribute('aria-activedescendant', opts[n].el.id); opts[n].el.scrollIntoView({ block: 'nearest' }); };
    var go = function (o) { close(); if (pick) inp.dispatchEvent(new CustomEvent('pick', { detail: o.id })); else location.href = o.u; };
    var run = function () { var w = norm(inp.value).split(/\s+/).filter(Boolean); if (!w.length || w.join('').length < 2) return close(); load().then(function (all) {
      if (D.activeElement !== inp) return; var hit = all.filter(function (o) { return w.every(function (x) { return o.k.indexOf(x) > -1; }); }); hit.sort(function (a, b) { return (b.k.indexOf(w[0]) === 0) - (a.k.indexOf(w[0]) === 0) || !!a.id - !!b.id; });
      box.textContent = ''; opts = hit.slice(0, 7); if (!opts.length) return close();
      opts.forEach(function (o, i) { var li = D.createElement('li'), t = D.createElement('span'), s = D.createElement('small'); li.id = box.id + '-' + i; li.setAttribute('role', 'option'); li.setAttribute('aria-selected', 'false'); if (o.i) { var m = new Image(27, 36); m.src = '/images/products/' + o.i + '.webp'; m.alt = ''; li.append(m); } t.textContent = o.t; s.textContent = o.s; li.append(t, s); li.addEventListener('mousedown', function (e) { e.preventDefault(); go(o); }); o.el = li; box.append(li); });
      cur = -1; inp.removeAttribute('aria-activedescendant'); box.hidden = false; inp.setAttribute('aria-expanded', 'true'); }).catch(close); };
    inp.addEventListener('input', run); inp.addEventListener('focus', function () { load().catch(function () {}); }); inp.addEventListener('blur', close);
    inp.addEventListener('keydown', function (e) {
      if (box.hidden) return; if (e.key === 'ArrowDown') { e.preventDefault(); mark((cur + 1) % opts.length); } else if (e.key === 'ArrowUp') { e.preventDefault(); mark(cur <= 0 ? opts.length - 1 : cur - 1); }
      else if (e.key === 'Enter') { if (cur > -1) { e.preventDefault(); go(opts[cur]); } else close(); } else if (e.key === 'Escape') { e.preventDefault(); close(); }
    });
  });

  // shelf: moves only when asked
  var bw = $('[data-belt]');
  if (bw) { var bs = $$('[data-belt-go]'), lim = function () { var m = bw.scrollWidth - bw.clientWidth, x = Math.abs(bw.scrollLeft); bs[0].disabled = x < 4; bs[1].disabled = x > m - 4; }; bs.forEach(function (b) { b.addEventListener('click', function () { bw.scrollBy({ left: -b.dataset.beltGo * bw.clientWidth * .8, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }); }); bw.addEventListener('scroll', lim, { passive: true }); addEventListener('load', lim); lim(); }

  // recipe: what was ticked stays while this tab is open
  var ig = $('[data-ing]');
  if (ig) { var K = 'ing' + location.pathname, cb = $$('input', ig); try { (JSON.parse(sessionStorage.getItem(K)) || []).forEach(function (i) { if (cb[i]) cb[i].checked = true; }); } catch (e) {} ig.addEventListener('change', function () { try { sessionStorage.setItem(K, JSON.stringify(cb.map(function (c, i) { return c.checked ? i : -1; }).filter(function (i) { return i > -1; }))); } catch (e) {} }); }

  // where to buy. stores.json: [{name,address,city,phone,products:[slug],updated:"YYYY-MM-DD",source:"sales"|"store"}], approved rows only
  var wf = $('[data-wf]'); if (!wf) return;
  var q = new URLSearchParams(location.search), id = null, P = null, wq = $('#wq'), wc = $('#wc'), card = $('[data-prod]'), res = $('[data-wr]'), st = $('[data-find-s]'), out = $('[data-find-r]'), ask = $('[data-wask]');
  var url = function () { var u = new URLSearchParams(); if (id) u.set('p', id); if (wc.value.trim()) u.set('city', wc.value.trim()); history.replaceState(null, '', location.pathname + (u.toString() ? '?' + u : '')); };
  var set = function (n, keep) { return get('/x/products.json').then(function (m) { P = m[n]; if (!P) { id = null; card.hidden = true; wq.closest('.wf__f').hidden = false; return; } id = n; $('img', card).src = '/images/products/' + P[3] + '.webp'; $('h3', card).textContent = P[0]; $('p', card).textContent = [P[1], P[2]].filter(Boolean).join(', '); card.hidden = false; wq.value = ''; wq.closest('.wf__f').hidden = true; res.hidden = true; url(); if (!keep) wc.focus(); }); };
  wq.addEventListener('pick', function (e) { set(e.detail); });
  $('[data-wclear]').addEventListener('click', function () { id = null; P = null; card.hidden = true; res.hidden = true; wq.closest('.wf__f').hidden = false; url(); wq.focus(); });
  var find = function () {
    var c = wc.value.trim(); out.textContent = ''; res.hidden = false; ask.hidden = false; ask.href = '/contact/?' + new URLSearchParams(Object.assign(id ? { ask: id } : {}, c ? { city: c } : {})); ask.textContent = id ? 'שאלו אותנו על המוצר' : 'כתבו לנו';
    if (!id) { ask.hidden = true; st.textContent = wq.value.trim() ? 'בחרו מוצר מתוך ההצעות שמופיעות בזמן ההקלדה.' : 'כתבו שם של מוצר ובחרו אותו מהרשימה.'; wq.focus(); return; }
    if (!c) { ask.hidden = true; st.textContent = 'כתבו את שם העיר.'; wc.focus(); return; }
    url();
    get('/x/stores.json').catch(function () { return []; }).then(function (all) {
      if (!all.length) { st.textContent = 'עדיין אין באתר רשימת סניפים לפי מוצר. שלחו לנו את השאלה, והמוצר והעיר כבר ימולאו בטופס.'; return; }
      var r = all.filter(function (z) { return norm(z.city).indexOf(norm(c)) > -1 && (z.products || []).indexOf(id) > -1; });
      if (!r.length) { st.textContent = 'לא מצאנו נקודת מכירה למוצר הזה ב' + c + '. נסו עיר סמוכה, או שאלו אותנו.'; return; }
      st.textContent = (r.length === 1 ? 'נקודת מכירה אחת ב' : r.length + ' נקודות מכירה ב') + c;
      r.forEach(function (z) {
        var li = D.createElement('li'), n = D.createElement('strong'), a = D.createElement('span'), m = D.createElement('p'), g = D.createElement('a'); n.textContent = z.name; a.textContent = z.address + ', ' + z.city; li.append(n, a);
        if (z.phone) { var t = D.createElement('a'); t.href = 'tel:' + z.phone.replace(/[^\d+*]/g, ''); t.dir = 'ltr'; t.textContent = z.phone; li.append(t); }
        g.className = 'b2'; g.href = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(z.name + ' ' + z.address + ' ' + z.city); g.target = '_blank'; g.rel = 'noopener'; g.textContent = 'ניווט'; li.append(g);
        m.textContent = (z.source === 'sales' ? 'נקודת מכירה ששיווקה את המוצר לאחרונה — מומלץ לוודא זמינות מול החנות.' : 'מומלץ לוודא זמינות מול החנות.') + (z.updated ? ' עודכן ב-' + z.updated.split('-').reverse().map(Number).join('.') + '.' : ''); li.append(m); out.append(li);
      });
    });
  };
  wf.addEventListener('submit', function (e) { e.preventDefault(); find(); });
  wc.value = q.get('city') || ''; if (q.get('p')) set(q.get('p'), true).then(function () { if (id && wc.value) find(); }).catch(function () {});
})();
