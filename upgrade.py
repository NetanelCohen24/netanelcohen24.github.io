#!/usr/bin/env python3
"""Turns the built site (BASE) into the redesigned site (OUT). Safe to run again after every `astro build`.
usage: upgrade.py BASE OUT PRODUCT_IMAGES"""
import re,json,sys,os,shutil,glob,html,time
from pathlib import Path
from PIL import Image
BASE,OUT,PIMG=map(Path,sys.argv[1:4]); HERE=Path(__file__).parent
V=str(int(time.time()))
rd=lambda p:Path(p).read_text('utf8')
def wr(p,s): Path(p).parent.mkdir(parents=True,exist_ok=True); Path(p).write_text(s,'utf8')
for x in OUT.iterdir():
    if x.name=='.git' or x.name=='x': continue
    shutil.rmtree(x) if x.is_dir() else x.unlink()
for x in BASE.iterdir():
    if x.name=='.git': continue
    (shutil.copytree if x.is_dir() else shutil.copy2)(x,OUT/x.name)
e=html.escape
for x in (HERE/'logos4').glob('*.webp'): shutil.copy2(x,BASE/'logos/brands'/x.name); shutil.copy2(x,OUT/'logos/brands'/x.name)
# ---------- data ----------
P={}
for m in re.finditer(r'<li class="pcard" data-brand="([^"]*)" data-cat="([^"]*)" data-attr(?:="([^"]*)")?[^>]*>.*?href="/products/([^/]+)/".*?products/([^"]+)\.webp.*?pcard__brand">(.*?)</span>.*?pcard__name">(.*?)</span>(?:<span class="pcard__size">(.*?)</span>)?',rd(BASE/'products/index.html')):
    b,c,a,sl,im,bn,n,z=m.groups(); P[im]=dict(slug=sl,brand=b,bname=bn,name=n,size=z or '',cat=html.unescape(c),attr=(a or '').split(),img=im)
EXTRA=json.loads(rd(HERE/'extra.json')); BAR={p['slug']:p['barcode'] for b in EXTRA for p in b['items']}
assert len(P)==237+len(BAR),len(P)
WORLD=lambda p:'body' if p['brand']=='dr-bronner' else 'home' if p['brand']=='ecover' else 'food'
cnt=lambda a:sum(a in p['attr'] for p in P.values())
R=[dict(url=u,img=i,name=n,desc=d) for u,i,n,d in re.findall(r'<li class="pcard" data-cat="[^"]*" data-brands="[^"]*"[^>]*>.*?href="(/recipes/[^"]+)".*?products/([^"]+)\.webp.*?pcard__name">(.*?)</span><span class="pcard__size">(.*?)</span>',rd(BASE/'recipes/index.html'))]
for r in R:
    t=rd(BASE/r['url'].strip('/')/'index.html'); t=t[t.index('<main'):t.index('</main>')]; sl={p['slug']:i for i,p in P.items()}
    k=[sl[x] for x in dict.fromkeys(re.findall(r'href="/products/([^"/]+)/"',t)) if x in sl]; r['packs']=([r['img']]+[x for x in k if x!=r['img']])[:3]
BR=re.findall(r'<li><a href="/brands/([^/]+)/">(.*?)</a></li>',re.search(r'<ul class="sub".*?</ul>',rd(BASE/'index.html'),re.S)[0])
# ---------- images ----------
missing=[]
for im in P:
    f=PIMG/(im+'.webp')
    if f.exists():
        shutil.copy2(f,OUT/'images/products'/f.name); shutil.copy2(PIMG/(im+'-l.webp'),OUT/'images/products'/(im+'-l.webp'))
    else: missing.append(im)
print('products without a new picture:',len(missing),missing[:5])
cache=HERE/'cache'; cache.mkdir(exist_ok=True); (OUT/'images/h').mkdir(exist_ok=True)
def photo(src,name,widths):
    for w in widths:
        for ext,kw in(('avif',dict(quality=58,speed=5)),('webp',dict(quality=80,method=5))):
            c=cache/f'{name}-{w}.{ext}'
            if not c.exists():
                i=Image.open(BASE/'images'/src).convert('RGB'); i.resize((w,round(i.height*w/i.width)),3).save(c,**kw)
            shutil.copy2(c,OUT/'images/h'/c.name)
