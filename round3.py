# ---------- round 3: inner pages by the approved mock-ups. Runs after round2.py ----------
MOS='<svg class="mos" viewBox="300 190 460 372" aria-hidden="true" focusable="false">'+''.join(f'<polygon points="{p}" style="--o:{o}"/>' for (_,p,_q),o in zip(PANE,(.5,.75,.35,.6,.9,.7,.45)))+'</svg>'
def crumbs(*c): return '<nav class="crumbs" aria-label="פירורי לחם"><ol><li><a href="/">דף הבית</a></li>'+''.join(f'<li><a href="{u}">{t}</a></li>' if u else f'<li aria-current="page">{t}</li>' for t,u in c)+'</ol></nav>'
def ih(t,sub='',cr='',extra='',cls='',deco=MOS): return f'<header class="ih {cls}">{deco}<div class="wi ih__in">{cr}<div class="ih__t"><h1>{t}</h1>{f"<p>{sub}</p>" if sub else ""}</div>{extra}</div></header>'
def put(u,body,cls=''):
    s=rd(page(u)); a=s.index('<main id="main"'); b=s.index('</main>')+7; wr(page(u),s[:a]+f'<main id="main" tabindex="-1" class="home inr {cls}">{body}</main>'+s[b:])
def drop_preload(u): s=rd(page(u)); wr(page(u),re.sub(r'<link rel="preload" as="image"[^>]*>','',s))
def wide(src,name): 
    photo(src,name,(800,1400,1900)); w,h=Image.open(BASE/'images'/src).size
    ss=lambda x:', '.join(f'/images/h/{name}-{k}.{x} {k}w' for k in (800,1400,1900))
    return lambda at,sz: f'<picture><source type="image/avif" srcset="{ss("avif")}" sizes="{sz}"><img src="/images/h/{name}-1400.webp" srcset="{ss("webp")}" sizes="{sz}" alt="" width="{w}" height="{h}" decoding="async" {at}></picture>'
LOGO_OR=lambda x,n,c='':f'<img class="{c}" src="/logos/brands/{x}.webp" alt="{n}" width="200" height="200" loading="lazy">' if (BASE/f'logos/brands/{x}.webp').exists() else f'<span class="nolog">{n}</span>'
TAG=dict(organic='אורגני',vegan='טבעוני',**{'gluten-free':'ללא גלוטן','protein':'עשיר בחלבון','low-carb':'דל פחמימה','no-added-sugar':'ללא תוספת סוכר'})
def tags(s):
    def f(m):
        t=''.join(f'<i>{TAG[a]}</i>' for a in (m[2] or '').split() if a in TAG); return m[1]+(f'<span class="tg">{t}</span>' if t else '')+'<span class="go">לצפייה במוצר</span></a></li>'
    return re.sub(r'(<li class="pcard" data-brand="[^"]*"(?: data-k="[^"]*")? data-cat="[^"]*" data-attr(?:="([^"]*)")?[^>]*>(?:(?!</li>).)*?)</a></li>',f,s,flags=re.S)
# every remaining page: the rotating banner and the green title box go away
BAN=re.compile(r'<section class="page-head.*?</section>\s*<script>.*?</script>',re.S)
for f in OUT.rglob('*.html'):
    s=rd(f)
    if 'class="page-head' not in s: continue
    m=BAN.search(s); assert m,f; h=re.search(r'<h1>(.*?)</h1>',m[0])[1]; q=re.search(r'page-head__sub">(.*?)</p>',m[0]); q=q[1] if q else ''
    u='/'+str(f.parent.relative_to(OUT))+'/'; cr=crumbs(('מתכונים','/recipes/'),(h,'')) if re.match(r'/recipes/.+',u) else crumbs((h,'')) if f.name=='index.html' else ''
    s=s[:m.start()]+ih(h,q,cr)+s[m.end():]; s=s.replace('<main id="main" tabindex="-1">','<main id="main" tabindex="-1" class="inr">',1); s=re.sub(r'<link rel="preload" as="image"[^>]*>','',s)
    if re.match(r'/recipes/.+',u): s=re.sub(r'<nav aria-label="פירורי לחם" class="crumbs">.*?</nav>','',s,flags=re.S)
    wr(f,s)
