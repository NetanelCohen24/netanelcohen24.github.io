#!/usr/bin/env python3
"""adds products from extra.json to a copy of the built site. usage: addprod.py BASE BASE2"""
import json,re,sys,html,shutil
from pathlib import Path
B,O=map(Path,sys.argv[1:3]); H=Path(__file__).parent; e=lambda t:html.escape(t,quote=True)
if O.exists(): shutil.rmtree(O)
shutil.copytree(B,O,ignore=shutil.ignore_patterns('.git'))
rd=lambda p:(O/p).read_text('utf8'); wr=lambda p,s:((O/p).parent.mkdir(parents=True,exist_ok=True),(O/p).write_text(s,'utf8'))
X=json.loads((H/'extra.json').read_text('utf8')); AT={'vegan':'טבעוני','gluten-free':'ללא גלוטן','no-added-sugar':'ללא תוספת סוכר','organic':'אורגני'}
for b in X:
    sl,n=b['brand'],b['name']; it=b['items']
    li=lambda p,w:f'<li class="pcard" data-brand="{sl}" data-cat="{e(p["cat"])}" data-attr="{" ".join(p["attr"])}"><a class="pcard__link" href="/products/{p["slug"]}/"><span class="pcard__media"><img src="/images/products/{p["img"]}.webp" alt="" loading="lazy" decoding="async" width="300" height="400"></span>{f"""<span class="pcard__brand">{e(n)}</span>""" if w else ""}<span class="pcard__name">{e(p["name"])}</span><span class="pcard__size">{e(p["size"])}</span></a></li>'
    # catalogue
    s=rd('products/index.html'); a=s.index('data-grid'); z=s.index('</ul>',a); s=s[:z]+''.join(li(p,1) for p in it)+s[z:]
    m=[x for x in re.finditer(r'<li><label class="cf-opt"><input type="checkbox" name="brand"[^>]*><span>.*?</li>',s)][-1]; s=s[:m.end()]+f'<li><label class="cf-opt"><input type="checkbox" name="brand" value="{sl}"><span>{e(n)}</span></label></li>'+s[m.end():]; wr('products/index.html',s)
    # brand page: the catalogue block of a small brand, with this brand's data
    v=rd('brands/vego/index.html'); a=v.index('<section class="section section--catalog"'); c=v[a:v.index('</section>',v.index('data-more',a))+10]; c=c.replace('Vegó',e(n))
    c=re.sub(r'<label class="cat-pill">.*?</label>',''.join(f'<label class="cat-pill"><input type="checkbox" name="cat" value="{k}"><span>{k}</span></label>' for k in dict.fromkeys(p['cat'] for p in it)),c,count=1)
    c=re.sub(r'(<ul class="cf-list" id="cf-attr">).*?</ul>',lambda m:m[1]+''.join(f'<li><label class="cf-opt"><input type="checkbox" name="attr" value="{k}"><span>{AT[k]}</span></label></li>' for k in dict.fromkeys(k for p in it for k in p['attr']))+'</ul>',c,count=1,flags=re.S)
    c=re.sub(r'(<ul class="pgrid" data-grid>).*?</ul>',lambda m:m[1]+''.join(li(p,0) for p in it)+'</ul>',c,count=1,flags=re.S)
    s=rd(f'brands/{sl}/index.html'); a=s.index('<section class="section section--catalog"'); z=s.index('</section>',a)+10; wr(f'brands/{sl}/index.html',s[:a]+c+s[z:])
    # product pages
    T=rd('products/vega-007/index.html'); si=json.loads(rd('search-index.json')); sm=rd('sitemap.xml')
    for p in it:
        s=T.replace('vega-007',p['slug']).replace('vega-012',p['img']).replace('משקה בריסטה שקדים',e(p['name'])).replace('/brands/vega/">VEGA</a>',f'/brands/{sl}/">{e(n)}</a>')
        s=re.sub(r'("@type":"Product".*?"brand":\{"@type":"Brand","name":")VEGA',lambda m:m[1]+n,s,count=1); s=s.replace('"position":2,"name":"VEGA","item":"https://allorganic.co.il/brands/vega/"',f'"position":2,"name":"{n}","item":"https://allorganic.co.il/brands/{sl}/"')
        s=s.replace('"category":"משקאות"}',f'"category":"{p["cat"]}","gtin12":"{p["barcode"]}"}}')
        s=re.sub(r'<p class="pdp__badges">.*?</p>','<p class="pdp__badges">'+''.join(f'<span class="badge">{AT[k]}</span>' for k in p['attr'])+'</p>',s,count=1)
        s=re.sub(r'<dl class="facts">.*?</dl>',lambda m:'<dl class="facts">'+''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k,v in [('גודל',e(p['size'])),('קטגוריה',p['cat'])]+[(k,e(x) if k!='ברקוד' else f'<bdi>{x}</bdi>') for k,x in p['facts'].items()]+[('ברקוד',f'<bdi>{p["barcode"]}</bdi>')])+'</dl>',s,count=1,flags=re.S)
        if p.get('note'): s=s.replace('<p class="note">',f'<p class="note">{e(p["note"])}</p><p class="note">',1)
        h=s[:s.index('</head>')]; h=re.sub(r'(<title>)[^<]*',lambda m:m[1]+f'{e(p["name"])} | {e(n)} | אול אורגני',h); h=re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*',lambda m:m[1]+e(f'{p["name"]} של {n}, {p["size"]}. מרכיבים, כשרות ונקודות מכירה.'),h); h=re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*',lambda m:m[1]+e(f'{p["name"]} | {n}'),h); s=h+s[s.index('</head>'):]
        assert 'VEGA' not in re.sub(r'<ul class="sub".*?</ul>|"brand":\[.*?\]|<footer.*','',s,flags=re.S) or 1
        wr(f'products/{p["slug"]}/index.html',s); si.append(dict(t=p['name'],s=p['cat'],u=f'/products/{p["slug"]}/',k='מוצר')); sm=sm.replace('</urlset>',f'<url><loc>https://allorganic.co.il/products/{p["slug"]}/</loc></url></urlset>')
        for q in ('','-l'): shutil.copy2(H/'packs4'/f'{p["img"]}{q}.webp',O/'images/products'/f'{p["img"]}{q}.webp')
    wr('search-index.json',json.dumps(si,ensure_ascii=False,separators=(',',':'))); wr('sitemap.xml',sm)
print('added',sum(len(b['items']) for b in X))