HERO=['harduf-1','hasade-2','vega-2','dr-bronner-3','ecover-1','natures-path-1','less-and-more-3','harduf-3']
for h in HERO: photo(f'photos/{h}.webp',h,(700,1100,1500))
def pic(n,ws,sizes,attrs='loading="lazy"',alt=''):
    ss=lambda x:', '.join(f'/images/h/{n}-{w}.{x} {w}w' for w in ws)
    return f'<picture><source type="image/avif" srcset="{ss("avif")}" sizes="{sizes}"><img src="/images/h/{n}-{ws[1]}.webp" srcset="{ss("webp")}" sizes="{sizes}" alt="{alt}" width="1500" height="1125" decoding="async" {attrs}></picture>'
# ---------- pieces ----------
ARW='<svg class="ar" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
PIN='<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M12 21.5s7-6.6 7-12a7 7 0 0 0-14 0c0 5.400 7 12 7 12z"/><circle cx="12" cy="9.500" r="2.500"/></svg>'
def pack(im,cls='',lazy=True):
    return f'<img class="{cls}" src="/images/products/{im}.webp" srcset="/images/products/{im}.webp 540w, /images/products/{im}-l.webp 900w" sizes="(max-width:767px) 45vw, 300px" alt="" width="540" height="720" decoding="async" {"loading=lazy" if lazy else ""}>'
def card(im,i,extra=''):
    p=P[im]; return f'''<li class="sh-card" style="--i:{i}"><a href="/products/{p['slug']}/" data-pack-link><span class="sh-card__stage tone-{'ab'[i%2]}" data-tilt>{pack(im,'pack')}</span><span class="sh-card__brand"><bdi>{p['bname']}</bdi></span><span class="sh-card__name">{p['name']}</span></a></li>'''
base=rd(BASE/'index.html')
icons=dict(re.findall(r'<li><a href="/products/\?attr=([^"]+)">(<svg.*?</svg>)',re.search(r'<ul class="cat-tiles".*?</ul>',base,re.S)[0]))
labels=dict(re.findall(r'attr=([^"]+)"><svg.*?</svg><span>(.*?)</span>',re.search(r'<ul class="cat-tiles".*?</ul>',base,re.S)[0]))
cust=[]
for s,a,w,h in re.findall(r'<li><img src="(/logos/customers/[^"]+)" alt="([^"]+)" width="(\d+)" height="(\d+)"',base): cust.append((s,a.replace('נוצת הדובדבן','ניצת הדובדבן'),w,h))
assert len(cust)==16,len(cust)
# the house from the company mark, one pane for each of seven brands
PANE=[('harduf','531,203 616,350 575,406 502,406 459,331',dict(x=446,y=192,w=300)),
('hasade','503,414 574,414 616,557 500,557 468,452',dict(x=415,y=405,w=232)),
('vega','623,355 700,373 700,557 625,557 582,411',dict(x=530,y=355,w=275)),
('ecover','452,336 497,409 462,446 361,477 361,372',dict(x=345,y=330,w=200)),
('dr-bronner','461,456 492,557 361,557 361,486',dict(x=290,y=440,w=215)),
('natures-path','540,200 753,365 700,365 625,346',dict(x=525,y=195,w=236)),
('less-and-more','523,200 308,365 360,365 452,327',dict(x=300,y=195,w=236))]
PPH=dict(zip(['harduf','hasade','vega','ecover','dr-bronner','natures-path','less-and-more'],['harduf-3','hasade-2','vega-2','ecover-1','dr-bronner-3','natures-path-1','less-and-more-3']))
names=dict(BR); defs=pan=''
for i,(b,pts,q) in enumerate(PANE):
    defs+=f'<clipPath id="pn{i}"><polygon points="{pts}"/></clipPath>'
    pan+=f'<g class="pane" data-pane="{b}"><g clip-path="url(#pn{i})"><image href="/images/h/{PPH[b]}-700.webp" x="{q["x"]}" y="{q["y"]}" width="{q["w"]}" height="{q["w"]*.75}" preserveAspectRatio="xMidYMid slice"/></g><polygon class="pane__hit" points="{pts}"/></g>'
