# ---------- round 2 (22.12.2026). Runs inside upgrade.py ----------
SHOP=[p for p in P.values()]; BYS={p['slug']:p for p in SHOP}
def pcard(p): return f'<li class="pcard"><a class="pcard__link" href="/products/{p["slug"]}/"><span class="pcard__media"><img src="/images/products/{p["img"]}.webp" srcset="/images/products/{p["img"]}.webp 540w, /images/products/{p["img"]}-l.webp 900w" sizes="(max-width:767px) 45vw, 260px" alt="" loading="lazy" decoding="async" width="540" height="720"></span><span class="pcard__brand">{p["bname"]}</span><span class="pcard__name">{p["name"]}</span><span class="pcard__size">{p["size"]}</span></a></li>'
page=lambda u:OUT/u.strip('/')/'index.html'
def shell(url,title,desc,body):
    s=rd(OUT/'where-to-buy/index.html'); a=s.index('<main id="main"'); b=s.index('</main>')+7; s=s[:a]+body+s[b:]
    s=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',s); s=re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*',lambda m:m[1]+desc,s); s=re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*',lambda m:m[1]+title,s)
    s=s.replace('allorganic.co.il/where-to-buy/"',f'allorganic.co.il{url}"'); s=re.sub(r'(<ul>)?<li><a href="'+url+'">',lambda m:m[0].replace('">','" aria-current="page">'),s,count=1); wr(page(url),s)
# --- catalogue: AND between attributes, search, sort, counts, shareable state ---
def cat(s):
    def r(a,b):
        nonlocal s; assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
    r("return keys.every(function (k) { return k === skip || !s[k].length || s[k].some(function (v) { return has(li, k, v); }); }); }",
      "return hay(li) && keys.every(function (k) { return k === skip || !s[k].length || s[k][k === 'attr' ? 'every' : 'some'](function (v) { return has(li, k, v); }); }); }")
    r("function sel() {","""var cq = root.querySelector('[data-cq]'), cs = root.querySelector('[data-csort]'), sug = root.querySelector('[data-sug]'), order = items.slice();
    function norm(t) { return (t || '').toLowerCase().replace(/["'׳״’]/g, '').replace(/[-–,.]/g, ' '); }
    items.forEach(function (li) { li._t = norm(li.textContent + ' ' + (li.dataset.k || '')); });
    boxes.forEach(function (b) { b._l = b.parentNode.querySelector('span').textContent.trim(); });
    var words = [];
    function hay(li) { return words.every(function (w) { return li._t.indexOf(w) > -1; }); }
    function readQ() { words = norm(cq.value).split(/\\s+/).filter(Boolean); }
    cq.value = q.get('q') || ''; if (q.get('sort') === 'az') cs.value = 'az'; if (+q.get('show') > PAGE) limit = Math.min(items.length, +q.get('show')); readQ();
    function sortIt() { var g = items[0] && items[0].parentNode; if (!g) return; items = cs.value === 'az' ? order.slice().sort(function (a, b) { return a.querySelector('.pcard__name').textContent.localeCompare(b.querySelector('.pcard__name').textContent, 'he'); }) : order.slice(); items.forEach(function (li) { g.appendChild(li); }); }
    if (cs.value) sortIt();
    var tq; cq.addEventListener('input', function () { clearTimeout(tq); tq = setTimeout(function () { readQ(); apply(true); }, 150); });
    cs.addEventListener('change', function () { sortIt(); apply(true); });
    function sel() {""")
    r("return match(li, s, b.name) && has(li, b.name, b.value); }).length;","return match(li, s, b.name === 'attr' ? null : b.name) && has(li, b.name, b.value); }).length; var c = b.parentNode.querySelector('.cf-c'); if (!c) { c = document.createElement('small'); c.className = 'cf-c'; (b.closest('.cat-pill') ? b.parentNode.querySelector('span') : b.parentNode).appendChild(c); } c.textContent = n;")
    r("count.textContent = hits.length + ' תוצאות';","count.textContent = hits.length === 1 ? 'תוצאה אחת' : hits.length + ' תוצאות';")
    r("act.innerHTML = ''; act.hidden = !on.length; if (clearBtn) clearBtn.hidden = !on.length;","act.innerHTML = ''; act.hidden = !on.length && !words.length; if (clearBtn) clearBtn.hidden = act.hidden;\n      if (words.length) { var w0 = document.createElement('button'); w0.type = 'button'; w0.className = 'pf-x'; w0.textContent = '«' + cq.value.trim() + '»'; var s0 = document.createElement('span'); s0.className = 'visually-hidden'; s0.textContent = ' (ניקוי החיפוש)'; w0.appendChild(s0); w0.addEventListener('click', function () { cq.value = ''; readQ(); apply(true); cq.focus(); }); act.appendChild(w0); }")
    r("nBadge.hidden = !on.length;","""sug.innerHTML = '';
      if (!hits.length) {
        var opt = on.map(function (b) { b.checked = false; var z = sel(), n = items.filter(function (li) { return match(li, z); }).length; b.checked = true; return { t: b._l, n: n, f: function () { b.checked = false; apply(true); } }; });
        if (words.length) { var keep = words; words = []; opt.push({ t: 'החיפוש «' + cq.value.trim() + '»', n: items.filter(function (li) { return match(li, s); }).length, f: function () { cq.value = ''; readQ(); apply(true); } }); words = keep; }
        opt.filter(function (o) { return o.n; }).forEach(function (o) { var x = document.createElement('button'); x.type = 'button'; x.className = 'b2'; x.textContent = 'בלי ' + o.t + ' (' + o.n + ')'; x.addEventListener('click', function () { o.f(); count.setAttribute('tabindex', '-1'); count.focus(); }); sug.appendChild(x); });
      }
      nBadge.hidden = !on.length;""")
    r("history.replaceState(","if (words.length) u.set('q', cq.value.trim()); if (cs.value) u.set('sort', cs.value); if (limit > PAGE && hits.length > PAGE) u.set('show', limit);\n      history.replaceState(")
    r("boxes.forEach(function (b) { b.checked = false; }); apply(true); }","boxes.forEach(function (b) { b.checked = false; }); cq.value = ''; readQ(); apply(true); }")
    r("x.textContent = b.parentNode.querySelector('span').textContent.trim();","x.textContent = b._l;")
    s,n=re.subn(r'<p class="catalog__count"','<div class="cf-tools"><label class="cf-q">חיפוש בקטלוג<input type="search" data-cq autocomplete="off" placeholder="שם מוצר או מותג"></label><label class="cf-s">סדר<select data-csort><option value="">סדר הקטלוג</option><option value="az">לפי א׳–ב׳</option></select></label></div><p class="catalog__count"',s,count=1); assert n==1
    m=re.search(r'data-empty[^>]*>',s); assert m; k=s.index('</p>',m.end())+4 if '</p>' in s[m.end():m.end()+400] else m.end(); s=s[:k]+'<div class="sug" data-sug></div>'+s[k:]
    s=re.sub(r'(<li class="pcard" data-brand="([^"]*)")',lambda m:m[1]+(f' data-k="{e(AL.get(m[2],""))}"' if AL.get(m[2]) else ''),s)
    return s
