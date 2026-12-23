# ---------- round 4 (23.12.2026): recipe photos, worlds, search, where to buy. Runs last ----------
import hashlib
WN={'food':'מזון ומשקאות','body':'טיפוח הגוף','home':'ניקיון הבית'}
# --- recipe photos: 16:9 as supplied, never cropped on the page. Sources stay in recipes/ beside this script ---
(OUT/'images/recipes').mkdir(exist_ok=True); RW=(480,800,1200,1672)
ALT={'banana-silan-oat-cake':'עוגת בננה וסילאן פרוסה עם שיבולת שועל ואגוזים, ולצידה קוואקר אורגני של הרדוף','bobs-beans-caramelized-onion':'שעועית בובס עם בצל מקורמל, ולצידה שעועית בובס ושמן זית של הרדוף','emmer-spaghetti-caramelized-onion':'ספגטי עם בצל מקורמל וגבינה, ולצידו ספגטי אורגני של הרדוף','fried-rice-tofu':'אורז מוקפץ עם קוביות טופו, נבטים ובוטנים, ולצידו אורז בסמטי מלא של הרדוף','quinoa-legumes-salad':'סלט קינואה עם קטניות, ירקות ואבוקדו, ולצידו קינואה ושעועית אזוקי של הרדוף','quinoa-mushrooms':'קינואה עם פטריות מוקפצות, ולצידה קינואה של הרדוף','rice-beet-herb-salad':'סלט אורז עם סלק ועשבי תיבול, ולצידו שמן זית של הרדוף','white-bean-cream-soup':'מרק קרם שעועית לבנה, ולצידו שעועית לבנה ושמן זית של הרדוף'}
for r in RP:
    im=None
    k=hashlib.md5((HERE/'recipes'/f'{r}.png').read_bytes()).hexdigest()[:6]
    def mk(name,fn):
        global im
        c=cache/f'r4-{k}-{name}'
        if not c.exists(): fn(Image.open(HERE/'recipes'/f'{r}.png').convert('RGB'),c)
        shutil.copy2(c,OUT/'images/recipes'/name)
    for w in RW:
        mk(f'{r}-{w}.avif',lambda i,c,w=w:i.resize((w,round(w*941/1672)),3).save(c,quality=60,speed=5)); mk(f'{r}-{w}.webp',lambda i,c,w=w:i.resize((w,round(w*941/1672)),3).save(c,quality=80,method=5))
    mk(f'{r}-og.jpg',lambda i,c:i.resize((1200,675),3).crop((0,22,1200,652)).save(c,quality=86))
rset=lambda r,x:', '.join(f'/images/recipes/{r}-{w}.{x} {w}w' for w in RW)
def rpic(r,sizes,attrs='loading="lazy"',alt=''): return f'<picture><source type="image/avif" srcset="{rset(r,"avif")}" sizes="{sizes}"><img src="/images/recipes/{r}-800.webp" srcset="{rset(r,"webp")}" sizes="{sizes}" alt="{alt}" width="1672" height="941" decoding="async" {attrs}></picture>'
RB={r:list(dict.fromkeys(BYS[k]['bname'] for k in RP[r])) for r in RP}
def rcard(r,c,b,x):
    n=len(RP[r]); return f'<li class="rc rc4" data-cat="{c}" data-brands="{b}" data-prods="{" ".join(RP[r])}"><a class="rc__a" href="/recipes/{r}/">{rpic(r,"(max-width:767px) 92vw, (max-width:1199px) 46vw, 420px")}<span class="rc__in"><span class="rc__b">{", ".join(RB[r])}</span><span class="rc__t">{x["name"]}</span><span class="rc__d">{x["desc"]}</span><span class="rc__f"><i>{c}</i><i>{"מוצר אחד שלנו" if n==1 else f"{n} מוצרים שלנו"}</i></span><span class="go">למתכון</span></span></a></li>'
CARD={x[0]:rcard(*x) for x in L}
OLD=re.compile(r'<li class="rc" data-cat="[^"]*" data-brands="[^"]*"><a class="rc__a" href="/recipes/([^"/]+)/">.*?</ul></li>',re.S)
for sl in BP:
    s=rd(page(f'/brands/{sl}/')); wr(page(f'/brands/{sl}/'),OLD.sub(lambda m:CARD[m[1]],s))