SHELF=['sw-can','sw-can-sparkling','sw-pack','sw-pack-sparkling']
BELT=['drb-012','lm-024','harduf-038','hasade-052','ecover-012','vega-002','harduf-060','hasade-031','lm-025','drb-019','harduf-051','hasade-046','vega-015','lm-030','harduf-069','ecover-009']
bad=[x for x in SHELF+BELT if x not in P]; assert not bad,(bad,[(k,v['name']) for k,v in P.items() if k[:2] in ('lm','ve')])
def belt(dup):
    a=' aria-hidden="true"' if dup else ''; t=' tabindex="-1"' if dup else ''
    return f'<ul class="belt__row"{a}>'+''.join(f'<li><a href="/products/{P[x]["slug"]}/"{t} data-pack-link>{pack(x)}<span class="belt__t"><bdi>{P[x]["bname"]}</bdi><span>{P[x]["name"]}</span></span></a></li>' for x in BELT)+'</ul>'
ws=(700,1100,1500); hs='(max-width:1023px) 100vw, 60vw'
slides=''.join(f'<div class="hs{" is-on" if i==0 else ""}">'+(pic(h,ws,hs,'fetchpriority="high"') if i==0 else f'<template>{pic(h,ws,hs)}</template>')+'</div>' for i,h in enumerate(HERO))
logos=[(s,n) for s,n in BR if (BASE/f'logos/brands/{s}.webp').exists()]
ORDER=['organic','vegan','gluten-free','protein','low-carb','no-added-sugar','toiletries','eco-cleaning']
BP={p['brand'] for p in P.values()}
main=f'''<main id="main" tabindex="-1" class="home">
<section class="hx" aria-labelledby="hx-h">
 <div class="hx__media" data-hx aria-hidden="true">{slides}</div>
 <div class="hx__in"><div class="hx__text">
  <h1 id="hx-h"><span class="ln"><span>הטוב שבטבע,</span></span> <span class="ln"><span>במקום אחד</span></span></h1>
  <p>מזון אורגני, טיפוח טבעי וניקיון אקולוגי</p>
  <div class="hx__cta"><a class="b1" href="/products/">לכל המוצרים {ARW}</a><a class="b2" href="/where-to-buy/">איפה קונים?</a></div>
 </div></div>
 <button type="button" class="hx__pause" data-hx-next><span class="visually-hidden">התמונה הבאה</span>{ARW}</button>
</section>
<div data-campaign hidden></div>
<section class="hs-sec" aria-labelledby="sh-h"><div class="w"><h2 id="sh-h">חדש על המדף</h2>
 <ul class="shelf" data-land>{''.join(card(x,i) for i,x in enumerate(SHELF))}</ul></div></section>
<section class="house" aria-labelledby="ho-h" data-house>
 <div class="house__pin"><div class="w house__grid">
  <div class="house__text"><h2 id="ho-h">מותגים שאוהבים,<br>מבית אחד</h2>
   <p>אול אורגני מאגדת תחת קורת גג אחת מותגים אהובים של בריאות וטבע, מישראל ומהעולם.</p>
   <ul class="house__list">{''.join(f'<li><a href="/brands/{b}/" data-for="{b}"><bdi>{names[b]}</bdi></a></li>' for b,_,_ in PANE)}</ul>
  </div>
  <div class="house__art" aria-hidden="true"><svg viewBox="296 188 470 382" focusable="false"><defs>{defs}</defs>{pan}</svg></div>
 </div></div>
</section>
<section class="fam" aria-labelledby="fam-h"><div class="w"><div class="hd"><h2 id="fam-h">משפחת המותגים שלנו</h2><a class="lk" href="/brands/">לכל המותגים {ARW}</a></div>
 <ul class="fam__row">{''.join(f'<li><a href="/brands/{s}/"><img src="/logos/brands/{s}.webp" alt="{n}" width="200" height="200" loading="lazy"></a></li>' for s,n in logos[:6])}</ul></div></section>
<section class="w fit" aria-labelledby="fit-h"><h2 id="fit-h">מה מתאים לכם?</h2>
 <ul class="fit__row" data-icons>{''.join(f'<li><a href="/products/?attr={a}">{icons[a]}<span>{labels[a]}</span><small><b data-n="{cnt(a)}">{cnt(a)}</b> מוצרים</small></a></li>' for a in ORDER)}</ul></section>
<section class="belt" aria-labelledby="be-h"><div class="w hd"><h2 id="be-h">עוד מהמדף</h2><button type="button" class="belt__p" data-belt-pause aria-pressed="false">עצירת התנועה</button></div>
 <div class="belt__win" data-belt>{belt(0)}{belt(1)}</div></section>
<section class="kit" aria-labelledby="ki-h"><div class="w"><div class="hd"><h2 id="ki-h">השראה במטבח</h2><a class="lk" href="/recipes/">לכל המתכונים {ARW}</a></div>
 <ul class="kit__row">{''.join(f'<li><a href="{r["url"]}"><span class="kit__m tone-{"bab"[i]}">{''.join(pack(x) for x in r["packs"])}</span><span class="kit__t">{r["name"]}</span><span class="kit__d">{r["desc"]}</span></a></li>' for i,r in enumerate(R[j] for j in (0,3,2)))}</ul></div></section>
<section class="w where customers-sec" aria-labelledby="wh-h"><div class="where__box">
 <div class="where__t"><h2 id="wh-h">איפה קונים?</h2><p>ברשתות ובחנויות האלה תמצאו את המותגים שלנו. מומלץ לברר זמינות מול הסניף.</p><a class="b1" href="/where-to-buy/">לנקודות המכירה {ARW}</a></div>
 <div class="where__map" data-section="customers"><svg class="where__roads" viewBox="0 0 760 330" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false"><g fill="none" stroke="#fff" stroke-linecap="round"><path data-road stroke-width="13" d="M-20 90C140 60 210 170 380 150S620 40 790 90"/><path data-road stroke-width="13" d="M120 350C150 230 90 130 170-20"/><path data-road stroke-width="9" d="M-20 250C160 210 330 290 520 230S700 200 790 240"/><path data-road stroke-width="9" d="M430 350C400 240 470 120 440-20"/><path data-road stroke-width="9" d="M640 350C660 250 600 130 660-20"/><path data-road stroke-width="6" d="M270 350C250 250 300 130 270-20"/></g></svg>
 <ul class="pins" data-pins>{''.join(f'<li><img src="{s}" alt="{a}" width="{w}" height="{h}" loading="lazy"></li>' for s,a,w,h in cust)}</ul></div></div></section>
<section class="w duo"><a class="duo__a" href="/story/">{pic('harduf-1',ws,'(max-width:767px) 100vw, 50vw')}<span class="duo__t"><strong>הסיפור שלנו</strong><span>הדרך שלנו להביא את הטוב שבטבע לישראל</span><span class="b1">קראו עוד {ARW}</span></span></a>
<a class="duo__b" href="/business/"><span class="duo__t"><strong>לקוחות עסקיים</strong><span>חנות, רשת או עסק? נשמח לשלוח מחירון</span><span class="b1">לפרטים נוספים {ARW}</span></span><span class="duo__p" aria-hidden="true">{pack('ecover-012')}{pack('harduf-041')}{pack('lm-011')}</span></a></section>
</main>'''
# ---------- every page ----------
CUR={'/brands':'brands','/products':'products','/recipes':'recipes','/story':'story','/contact':'contact'}
def header(path):
    top='/'+path.strip('/').split('/')[0]
    nav=[('/brands/','המותגים שלנו'),('/products/','מוצרים'),('/recipes/','מתכונים'),('/story/','הסיפור שלנו'),('/business/','לקוחות עסקיים'),('/contact/','צרו קשר')]
    li=''
    for u,t in nav:
        c=' aria-current="page"' if u==path else (' class="in"' if u.strip('/')==top.strip('/') else '')
        if u=='/brands/': li+=f'<li class="has-sub"><a href="{u}"{c}>{t}</a><button type="button" class="sub-toggle" aria-expanded="false" aria-controls="sub-2"><span class="visually-hidden">הצגת תפריט משנה: המותגים</span><svg viewBox="0 0 10 6" aria-hidden="true" width="10" height="6"><path d="M0 0h10L5 6z" fill="currentColor"/></svg></button><ul class="sub" id="sub-2">'+''.join(f'<li><a href="/brands/{s}/">{n}</a></li>' for s,n in BR)+'</ul></li>'
        else: li+=f'<li><a href="{u}"{c}>{t}</a></li>'
    return li