# --- brands ---
DUP=re.compile(r'<div class="brand-intro__logo" data-hero><span aria-hidden="true">[^<]*</span></div>')
for sl,n in BR:
    f=page(f'/brands/{sl}/'); s=rd(f); s=DUP.sub('',s)
    s=re.sub(r'/images/hero-cut/([a-z]+-\d+)\.webp',lambda m:f'/images/products/{m[1]}-l.webp' if m[1] in P else m[0],s)
    if 'data-catalog' in s: s=cat(s)
    if sl not in BP:
        a=s.index('<section class="section section--catalog"'); b=s.index('</section>',a)+10; ext=re.search(r'<p class="center flip-link">.*?</p>',s[a:b],re.S)
        others=''.join(f'<li><a href="/brands/{x}/"><img src="/logos/brands/{x}.webp" alt="{y}" width="200" height="200" loading="lazy"></a></li>' for x,y in logos if x in BP and x!=sl)[:99999]
        others=''.join(re.findall(r'<li>.*?</li>',others)[:6])
        s=s[:a]+f'''<section class="home soon" aria-labelledby="soon-h"><div class="w"><div class="soon__box"><h2 id="soon-h">הקטלוג של <bdi>{n}</bdi> עוד בהכנה</h2><p>רוצים לדעת איפה קונים, או למכור את המותג אצלכם? כתבו לנו.</p><p class="soon__b"><a class="b1" href="/contact/?brand={sl}">שאלה על המותג</a><a class="b2" href="/business/?brand={sl}">לקוחות עסקיים</a></p>{ext[0] if ext else ''}</div>
<h2>מותגים שהקטלוג שלהם כבר כאן</h2><ul class="fam__row">{others}</ul></div></section>'''+s[b:]
    else: s=s.replace('</main>',f'<section class="home bwtb"><div class="w bwtb__in"><h2>איפה קונים <bdi>{n}</bdi>?</h2><a class="b1" href="/where-to-buy/">{PIN} לנקודות המכירה</a></div></section></main>',1)
    wr(f,s)