# --- brands: fifteen logos, nothing else ---
put('/brands/',ih('המותגים שלנו',cls='ih--c')+f'<section class="wi lg" aria-label="כל המותגים"><ul>{"".join(f"""<li><a href="/brands/{x}/">{LOGO_OR(x,n)}</a></li>""" for x,n in BR)}</ul></section>'); drop_preload('/brands/')
# --- products ---
s=rd(page('/products/')); m=re.search(r'<label class="cf-q">.*?</label>',s); q=m[0]; s=s.replace(q,'').replace("root.querySelector('[data-cq]')","document.querySelector('[data-cq]')")
pil=re.search(r'<nav class="cat-pills".*?</nav>',s,re.S)[0]; opts=''.join(f'<li><label class="cf-opt">{i}<span>{t}</span></label></li>' for i,t in re.findall(r'<label class="cat-pill">(<input[^>]*>)<span>(.*?)</span></label>',pil))
s=s.replace(pil,''); g=s.index('<section class="cf-group"'); g2=s.index('</section>',g)+10
s=s[:g2]+f'<section class="cf-group" data-cf-group><h3><button type="button" class="cf-toggle" aria-expanded="true" aria-controls="cf-attrs">מה חשוב לכם<svg viewBox="0 0 12 8" width="12" height="8" aria-hidden="true"><path d="M1 1l5 5 5-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path></svg></button></h3><ul class="cf-list cf-list--all" id="cf-attrs">{opts}</ul></section>'+s[g2:]
hd=re.search(r'<header class="ih.*?</header>',s,re.S)[0]
dk='<div class="ih__packs" aria-hidden="true">'+''.join(f'<img src="/images/products/{x}.webp" alt="" width="540" height="720" loading="lazy" decoding="async">' for x in ('harduf-052','lm-024','ecover-007'))+'</div>'
s=s.replace(hd,ih('כל המוצרים','מזון, טיפוח וניקיון מהמותגים שלנו',crumbs(('מוצרים','')),q.replace('חיפוש בקטלוג','<span>חיפוש בקטלוג</span>').replace('שם מוצר או מותג','חיפוש מוצר או מותג'),'ih--p',dk))
wr(page('/products/'),tags(s))
# --- recipes. Times and servings had no source, so they are not shown and not in the data for Google ---
CATI={'מאפים':'M14 40h36M18 40c-6-2-8-14 2-16 2-10 22-10 24 0 10 2 8 14 2 16v10H18z','ממרחים':'M20 24h24v26a4 4 0 0 1-4 4H24a4 4 0 0 1-4-4zM18 16h28v8H18zM20 36h24','מנות עיקריות':'M10 32h44c0 12-9 20-22 20S10 44 10 32zM24 24c-4-5 4-7 0-12M34 24c-4-5 4-7 0-12','סלטים':'M8 32h48c0 13-10 21-24 21S8 45 8 32zM16 32c-2-10 8-16 14-9 4-9 18-6 17 9','תוספות':'M12 26h40l-4 26H16zM10 26a4 4 0 0 1 4-4h36a4 4 0 0 1 4 4M26 22c0-8 12-8 12 0','מרקים':'M10 28h38v10c0 9-7 14-19 14S10 47 10 38zM48 32c9-2 9 12-1 11M22 20c-3-4 3-6 0-10M34 20c-3-4 3-6 0-10'}
RD={}
for f in sorted((OUT/'recipes').glob('*/index.html')):
    r=f.parent.name; s=rd(f); s=re.sub(r'<ul class="recipe__meta">.*?</ul>','',s,flags=re.S); s=re.sub(r',"(?:prepTime|totalTime|cookTime|recipeYield)":(?:"[^"]*"|\[[^\]]*\]|\d+)','',s); wr(f,s)
rs=rd(page('/recipes/')); JS=re.findall(r'<script>(?:(?!</script>).)*data-recipes.*?</script>',rs,re.S)[0]
L=[]
for u,b,c in re.findall(r'<li class="pcard" data-cat="([^"]*)" data-brands="([^"]*)"[^>]*>.*?href="/recipes/([^"/]+)/"',rs,re.S): L.append((c,u,b,next(x for x in R if x['url']==f'/recipes/{c}/')))
assert len(L)==8
def rcard(r,c,b,x):
    pr=[BYS[k] for k in RP[r]][:3]
    return f'<li class="rc" data-cat="{c}" data-brands="{b}"><a class="rc__a" href="/recipes/{r}/"><span class="rc__m">{"".join(pack(p["img"]) for p in pr[:2])}</span><span class="rc__t">{x["name"]}</span><span class="rc__d">{x["desc"]}</span></a><p class="rc__h">המוצרים במתכון</p><ul>{"".join(f"""<li><a href="/products/{p["slug"]}/"><img src="/images/products/{p["img"]}.webp" alt="" width="540" height="720" loading="lazy" decoding="async"><span>{p["name"].split(" - ")[0]}</span></a></li>""" for p in pr)}</ul></li>'