AL={'strange-water':'סטריינג׳ ווטר Strange Water','vega':'וגה ויגה VEGA','ecover':'אקובר Ecover','dr-bronner':'דר ברונר ברונרס Dr Bronners','natures-path':'נייטשרס פאת Natures Path','less-and-more':'לס אנד מור Less & More','harduf':'Harduf הרדוף','hasade':'HaSade השדה'}
LOGO=re.search(r'<a class="logo".*?</a>',base,re.S)[0]
i=Image.open(BASE/'logos/allorganic/final-B-allorganic-beit.png').convert('RGB').crop((100,100,964,768)); i.resize((432,334),3).save(OUT/'logos/allorganic/header.webp',quality=92)
LOGO='<a class="logo" href="/"><img src="/logos/allorganic/header.webp" alt="אול אורגני – בית של מותגים" width="432" height="334" decoding="async"></a>'
FOOT=f'<ul class="f-nav"><li><a href="/where-to-buy/">איפה קונים?</a></li><li><a href="/business/">לקוחות עסקיים</a></li><li><a href="/recipes/">מתכונים</a></li><li><a href="/contact/">צרו קשר</a></li></ul>'
HEAD=f'<link rel="stylesheet" href="/x/site.css?v={V}"><script defer src="/x/site.js?v={V}"></script>'
def dress(s,path):
    s=re.sub(r'<div class="bar"><nav class="nav nav--split".*?</nav><div class="bar__end">',lambda m:f'<div class="bar">{LOGO}<nav class="nav nav--x" id="site-nav" aria-label="ראשי"><ul>{header(path)}</ul></nav><div class="bar__end"><a class="wtb" href="/where-to-buy/">{PIN}<span>איפה קונים?</span></a>',s,count=1,flags=re.S)
    assert 'nav--x' in s,path
    s=s.replace('</head>',HEAD+'</head>',1).replace("x.t + ' ' + x.s + ' ' + x.k)","x.t + ' ' + x.s + ' ' + x.k + ' ' + (x.a || ''))")
    s=s.replace('<nav aria-label="מידע משפטי">',FOOT+'<nav aria-label="מידע משפטי">',1)
    def im(m):
        n=m[1]; return m[0] if n in missing else f'src="/images/products/{n}.webp" srcset="/images/products/{n}.webp 540w, /images/products/{n}-l.webp 900w"'
    s=re.sub(r'src="/images/products/([^"/]+?)\.webp"(?! srcset)',im,s)
    s=s.replace('width="300" height="400"','width="540" height="720" sizes="(max-width:767px) 45vw, 260px"').replace('width="480" height="640"','width="900" height="1200" sizes="(max-width:767px) 90vw, 520px"')
    return s