f=page('/products/'); wr(f,cat(rd(f)))
# --- recipes ---
ADD={'quinoa-mushrooms':['harduf-025','harduf-026','harduf-029'],'banana-silan-oat-cake':['harduf-006','harduf-007'],'fried-rice-tofu':['harduf-037']}
PREP={'bobs-beans-caramelized-onion':'משרים את השעועית לילה מראש, ומבשלים אותה עד שהיא רכה.','quinoa-legumes-salad':'משרים את החומוס ואת שעועית האזוקי לילה מראש ומבשלים. גם הקינואה נכנסת לסלט אחרי בישול.','white-bean-cream-soup':'השעועית נכנסת לסיר אחרי השריה של לילה ובישול.','fried-rice-tofu':'מבשלים את האורז מראש, ומשרים את הטופו במרינדה כחצי שעה.','rice-beet-herb-salad':'האורז נכנס לסלט אחרי בישול.','quinoa-mushrooms':'הקינואה מתווספת אחרי בישול, לפי ההוראות שעל האריזה.'}
RP={}; RN={}
for f in sorted((OUT/'recipes').glob('*/index.html')):
    r=f.parent.name; s=rd(f); RN[r]=re.search(r'<h1[^>]*>(.*?)</h1>',s)[1]
    a=s.index('<div class="recipe__prod">'); extra=''.join(pcard(BYS[x]) for x in ADD.get(r,[])); b=s.index('</ul></div>',a); s=s[:b]+extra+s[b:]
    RP[r]=list(dict.fromkeys(re.findall(r'href="/products/([^"/]+)/"',s[a:s.index('</main>')])))
    prep=f'<p class="r-prep"><strong>להכין מראש:</strong> {PREP[r]}</p>' if r in PREP else ''
    s=s.replace('<div class="recipe">',f'''{prep}<div class="r-tools" data-rtools><div class="r-scale" role="group" aria-label="כמות"><span>כמות</span><button type="button" data-x="0.5" aria-pressed="false">חצי</button><button type="button" data-x="1" aria-pressed="true">כמו במתכון</button><button type="button" data-x="2" aria-pressed="false">כפול</button><button type="button" data-x="3" aria-pressed="false">פי 3</button></div><button type="button" class="b2" data-print>הדפסה</button><a class="b2" data-wa href="https://wa.me/" target="_blank" rel="noopener">שיתוף בוואטסאפ<span class="visually-hidden"> (נפתח בחלון חדש)</span></a></div><div class="recipe">''',1)
    wr(f,s)
# --- products ---
def pairs(p):
    n=p['name']; c=p['cat']; sl=p['slug']
    if sl in('harduf-001','harduf-002'): return ['harduf-053','harduf-015','harduf-020']
    if c=='פסטה' and n.startswith('פסטה'): return ['harduf-054','harduf-055','harduf-053']
    if 'קוואקר' in n or n.startswith('גרעיני שיבולת'): return ['harduf-038','vega-007']
    if 'מרשמלו' in n: return ['vego-001','harduf-041','harduf-037']
    return []
for p in SHOP:
    f=page(f'/products/{p["slug"]}/'); s=rd(f); sl=p['slug']
    s=re.sub(r'/contact/\?topic=join&amp;product=',"/business/?product=",s)
    s=re.sub(r'<h2>מתכונים עם המוצר</h2><ul>.*?</ul>','',s,flags=re.S)
    rs=[r for r in RP if sl in RP[r]]; blk=''
    if rs: blk+=f'<section class="home rlinks"><div class="w"><h2>מתכונים עם המוצר</h2><ul>{"".join(f"""<li><a class="b2" href="/recipes/{r}/">{RN[r]}</a></li>""" for r in rs)}</ul></div></section>'
    pr=pairs(p)
    if pr: blk+=f'<section class="home rlinks pairs"><div class="w"><h2>הולך מצוין ביחד</h2><ul class="shelf">{"".join(card(BYS[x]["img"],i) for i,x in enumerate(pr))}</ul></div></section>'
    k=s.find('<section class="home hs-sec more">'); k=k if k>0 else s.index('</main>'); s=s[:k]+blk+s[k:]
    if p['brand'] in('ecover','dr-bronner'): s=s.replace('האריזה על המדף היא המקור המדויק למרכיבים, לאלרגנים ולערכים התזונתיים.','האריזה על המדף היא המקור המדויק למרכיבים, להוראות השימוש ולאזהרות.')
    wr(f,s)