fr='quinoa-legumes-salad'; fx=next(x for x in L if x[0]==fr); cats=list(dict.fromkeys(x[1] for x in L)); rb=sorted({z for x in L for z in x[2].split()})
feat=f'<a class="ft" href="/recipes/{fr}/"><span class="ft__t"><small>מתכון מומלץ</small><strong>{fx[3]["name"]}</strong><span>{fx[3]["desc"]}</span><span class="b1">לצפייה במתכון {ARW}</span></span><span class="ft__p" aria-hidden="true">{"".join(pack(BYS[k]["img"],lazy=False) for k in RP[fr][:3])}</span></a>'
put('/recipes/',ih('מתכונים','רעיונות לבישול ולאפייה עם המוצרים שלנו',crumbs(('מתכונים','')),feat,'ih--r')+f'''<section class="wi" data-recipes aria-label="כל המתכונים"><nav class="rcat" aria-label="סוג מתכון"><button type="button" data-rc="" aria-pressed="true"><svg viewBox="0 0 64 64" aria-hidden="true"><path d="M14 14h14v14H14zM36 14h14v14H36zM14 36h14v14H14zM36 36h14v14H36z"/></svg>הכול</button>{"".join(f"""<button type="button" data-rc="{c}" aria-pressed="false"><svg viewBox="0 0 64 64" aria-hidden="true"><path d="{CATI.get(c,"")}"/></svg>{c}</button>""" for c in cats)}</nav>
<div class="rbar"><p class="catalog__count" role="status" aria-live="polite" data-rcount></p><div class="rbr" role="group" aria-label="מותג"><button type="button" data-rb="" aria-pressed="true">כל המותגים</button>{"".join(f"""<button type="button" data-rb="{b}" aria-pressed="false">{names[b]}</button>""" for b in rb)}</div></div>
<ul class="rgrid" data-rgrid>{"".join(rcard(*x) for x in L)}</ul><p class="center" data-rempty hidden>אין עדיין מתכונים בבחירה הזאת. <button type="button" class="linklike" data-rclear>הצגת כל המתכונים</button></p></section>{JS}'''); drop_preload('/recipes/')
# --- story: only wording that is already approved; no dates and no staged people ---
old=rd(page('/story/')); T1=re.findall(r'<p>(.*?)</p>',re.search(r'about-lead" data-reveal>(.*?)</div>',old,re.S)[1]); assert len(T1)==5
VIS=re.search(r'<h2 id="vision-h">.*?</h2><p>(.*?)</p>',base,re.S)[1]
HOUSE=f'<svg class="hs-st" viewBox="296 188 470 382" aria-hidden="true" focusable="false"><defs>{defs}</defs>{pan}</svg>'.replace('style=','data-s=')
put('/story/',f'''<section class="st1"><div class="wi st1__g"><div class="st1__t">{crumbs(('הסיפור שלנו',''))}<h1>הסיפור שלנו</h1><p class="lead">{T1[0]}</p><p>{T1[2]}</p></div><div class="st1__m">{pic('harduf-3',ws,'(max-width:767px) 100vw, 30vw','fetchpriority="high"')}{pic('dr-bronner-3',ws,'(max-width:767px) 50vw, 25vw')}{pic('ecover-1',ws,'(max-width:767px) 50vw, 25vw')}</div></div></section>
<section class="st2"><div class="wi"><h2>הערכים שלנו</h2><p class="lead">{T1[1]}</p><div class="st2__g"><div><h3>האריזה על המדף היא המקור המדויק</h3><p>פרטי המוצר באתר נועדו להיכרות. האריזה היא המקור המדויק למרכיבים, לאלרגנים ולערכים התזונתיים.</p></div><div><h3>כבוד למקור המותג</h3><p>כל מותג מוצג לפי ההנחיות של בעל המותג, והסיפור וההסמכות שלו שייכים לו.</p><p><a class="lk" href="/standards/">מקור וסטנדרטים {ARW}</a></p></div></div></div></section>
<section class="wi st3"><div>{HOUSE}</div><div><h2>החזון שלנו</h2><p class="lead">{VIS}</p></div></section>
<section class="wi st4" aria-labelledby="st-b"><div class="hd"><h2 id="st-b">משפחת המותגים שלנו</h2><a class="lk" href="/brands/">לכל המותגים {ARW}</a></div><ul class="lgs">{"".join(f"""<li><a href="/brands/{x}/">{LOGO_OR(x,n)}</a></li>""" for x,n in BR)}</ul></section>
<section class="wi"><div class="st5"><div><h2>מערך ההפצה</h2><p class="lead">{T1[3]}</p><p>{T1[4]}</p><p><a class="b1" href="/business/">לקוחות עסקיים {ARW}</a></p></div><div class="st5__p" aria-hidden="true">{"".join(pack(x) for x in ("harduf-041","lm-011","harduf-060","ecover-012"))}</div></div></section>'''); drop_preload('/story/')
# --- contact: two ways in, then the form ---
s=rd(page('/contact/')); form=re.search(r'<form class="contact-form ff" data-form="contact".*?</form>',s,re.S)[0].replace('<label for="c-topic">','<h2>שלחו לנו הודעה</h2><label for="c-topic">',1)
adr=re.search(r'<a href="https://www.google.com/maps[^>]*>.*?</a>',s,re.S)[0]
put('/contact/',ih('צרו קשר','בחרו את סוג הפנייה, ונעביר אותה לאנשים הנכונים',cls='ih--c')+f'''<section class="wi ct"><div class="ct__c"><h2>לקוחות פרטיים</h2><p>שאלות על מוצרים ועל נקודות מכירה</p><ul>{"".join(f"""<li><button type="button" data-topic="{v}">{t}{ARW}</button></li>""" for v,t in (("product","שאלה על מוצר"),("missing","לא מצאתי מוצר בחנות"),("feedback","משוב"),("complaint","תלונה על מוצר"),("general","שאלה אחרת")))}</ul></div>
<div class="ct__c ct__b"><h2>לקוחות עסקיים</h2><p>חנויות, רשתות, מסעדות ומטבחים</p><ul class="dots"><li>פתיחת לקוח חדש</li><li>בקשת מחירון</li><li>שיחה עם נציג</li><li>חומרי שיווק וקטלוג</li></ul><p><a class="b1" href="/business/">לפנייה עסקית {ARW}</a></p></div>{form}<p class="ct__a">אול אורגני בע״מ, {adr}</p></section>'''); drop_preload('/contact/')
# --- brand template ---
COL={'harduf':'831D2C 315323 F5F0E4','hasade':'647D36 EAC34B FFF9E8','less-and-more':'171717 EF7926 FFFFFF','vega':'345A32 91B849 F4F6ED','ecover':'197F86 A7D8DC F1FAFA','dr-bronner':'183C76 B42C39 E9EFF8','natures-path':'24552D D9A936 F8F3E3','dandies':'252525 E9A9B5 FFF5F5','vego':'573423 427D35 F8EFE5','male-male':'743C80 D9B6D9 FAF3FA','glutri':'713B83 D6A34B FBF4EA','one-tribe':'292521 B47D46 F5EDE2','ceremony':'342820 A78259 F5EEE4','strange-water':'0A5A2A F0CF93 FDF7EA','chocoa':'563020 B47D51 FAEFE5'}
def lum(h): v=[int(h[i:i+2],16)/255 for i in (0,2,4)]; v=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in v]; return .2126*v[0]+.7152*v[1]+.0722*v[2]
def con(a,b): x,y=sorted((lum(a),lum(b)),reverse=True); return (x+.05)/(y+.05)
def dark(h,b):
    while con(h,b)<4.6: h=''.join(f'{int(int(h[i:i+2],16)*.95):02X}' for i in (0,2,4))
    return h