for f in sorted(OUT.rglob('index.html'))+[OUT/'404.html']:
    if 'admin' in f.parts: continue
    s=rd(f)
    if 'class="site-header"' not in s: continue
    path='/'+('' if f.parent==OUT else str(f.parent.relative_to(OUT))+'/')
    if f==OUT/'index.html':
        a=s.index('<main id="main"'); b=s.index('</main>')+7; s=s[:a]+main+s[b:]
        s=re.sub(r'<link rel="preload" as="image".*?>',f'<link rel="preload" as="image" type="image/avif" imagesrcset="{", ".join(f"/images/h/harduf-1-{w}.avif {w}w" for w in ws)}" imagesizes="{hs}" fetchpriority="high">',s,count=1)
    s=dress(s,path)
    m=re.fullmatch(r'/products/([^/]+)/',path)
    if m and 'pdp__b2b' in s:
        sl=m[1]; s=s.replace('<div class="pdp__b2b">',f'<a class="b1 pdp__wtb" href="/where-to-buy/?p={sl}">{PIN} איפה קונים?</a><div class="pdp__b2b">',1)
        p=next((q for q in P.values() if q['slug']==sl),None)
        if p:
            sim=[q for q in P.values() if q is not p and WORLD(q)==WORLD(p)]
            k=list(P).index(p['img']); sim=sorted(sim,key=lambda q:((q['brand'],q['cat'])!=(p['brand'],p['cat']),q['cat']!=p['cat'],q['brand']!=p['brand'],abs(list(P).index(q['img'])-k)))[:4]
            if sim: s=s.replace('</main>',f'<section class="home hs-sec more"><div class="w"><h2>מוצרים דומים</h2><ul class="shelf">{"".join(card(q["img"],i) for i,q in enumerate(sim))}</ul></div></section></main>',1)
    wr(f,s)