# --- policies: no wording is invented ---
for u in('privacy','terms','cookies'):
    f=page(f'/{u}/'); s=rd(f); s,n=re.subn(r'(<h1 data-hero>[^<]*</h1>)<div>\s*</div>',r'\1<p class="note">הנוסח המאושר של המסמך עוד לא פורסם. לשאלות בנושא אפשר <a href="/contact/">לכתוב לנו</a>.</p>',s); assert n==1,u; wr(f,s)
f=page('/accessibility/'); s=rd(f); a='קרוסלת המותגים מופעלת בכפתורים עם שם, במקשי החצים ובהחלקה, ושם המותג שנבחר מוקרא לקוראי מסך.'; assert a in s
s=s.replace(a,'מדף המוצרים הנע בעמוד הבית נעצר בכפתור, במעבר עכבר ובמעבר מקלדת. כשמופעלת «הפחתת תנועה», כל האפקטים בעמוד הבית כבויים.'); wr(f,s)
f=page('/story/'); s=rd(f); s=s.replace('</main>',f'<section class="home bwtb"><div class="w bwtb__in"><h2>להכיר אותנו מקרוב</h2><a class="b1" href="/brands/">לכל המותגים {ARW}</a><a class="b2" href="/business/">לקוחות עסקיים</a></div></section></main>',1); wr(f,s)
# --- forms ---
HP='<p class="visually-hidden" aria-hidden="true"><label>אל תמלאו שדה זה: <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>'
END='<label class="consent"><input type="checkbox" name="consent" required> <span>אני מסכים/ה שתחזרו אליי בנוגע לפנייה</span></label><p class="f-pol"><a href="/privacy/">מדיניות הפרטיות</a></p><button type="submit" class="b1">שליחת הפנייה</button><div class="f-msg" role="status" aria-live="polite" data-fmsg></div>'
fld=lambda i,l,n,t='text',x='',on='':f'<div class="f" {f"""data-on="{on}" """ if on else ""}><label for="{i}">{l}</label><input id="{i}" name="{n}" type="{t}" {x}></div>'
s=rd(page('/contact/')); a=s.index('<form class="contact-form"'); b=s.index('</script>',a)+9
s=s[:a]+f'''<form class="contact-form ff" data-form="contact" novalidate>{HP}<label for="c-topic">נושא הפנייה</label><select id="c-topic" name="topic"><option value="general">שאלה כללית</option><option value="product">שאלה על מוצר</option><option value="missing">לא מצאתי מוצר בחנות</option><option value="feedback">משוב</option><option value="complaint">תלונה על מוצר</option></select>
{fld('c-product','מוצר','product',on='product missing complaint')}{fld('c-store','שם החנות','store',on='missing')}{fld('c-city','עיר','city',x='autocomplete="address-level2"',on='product missing')}
{fld('c-barcode','ברקוד (לא חובה)','barcode',x='inputmode="numeric" dir="ltr"',on='complaint')}{fld('c-batch','מספר אצווה (לא חובה)','batch',x='dir="ltr"',on='complaint')}{fld('c-exp','תאריך תפוגה (לא חובה)','expiry',on='complaint')}<p class="f-hint" data-on="complaint">שמרו את האריזה עד שנחזור אליכם. המספרים מודפסים עליה.</p>
{fld('c-name','שם מלא','name',x='autocomplete="name" required')}{fld('c-phone','טלפון','phone','tel','autocomplete="tel" inputmode="tel" dir="ltr"')}{fld('c-email','דוא״ל','email','email','autocomplete="email" dir="ltr" required')}
<label for="c-msg">הודעה</label><textarea id="c-msg" name="message" rows="5" required></textarea>{END}</form>'''+s[b:]
a=s.index('<div class="join-box"'); b=s.index('</div>',a)+6; s=s[:a]+'<div class="join-box" id="join"><h2>רוצים למכור את המותגים שלנו?</h2><p>לחנויות, לרשתות ולמטבחים יש עמוד נפרד, עם בקשת מחירון ופתיחת לקוח.</p><p><a class="b1" href="/business/">לעמוד העסקי</a></p></div>'+s[b:]
wr(page('/contact/'),s)
NEED=['פתיחת לקוח','מחירון','שיחה עם נציג','קטלוג מוצרים','חומרי שיווק','דוגמאות מוצר']
shell('/business/','לקוחות עסקיים | אול אורגני','בקשת מחירון, קטלוג ופתיחת לקוח לחנויות, לרשתות ולמטבחים.',f'''<main id="main" tabindex="-1" class="home biz"><section class="w biz__g"><div class="biz__t"><h1>לקוחות עסקיים</h1><p>חנות, רשת, בית קפה או מטבח? כתבו לנו מה אתם צריכים, ונציג יחזור אליכם.</p>
<h2>המותגים שאפשר להזמין</h2><ul class="fam__row">{''.join(f'<li><a href="/brands/{x}/"><img src="/logos/brands/{x}.webp" alt="{y}" width="200" height="200" loading="lazy"></a></li>' for x,y in logos if x in BP)}</ul><p><a class="lk" href="/products/">לכל המוצרים {ARW}</a></p></div>
<form class="contact-form ff" data-form="business" novalidate>{HP}<fieldset class="ck"><legend>מה תרצו לקבל?</legend>{''.join(f'<label><input type="checkbox" name="need" value="{x}"> <span>{x}</span></label>' for x in NEED)}</fieldset>
{fld('b-biz','שם העסק','business',x='autocomplete="organization" required')}<label for="b-type">סוג העסק</label><select id="b-type" name="business_type"><option value="">בחרו</option><option>חנות טבע או בריאות</option><option>סופרמרקט או מכולת</option><option>רשת</option><option>בית קפה, מסעדה או מטבח מוסדי</option><option>חנות אונליין</option><option>אחר</option></select>
{fld('b-city','עיר','city',x='autocomplete="address-level2" required')}{fld('b-n','מספר סניפים (לא חובה)','branches','number','min="1" inputmode="numeric"')}{fld('b-brands','מותגים שמעניינים אתכם (לא חובה)','brands')}
{fld('b-name','איש קשר','name',x='autocomplete="name" required')}{fld('b-phone','טלפון','phone','tel','autocomplete="tel" inputmode="tel" dir="ltr" required')}{fld('b-email','דוא״ל','email','email','autocomplete="email" dir="ltr" required')}
<label for="b-msg">הערות (לא חובה)</label><textarea id="b-msg" name="message" rows="4"></textarea>{END}</form></section></main>''')
wr(OUT/'x/brands.json',json.dumps({a:html.unescape(b) for a,b in BR},ensure_ascii=False))
for n,d in(('config.json','{"formEndpoint":""}'),('campaigns.json','[]')): wr(OUT/'x'/n,rd(HERE/n) if (HERE/n).exists() else d)
si=json.loads(rd(OUT/'search-index.json')); si.append(dict(t='לקוחות עסקיים',s='מחירון, קטלוג ופתיחת לקוח',u='/business/',k='עמוד')); wr(OUT/'search-index.json',json.dumps(si,ensure_ascii=False,separators=(',',':')))
wr(OUT/'sitemap.xml',rd(OUT/'sitemap.xml').replace('</urlset>','<url><loc>https://allorganic.co.il/business/</loc></url></urlset>'))
# --- one spelling for grams; the missing weight of the black lentils is printed on the pack (500) ---
f=page('/products/harduf-020/'); s=rd(f); assert '<dt>גודל</dt>' not in s; wr(f,s.replace('<dl class="facts">','<dl class="facts"><dt>גודל</dt><dd>500 גרם</dd>',1))
for f in list(OUT.rglob('*.html'))+[OUT/'search-index.json',OUT/'x/products.json']:
    if 'admin' in f.parts: continue
    s=rd(f); t=re.sub(r"(\d\s?)גר(?:&#39;|'|׳)(?![א-ת])",r'\1גרם',s).replace('נוצת הדובדבן','ניצת הדובדבן')
    t=re.sub(r'(href="/products/harduf-020/".*?<span class="pcard__name">[^<]*</span>)(?:<span class="pcard__size"></span>)?(?=</a>)',r'\1<span class="pcard__size">500 גרם</span>',t)
    if f.name=='products.json': d=json.loads(t); d['harduf-020'][2]='500 גרם'; t=json.dumps(d,ensure_ascii=False,separators=(',',':'))
    if t!=s: wr(f,t)
