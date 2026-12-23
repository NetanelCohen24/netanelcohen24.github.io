import json
from pathlib import Path
F=lambda i:{'מרכיבים':i,'כשרות':'OU והרבנות הראשית לישראל','ארץ ייצור':'וייטנאם','חיי מדף':'24 חודשים'}
A=['vegan','gluten-free','no-added-sugar']; N='ללא תוספת סוכרים. מכיל סוכרים באופן טבעי.'; S='מי קוקוס, פחמן דו-חמצני, מעכב חמצון (חומצה ציטרית)'
it=[('001','sw-can','מי קוקוס','330 מ"ל','860010820100','מי קוקוס'),('002','sw-can-sparkling','מי קוקוס מוגזים','330 מ"ל','860010820124',S),('003','sw-pack','מי קוקוס, מארז רביעייה','4 × 330 מ"ל','860010820117','מי קוקוס'),('004','sw-pack-sparkling','מי קוקוס מוגזים, מארז רביעייה','4 × 330 מ"ל','860010820131',S)]
Path(__file__).with_name('extra.json').write_text(json.dumps([dict(brand='strange-water',name='Strange Water',source='https://online.fliphtml5.com/thubw/hzgt/',items=[dict(slug='strange-water-'+a,img=b,name=c,size=d,barcode=f,cat='משקאות',attr=A,note=N,facts=F(g)) for a,b,c,d,f,g in it])],ensure_ascii=False,indent=1),'utf8')