HERO3={'harduf':'photos-wide/harduf-2','hasade':'photos-wide/hasade-3','vega':'photos-wide/vega-1','ecover':'photos-wide/ecover-1','natures-path':'photos-wide/natures-path-1','less-and-more':'photos-wide/less-and-more-4','dr-bronner':'photos/dr-bronner-1'}
SEC3={'harduf':'photos/harduf-3','hasade':'photos/hasade-1','vega':'photos/vega-1','ecover':'photos/ecover-1','less-and-more':'photos/less-and-more-2'}
SUB={'strange-water':'מי קוקוס, רגילים ומוגזים','harduf':'מזון אורגני איכותי, מהטבע אל הצלחת','hasade':'עוגיות, חטיפים, פסטה וממרחים אורגניים','vega':'מוצרים טבעוניים','less-and-more':'לחמים, קרקרים, דגני בוקר וקינוחים','ecover':'ניקיון לבית, למטבח ולכביסה','dr-bronner':'סבונים נוזליים ומוצקים','dandies':'מרשמלו טבעוני','vego':'שוקולד טבעוני עם אגוזי לוז'}
BEN={'strange-water':['טבעוני','ללא גלוטן','ללא תוספת סוכר','ניתן למחזור'],'harduf':['אורגני בתעודה','ללא הנדסה גנטית','מעט רכיבים'],'hasade':['אורגני בתעודה','ללא חומרים משמרים מלאכותיים','ללא מרכיבים מהונדסים גנטית'],'vega':['טבעוני','ללא חומרים משמרים','ללא צבעי מאכל מלאכותיים'],'less-and-more':['מתאים לתזונה דלת פחמימות','חומרי גלם טבעיים'],'ecover':['רכיבים מצמחים מגידול מתחדש','התחשבות בעור ובסביבה']}
from collections import Counter,OrderedDict
for sl,n in BR:
    s=rd(page(f'/brands/{sl}/')); c1,c2,c3=COL[sl].split(); cp=dark(dark(c1,'FFFFFF'),c3); mine=[p for p in SHOP if p['brand']==sl]
    about=re.search(r'brand-about__text" data-reveal>(.*?)</div>',s,re.S); ab=re.findall(r'<p>(.*?)</p>',about[1],re.S) if about else []
    logo=f'<img class="bh__l" src="/logos/brands/{sl}.webp" alt="" width="200" height="200">' if (BASE/f'logos/brands/{sl}.webp').exists() else ''
    if sl in HERO3: med=f'<div class="bh__m">{wide(HERO3[sl]+".webp","b-"+sl)("""fetchpriority="high" """,SZ:="(max-width:1023px) 100vw, 62vw")}</div>'
    elif mine: med=f'<div class="bh__m bh__k" aria-hidden="true">{"".join(pack(p["img"],lazy=False) for p in mine[:3])}</div>'
    else: med=f'<div class="bh__m bh__k bh__n" aria-hidden="true">{MOS}</div>'
    h=f'<section class="bh" aria-labelledby="brand-h">{med}<div class="wi bh__in"><div class="bh__t">{crumbs(("המותגים שלנו","/brands/"),(n,""))}{logo}<h1 id="brand-h"><bdi>{n}</bdi></h1>{f"<p>{SUB[sl]}</p>" if sl in SUB else ""}</div></div></section>'
    if ab:
        im=wide(SEC3[sl]+'.webp','s-'+sl)('loading="lazy"','(max-width:767px) 100vw, 45vw')
        more=f'<details><summary>קראו עוד על המותג</summary>{"".join(f"<p>{x}</p>" for x in ab[1:])}</details>' if len(ab)>1 else ''
        h+=f'<section class="wi bs"><div><h2>הסיפור של <bdi>{n}</bdi></h2><p>{ab[0]}</p>{more}</div>{im}</section>'
    if sl in BEN: h+='<section class="bb" aria-label="יתרונות"><ul class="wi">'+''.join(f'<li><svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path d="M4 13l5 5L20 6" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'+(f'<a href="/standards/#{sl}">{b}</a>' if 'תעודה' in b else b)+'</li>' for b in BEN[sl])+'</ul></section>'
    if mine:
        cc=[k for k,_ in Counter(p['cat'] for p in mine).most_common(5)]; by={k:[p for p in mine if p['cat']==k] for k in cc}
        if len(cc)>1: h+=f'<section class="wi bc3" aria-labelledby="bc-h"><h2 id="bc-h">קטגוריות המוצרים</h2><ul>{"".join(f"""<li><a href="?cat={k}#cat-h"><span>{pack(by[k][0]["img"])}</span><strong>{k}</strong></a></li>""" for k in cc)}</ul></section>'
        if len(mine)>12:
            pk=list(OrderedDict((p['slug'],p) for i in range(1,6) for k in cc for p in by[k][i:i+1]).values())[:5]
            if len(cc)==1: pk=mine[1::max(1,len(mine)//5)][:5]
            h+=f'<section class="wi bt" aria-labelledby="bt-h"><h2 id="bt-h">מהמוצרים של <bdi>{n}</bdi></h2><ul>{"".join(f"""<li><a href="/products/{p["slug"]}/" data-pack-link>{pack(p["img"])}<strong>{p["name"]}</strong><span>{p["size"]}</span></a></li>""" for p in pk)}</ul></section>'
        a=s.index('<section class="section section--catalog"'); b=min(x for x in (s.find('<section class="section" aria-labelledby="rec-h"',a),s.find('<section class="home bwtb"',a)) if x>0); cs=tags(s[a:b]).replace('data-reveal',''); cs=re.sub(r'<nav class="cat-pills".*?</nav>','',cs,count=1,flags=re.S) if len(cc)==1 else cs; h+=cs
        rr=[x for x in L if sl in x[2].split()]
        if rr: h+=f'<section class="br3" aria-labelledby="br-h"><div class="wi"><div class="hd"><h2 id="br-h">מתכונים עם מוצרי <bdi>{n}</bdi></h2><a class="lk" href="/recipes/?brand={sl}">לכל המתכונים {ARW}</a></div><ul class="rgrid">{"".join(rcard(*x) for x in rr[:4])}</ul></div></section>'
        h+=f'<section class="bw"><div class="wi"><div><h2>איפה קונים את מוצרי <bdi>{n}</bdi>?</h2><p>ברשתות ובחנויות שבעמוד נקודות המכירה. מומלץ לברר זמינות מול הסניף.</p></div><a class="b1" href="/where-to-buy/">{PIN} לנקודות המכירה</a></div></section>'
    else:
        m=re.search(r'<section class="home soon".*?</section>',s,re.S)[0]; h+=m.replace('class="home soon"','class="soon"').replace('class="w"','class="wi"').replace('<div class="soon__box">',f'<div class="soon__box">',1)
    put(f'/brands/{sl}/',h,'brp'); s=rd(page(f'/brands/{sl}/')); s=s.replace('class="home inr brp"',f'class="home inr brp" style="--bp:#{cp};--b2:#{c2};--bb:#{c3}"',1)
    if sl in HERO3: s=re.sub(r'<link rel="preload" as="image"[^>]*>',f'<link rel="preload" as="image" type="image/avif" imagesrcset="{", ".join(f"/images/h/b-{sl}-{k}.avif {k}w" for k in (800,1400,1900))}" imagesizes="{SZ}" fetchpriority="high">',s,count=1)
    else: s=re.sub(r'<link rel="preload" as="image"[^>]*>','',s)
    wr(page(f'/brands/{sl}/'),s)
# --- where to buy, business, standards and product pages share the same skin ---
for u,t in (('/where-to-buy/','איפה קונים?'),('/business/','לקוחות עסקיים')):
    s=rd(page(u)); s=re.sub(r'<main id="main" tabindex="-1" class="home (\w+)">',r'<main id="main" tabindex="-1" class="home inr \1">',s,count=1); s=s.replace(f'<h1>{t}</h1>',crumbs((t,''))+f'<h1>{t}</h1>',1); s=re.sub(r'<link rel="preload" as="image"[^>]*>','',s); wr(page(u),s)
for f in list((OUT/'products').glob('*/index.html'))+[page(x) for x in ('/privacy/','/terms/','/cookies/','/accessibility/')]:
    s=rd(f); s=s.replace('<main id="main" tabindex="-1">','<main id="main" tabindex="-1" class="inr">',1); wr(f,s)

for f in OUT.rglob('*.html'):
    if 'admin' in f.parts: continue
    s=rd(f); t=re.sub(r"(\d\s?)גר(?:&#39;|'|׳)(?![א-ת])",r'\1גרם',s)
    if t!=s: wr(f,t)

s=rd(page('/products/')); a=s.index('data-grid'); g=s[a:]; g=g.replace(' loading="lazy"',' fetchpriority="high"',2).replace(' loading="lazy"','',2); wr(page('/products/'),s[:a]+g)
def preload(u,ss,sz,ty='image/webp'): s=rd(page(u)); wr(page(u),s.replace('<link rel="stylesheet" href="/x/',f'<link rel="preload" as="image" type="{ty}" imagesrcset="{ss}" imagesizes="{sz}" fetchpriority="high"><link rel="stylesheet" href="/x/',1))
preload('/story/',', '.join(f'/images/h/harduf-3-{k}.avif {k}w' for k in ws),'(max-width:767px) 100vw, 30vw','image/avif')