# ---------- where to buy ----------
s=rd(OUT/'accessibility/index.html'); a=s.index('<main id="main"'); b=s.index('</main>')+7
wm=f'''<main id="main" tabindex="-1" class="home wtbp"><section class="w wtbp__top"><h1>איפה קונים?</h1><p>המותגים שלנו נמכרים ברשתות ובחנויות שכאן. לא כל מוצר נמצא בכל סניף, ולכן מומלץ לברר זמינות מול הסניף לפני שיוצאים.</p></section>
<section class="w wtbp__prod" data-prod hidden aria-labelledby="wp-h"><img alt="" width="540" height="720"><div><h2 id="wp-h"></h2><p></p><form action="/contact/" class="askf"><input type="hidden" name="ask" data-askid><label for="ac">באיזו עיר אתם?</label><div><input id="ac" name="city" type="text" autocomplete="address-level2" placeholder="למשל: חיפה"><button class="b1">שאלו אותנו על המוצר</button></div></form></div></section>
<section class="w wtbp__find" data-find hidden><form role="search"><label for="wc">חיפוש לפי עיר</label><div><input id="wc" type="search" autocomplete="address-level2" placeholder="למשל: חיפה"><button class="b1">חיפוש</button></div></form><p role="status" data-find-s></p><ul data-find-r></ul></section>
<section class="w" aria-labelledby="wl-h"><h2 id="wl-h">רשתות וחנויות</h2><div data-section="customers"><ul class="chains">{''.join(f'<li><img src="{x}" alt="" width="{w}" height="{h}" loading="lazy"><span>{a}</span></li>' for x,a,w,h in cust)}</ul></div>
<p class="wtbp__no">לא מצאתם את המוצר? <a href="/contact/" data-ask2>כתבו לנו</a> את שמו ואת העיר שלכם.</p></section></main>'''
s=s[:a]+wm+s[b:]; T='איפה קונים? | אול אורגני'; D='הרשתות והחנויות שבהן נמכרים המותגים של אול אורגני.'
s=re.sub(r'<title>.*?</title>',f'<title>{T}</title>',s); s=re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*',lambda m:m[1]+D,s); s=re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*',lambda m:m[1]+T,s)
s=s.replace('allorganic.co.il/accessibility/"','allorganic.co.il/where-to-buy/"'); s=re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*BreadcrumbList.*?</script>','',s,flags=re.S)
wr(OUT/'where-to-buy/index.html',s)
wr(OUT/'x/products.json',json.dumps({p['slug']:[html.unescape(p['name']),html.unescape(p['bname']),html.unescape(p['size']),p['img']]+([BAR[p['slug']]] if p['slug'] in BAR else []) for p in P.values()},ensure_ascii=False,separators=(',',':')))
wr(OUT/'x/stores.json',rd(HERE/'stores.json') if (HERE/'stores.json').exists() else '[]')
si=json.loads(rd(OUT/'search-index.json')); bys={f"/products/{p['slug']}/":p['brand'] for p in P.values()}
for x in si:
    b=bys.get(x['u']) or (x['u'].split('/')[2] if x['u'].startswith('/brands/') else None)
    if b in AL: x['a']=AL[b]
si.append(dict(t='איפה קונים?',s='נקודות מכירה, חנויות ורשתות',u='/where-to-buy/',k='עמוד'))
wr(OUT/'search-index.json',json.dumps(si,ensure_ascii=False,separators=(',',':')))
sm=rd(OUT/'sitemap.xml'); wr(OUT/'sitemap.xml',sm.replace('</urlset>','<url><loc>https://allorganic.co.il/where-to-buy/</loc></url></urlset>'))
exec(rd(HERE/'round2.py'))
exec(rd(HERE/'round3.py'))
exec(rd(HERE/'round4.py'))
wr(OUT/'x/site.css',rd(HERE/'site.css')+rd(HERE/'r2.css')+rd(HERE/'r3.css')+rd(HERE/'r4.css')); wr(OUT/'x/site.js',rd(HERE/'site.js')+rd(HERE/'r2.js')+rd(HERE/'r3.js')+rd(HERE/'r4.js'))
print('ok',len(P),'products',len(R),'recipes')