s=rd(page('/recipes/')); s,n=OLD.subn(lambda m:CARD[m[1]],s); assert n==8,n
s=re.sub(r'<span class="ft__p".*?</span></a>',lambda m:f'<span class="ft__p">{rpic(fr,"(max-width:767px) 92vw, 640px","""fetchpriority="high" """,ALT[fr])}</span></a>',s,count=1,flags=re.S)
used=sorted({k for v in RP.values() for k in v},key=lambda k:BYS[k]['name'])
s=s.replace('<div class="rbar">','<div class="rbar">',1).replace('<ul class="rgrid" data-rgrid>',f'<div class="rprod"><label for="rp">יש לכם מוצר בבית? בחרו אותו</label><select id="rp" data-rp><option value="">כל המוצרים</option>{"".join(f"""<option value="{k}">{BYS[k]["name"]}</option>""" for k in used)}</select></div><ul class="rgrid" data-rgrid>',1)
def js(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
js("var b = new URLSearchParams(location.search).get('brand') || '', c = '';","var q0 = new URLSearchParams(location.search), b = q0.get('brand') || '', c = q0.get('type') || '', pr = q0.get('product') || '', rp = root.querySelector('[data-rp]'); rp.value = pr; if (rp.value !== pr) { pr = ''; rp.value = ''; }")
js("(!c || li.dataset.cat === c);","(!c || li.dataset.cat === c) && (!pr || (' ' + li.dataset.prods + ' ').indexOf(' ' + pr + ' ') > -1);")
js("if (b) q.set('brand', b);","if (b) q.set('brand', b); if (c) q.set('type', c); if (pr) q.set('product', pr);")
js("function () { b = ''; c = ''; run(); }","function () { b = ''; c = ''; pr = ''; rp.value = ''; run(); }")
js("      run();\n    })();","      rp.addEventListener('change', function () { pr = rp.value; run(); });\n      run();\n    })();")
wr(page('/recipes/'),s); preload('/recipes/',rset(fr,'avif'),'(max-width:767px) 92vw, 640px','image/avif')
# --- recipe page ---
CATR={x[0]:x[1] for x in L}
for r,c,b,x in L:
    f=page(f'/recipes/{r}/'); s=rd(f)
    lead=re.search(r'<p class="lead-sub recipe__lead">(.*?)</p>',s); s=s.replace(lead[0],'',1)
    m=re.search(r'<header class="ih.*?</header>',s,re.S)
    s=s.replace(m[0],f'<header class="rh"><div class="wi rh__g"><div class="rh__t">{crumbs(("מתכונים","/recipes/"),(x["name"],""))}<h1>{x["name"]}</h1><p class="lead">{lead[1]}</p><p class="rh__m"><a href="/recipes/?type={c}">{c}</a></p><p class="rh__c"><a class="b1" href="#ing">למצרכים</a><a class="b2" href="#steps">לאופן ההכנה</a></p></div><div class="rh__p">{rpic(r,"(max-width:1023px) 100vw, 62vw","""fetchpriority="high" """,ALT[r])}</div></div></header>',1)
    def ing(m): return f'<div class="recipe__ing" id="ing" data-ing><h2>חומרי גלם</h2><p class="r-hint">סמנו מה כבר הכנסתם</p><ul class="r-ing">'+''.join(f'<li><label><input type="checkbox"><span class="ri">{y}</span></label></li>' for y in re.findall(r'<li>(.*?)</li>',m[1],re.S))+'</ul></div>'
    s,n=re.subn(r'<div class="recipe__ing"[^>]*><h2>[^<]*</h2><ul class="check-list">(.*?)</ul></div>',ing,s,count=1,flags=re.S); assert n==1,r
    s,n=re.subn(r'<div class="recipe__steps"[^>]*>','<div class="recipe__steps" id="steps">',s,count=1); assert n==1
    a=s.index('<div class="recipe__prod">'); z=s.index('</ul></div>',a)+11; blk=s[a:z].replace('class="recipe__prod"','class="recipe__prod" id="prod"')
    blk=re.sub(r'(<a class="pcard__link" href="/products/([^"/]+)/">.*?)</a></li>',lambda q:f'{q[1]}<span class="go">לפרטי המוצר</span></a><a class="lk r-wtb" href="/where-to-buy/?p={q[2]}">{PIN} איפה קונים<span class="visually-hidden"> {BYS[q[2]]["name"]}</span></a></li>',blk,flags=re.S)
    s=s[:a]+blk+s[z:]
    rel=sorted((y for y in L if y[0]!=r),key=lambda y:-(2*len(set(RP[r])&set(RP[y[0]]))+(3 if y[1]==c else 0)))[:3]
    s,n=re.subn(r'<p class="center"><a class="more-link" href="/recipes/">.*?</p>','',s,flags=re.S); assert n==1
    s=s.replace('</main>',f'<section class="home rrel" aria-labelledby="rrel-h"><div class="wi"><div class="hd"><h2 id="rrel-h">עוד מתכונים</h2><a class="lk" href="/recipes/">לכל המתכונים {ARW}</a></div><ul class="rgrid">{"".join(CARD[y[0]] for y in rel)}</ul></div></section></main>',1)
    s=s.replace('https://allorganic.co.il/og/home.jpg',f'https://allorganic.co.il/images/recipes/{r}-og.jpg')
    s,n=re.subn(r'("@type":"Recipe",)',rf'\1"image":["https://allorganic.co.il/images/recipes/{r}-1672.webp"],',s); assert n==1
    wr(f,s); preload(f'/recipes/{r}/',rset(r,'avif'),'(max-width:1023px) 100vw, 62vw','image/avif')
# --- worlds in the catalogue, button text ---
wc=Counter(WORLD(p) for p in SHOP)
WP={'food':('harduf-033','vega-012','hasade-046'),'body':('drb-012','drb-019'),'home':('ecover-007','ecover-012')}
s=rd(page('/products/'))
s=re.sub(r'<li class="pcard" data-brand="([^"]*)"',lambda m:f'{m[0]} data-world="{WORLD(dict(brand=m[1]))}"',s)
js('const keys = ["attr","brand","cat"];','const keys = ["world","attr","brand","cat"];')
a=s.index('<div class="catalog__body">'); s=s[:a]+f'<fieldset class="wd"><legend class="visually-hidden">עולם מוצרים</legend>{"".join(f"""<label class="wd__o"><input type="checkbox" name="world" value="{w}"><span>{t}</span></label>""" for w,t in WN.items())}</fieldset>'+s[a:]
s=s.replace('placeholder="חיפוש מוצר או מותג"','placeholder="חיפוש מוצר או מותג" data-sug-to="page"'); assert 'data-sug-to' in s
wr(page('/products/'),s)
for u in ['/products/']+[f'/brands/{x}/' for x in BP]: s=rd(page(u)); wr(page(u),s.replace('<span class="go">לצפייה במוצר</span>','<span class="go">לפרטי המוצר</span>'))
# --- brand pages: menu of the page itself ---
for sl,n in BR:
    if sl not in BP: continue
    f=page(f'/brands/{sl}/'); s=rd(f); it=[]
    for pat,i,t in (('<section class="wi bs">','about','הסיפור'),('<section class="wi bc3"','cats','קטגוריות'),('<section class="section section--catalog"','items','מוצרים'),('<section class="br3"','rec','מתכונים'),('<section class="bw">','buy','איפה קונים')):
        if pat in s: s=s.replace(pat,pat.replace('<section',f'<section id="{i}"',1),1); it.append((i,t))
    k=s.index('</section>',s.index('<section class="bh"'))+10
    s=s[:k]+f'<nav class="bn" aria-label="בעמוד הזה"><ul class="wi">{"".join(f"""<li><a href="#{i}">{t}</a></li>""" for i,t in it)}</ul></nav>'+s[k:]; wr(f,s)
# --- home ---
s=rd(OUT/'index.html')
def h(a,b,fl=re.S):
    global s; s,n=re.subn(a,lambda m:b,s,count=1,flags=fl); assert n==1,a[:60]
h(r'<div class="hx__cta">.*?</div>',f'<form class="hx__q" action="/products/" role="search"><label class="visually-hidden" for="hq">חיפוש מוצר</label><input id="hq" name="q" type="search" autocomplete="off" placeholder="איזה מוצר אתם מחפשים?" data-sug-to="page"><button class="b1">חיפוש</button></form><div class="hx__cta"><a class="b2" href="/where-to-buy/">{PIN} איפה קונים?</a><a class="lk" href="/products/">לכל המוצרים {ARW}</a></div>')
h(r'<ul class="house__list">.*?</ul>',f'<ul class="house__list">{"".join(f"""<li><a href="/brands/{b}/" data-for="{b}"><img src="/logos/brands/{b}.webp" alt="{names[b]}" width="200" height="200" loading="lazy"></a></li>""" for b,_,_ in PANE)}</ul><p class="house__all"><a class="b1" href="/brands/">לכל המותגים {ARW}</a></p>')
h(r'<section class="fam".*?</section>','')
worlds=f'<section class="w wl" aria-labelledby="wl-h"><h2 id="wl-h">שלושה עולמות</h2><ul>{"".join(f"""<li><a class="wl__{w}" href="/products/?world={w}"><span class="wl__t"><strong>{t}</strong><small>{wc[w]} מוצרים</small></span><span class="wl__p" aria-hidden="true">{"".join(pack(x) for x in WP[w])}</span></a></li>""" for w,t in WN.items())}</ul></section>'
s=s.replace('<section class="house"',worlds+'<section class="house"',1)
for a in ('toiletries','eco-cleaning'): h(rf'<li><a href="/products/\?attr={a}">(?:(?!</li>).)*</li>','')
h(r'<section class="belt".*?</section>',f'<section class="belt" aria-labelledby="be-h"><div class="w hd"><h2 id="be-h">מומלצים מהמדף</h2><div class="belt__n"><button type="button" data-belt-go="-1" aria-label="המוצרים הקודמים">{ARW.replace("M15 5l-7 7 7 7","M9 5l7 7-7 7")}</button><button type="button" data-belt-go="1" aria-label="המוצרים הבאים">{ARW}</button></div></div><div class="belt__win" data-belt tabindex="0" role="region" aria-labelledby="be-h">{belt(0)}</div></section>')
h(r'<ul class="kit__row">.*?</ul></div></section>',f'<ul class="rgrid kit4">{"".join(CARD[R[j]["url"].split("/")[2]] for j in (0,3,2))}</ul></div></section>')
wr(OUT/'index.html',s)
# --- where to buy: product and town on one form ---
s=rd(page('/where-to-buy/')); a=s.index('<section class="w wtbp__prod"'); z=s.index('<section class="w" aria-labelledby="wl-h">')
s=s[:a]+f'''<section class="w wf" aria-labelledby="wf-h"><h2 id="wf-h">חפשו לפי מוצר ועיר</h2><form data-wf novalidate><div class="wf__f"><label for="wq">מוצר</label><input id="wq" type="search" autocomplete="off" placeholder="למשל: אורז בסמטי" data-sug-to="pick"></div><div class="wf__f"><label for="wc">עיר</label><input id="wc" type="text" autocomplete="address-level2" placeholder="למשל: חיפה"></div><button class="b1">חיפוש</button></form>
<div class="wf__p" data-prod hidden><img alt="" width="540" height="720"><div><h3 id="wp-h"></h3><p></p></div><button type="button" class="b2" data-wclear>החלפת מוצר</button></div>
<div class="wf__r" data-wr hidden><p role="status" data-find-s></p><ul data-find-r></ul><a class="b1" href="/contact/" data-wask>שאלו אותנו על המוצר</a></div></section>
'''+s[z:]
s=s.replace('<h2 id="wl-h">רשתות וחנויות</h2>','<h2 id="wl-h">רשתות וחנויות שעובדות איתנו</h2>',1); wr(page('/where-to-buy/'),s)
ATT={k:TAG[k] for k in TAG}
wr(OUT/'x/facets.json',json.dumps(dict(brands={a:html.unescape(b) for a,b in BR if a in BP},cats=sorted({p['cat'] for p in SHOP}),alias={a:AL[a] for a in AL if a in BP}),ensure_ascii=False,separators=(',',':')))
f=page('/accessibility/'); s=rd(f); a='מדף המוצרים הנע בעמוד הבית נעצר בכפתור, במעבר עכבר ובמעבר מקלדת.'; assert a in s; wr(f,s.replace(a,'התמונות ומדף המוצרים בעמוד הבית זזים רק בלחיצה על הכפתורים או בגלילה.'))
# --- product pages: the recipes appear with their photos ---
for k in {x for v in RP.values() for x in v}:
    f=page(f'/products/{k}/'); s=rd(f); rs=[r for r in RP if k in RP[r]][:3]
    s,n=re.subn(r'(<h2>מתכונים עם המוצר</h2>)<ul>.*?</ul>',lambda m:m[1]+f'<ul class="rgrid">{"".join(CARD[r] for r in rs)}</ul>',s,count=1,flags=re.S); assert n==1,k; wr(f,s)
# --- product codes: found by the catalogue search as well ---
for u in ['/products/']+[f"/brands/{b['brand']}/" for b in EXTRA]:
    s=rd(page(u))
    for k,c in BAR.items(): s,n=re.subn(rf'( data-k="[^"]*)("(?:(?!<li ).)*?href="/products/{k}/")',rf'\1 {c}\2',s,count=1); assert n==1,(u,k)
    wr(page(u),s)
