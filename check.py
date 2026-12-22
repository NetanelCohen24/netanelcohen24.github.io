import re,sys
from pathlib import Path
from urllib.parse import unquote,urlsplit
R=Path(sys.argv[1]); bad=set(); n=0; todo=[]; ids=[]
for f in R.rglob('*.html'):
    s=f.read_text('utf8'); 
    if 'admin' in f.parts: continue
    if 'TODO_NATI' in s: todo.append(str(f))
    if s.count('<h1')!=1: ids.append((str(f.relative_to(R)),s.count('<h1')))
    for u in re.findall(r'(?:href|src|xlink:href)="(/[^"]*)"',s)+[x.split()[0] for m in re.findall(r'srcset="([^"]*)"',s) for x in m.split(', ')]:
        if u.startswith('//') or not u.startswith('/'): continue
        n+=1; p=unquote(urlsplit(u.replace('&amp;','&')).path).lstrip('/'); q=R/p
        if not (q.is_file() or (q/'index.html').is_file()): bad.add(u)
    for m in re.findall(r'data-section="customers".*?</ul>',s,re.S):
        for w in ('צחילה','מאיה','סיטי מרקט','ירק השדה','אלמה מרקט'):
            assert w not in m,w
    low=s.lower()
    for w in ('drbronner.co.il','lessandmore.co.il','טמפו','G-XXXX'): assert w.lower() not in low,(w,f)
print('links',n,'broken',len(bad),list(bad)[:8],'todo',todo,'h1',ids[:5])
