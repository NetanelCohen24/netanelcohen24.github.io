import numpy as np,cv2,torch
from PIL import Image,ImageDraw,ImageFont
torch.set_num_threads(2); LAMA=torch.jit.load('lama.pt',map_location='cpu').eval()
F=lambda n,s:ImageFont.truetype({'a5':'f/fontsource-assistant-5.3.1/package/files/assistant-hebrew-500-normal.woff','a6':'f/fontsource-assistant-5.3.1/package/files/assistant-hebrew-600-normal.woff','a7':'f/fontsource-assistant-5.3.1/package/files/assistant-hebrew-700-normal.woff','d5':'f/fontsource-dancing-script-5.3.1/package/files/dancing-script-latin-500-normal.woff','n7':'f/fontsource-heebo-5.3.1/package/files/heebo-latin-700-normal.woff','h6':'f/fontsource-heebo-5.3.1/package/files/heebo-hebrew-600-normal.woff','h7':'f/fontsource-heebo-5.3.1/package/files/heebo-hebrew-700-normal.woff'}[n],s,layout_engine=ImageFont.Layout.BASIC)
load=lambda r:np.asarray(Image.open(f'zip/recipes/{r}.png').convert('RGB')).astype('float32')
def erase(im,boxes=(),mask=None):
    H,W=im.shape[:2]; m=np.zeros((H,W),'float32')
    for x0,y0,x1,y1 in boxes: m[y0:y1,x0:x1]=1
    if mask is not None: m=np.maximum(m,mask)
    ys,xs=np.where(m>0); X0,Y0=max(0,xs.min()-120),max(0,ys.min()-120); X1,Y1=min(W,xs.max()+120),min(H,ys.max()+120); X1=X0+(X1-X0)//8*8; Y1=Y0+(Y1-Y0)//8*8
    c=im[Y0:Y1,X0:X1]; mm=m[Y0:Y1,X0:X1]
    with torch.inference_mode(): o=LAMA(torch.from_numpy(c/255).permute(2,0,1)[None].float(),torch.from_numpy((mm>.5).astype('float32'))[None,None])[0].permute(1,2,0).numpy()*255
    k=cv2.GaussianBlur(mm,(0,0),1)[...,None]; k=np.maximum(k,mm[...,None]); r=im.copy(); r[Y0:Y1,X0:X1]=c*(1-k)+o*k; return r
def text(im,parts,cx,cy,w,col,op=.95,soft=.55,S=8):
    """parts: [(string already in drawing order, font)]; centred on cx,cy; w = width in pixels"""
    fs=[(t,F(f,200)) for t,f in parts]; L=sum(f.getlength(t) for t,f in fs); k=w*S/L; fs=[(t,F(f,max(8,round(200*k)))) for (t,_),(_,f) in zip(fs,parts)]
    hh=max(sum(f.getmetrics()) for _,f in fs)+8; tot=int(sum(f.getlength(t) for t,f in fs))+16; g=Image.new('L',(tot,hh+hh%S),0); d=ImageDraw.Draw(g); x=8; asc=max(f.getmetrics()[0] for _,f in fs)
    for t,f in fs: d.text((x,asc),t,font=f,fill=255,anchor='ls'); x+=f.getlength(t)
    bb=g.getbbox(); g=np.asarray(g)[bb[1]:bb[3],bb[0]:bb[2]]; H,W=im.shape[:2]; h2,w2=g.shape
    M=np.float32([[1/S,0,cx-w2/2/S],[0,1/S,cy-h2/2/S]]); a=cv2.GaussianBlur(g.astype('float32')/255,(0,0),S*.45+soft*S*.5); a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR)[...,None]*op
    # keep the light of the pack on the letters
    lum=cv2.GaussianBlur(im.mean(2),(0,0),14); r0=lum[int(cy),int(cx)]; sh=np.clip(lum/max(r0,1),.75,1.25)[...,None]**.6
    return im*(1-a)+np.clip(np.array(col,'float32')*sh,0,255)*a
R=lambda s:s[::-1]
def logo(dst,box,gain=1.0):
    """the Harduf mark from the white bean pack (the clean one) onto another pack; box = oval x0,y0,x1,y1"""
    s=load('white-bean-cream-soup'); sx0,sy0,sx1,sy1=1113,202,1231,321; H,W=s.shape[:2]
    a=np.zeros((H*4,W*4),'uint8'); cv2.ellipse(a,(int((sx0+sx1)*2),int((sy0+sy1)*2)),(int((sx1-sx0)*2),int((sy1-sy0)*2)),0,0,360,255,-1); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).astype('float32')/255
    red=np.clip((s[...,0]-np.maximum(s[...,1],s[...,2])-25)/55,0,1); t=np.zeros_like(a); t[312:345,1128:1220]=red[312:345,1128:1220]; a=np.maximum(np.maximum(a*0,t),np.where(a>.02,a,0))
    x0,y0,x1,y1=box; kx=(x1-x0)/(sx1-sx0); ky=(y1-y0)/(sy1-sy0); M=np.float32([[kx,0,x0-sx0*kx],[0,ky,y0-sy0*ky]]); sm=cv2.GaussianBlur(s,(0,0),.45)
    A=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA)[...,None]; P=cv2.warpAffine(sm,M,(W,H),flags=cv2.INTER_LINEAR)
    m=np.zeros((H,W),'float32'); cv2.ellipse(m,((x0+x1)//2,(y0+y1)//2),((x1-x0)//2+8,(y1-y0)//2+6),0,0,360,1,-1); m[y1-10:y1+int(27*ky),x0+int(8*kx):x1-int(8*kx)]=1
    b=erase(dst,mask=m); return b*(1-A)+np.clip(P*gain,0,255)*A
def label(im,src,q):
    a=np.float32([[1447,284.5],[1580,284.5],[1578.5,686.5],[1447.5,686.5]]); H,W=im.shape[:2]; M=cv2.getPerspectiveTransform(a,np.float32(q)); P=cv2.warpPerspective(src,M,(W,H),flags=cv2.INTER_CUBIC)
    m=np.zeros((H,W),'uint8'); cv2.fillPoly(m,[np.int32(np.array(q)*16)],255,cv2.LINE_AA,4); m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),.7).astype('float32')[...,None]/255
    # light of the original label (large scale only) stays
    lo=lambda z:cv2.GaussianBlur(z.mean(2),(0,0),30); g=np.clip((lo(im)+12)/(lo(im*(1-m)+P*m)+12),.85,1.18)[...,None]
    return im*(1-m)+np.clip(P*g,0,255)*m
def badge(im,cx,cy,d):
    q=np.asarray(Image.open('/tmp/sr/out/harduf-033-l.webp').convert('RGB')).astype('float32'); x,y,r=BD; H,W=im.shape[:2]; k=d/2/r; M=np.float32([[k,0,cx-x*k],[0,k,cy-y*k]])
    P=cv2.warpAffine(cv2.GaussianBlur(q,(0,0),max(.3,.4/k)),M,(W,H)); m=np.zeros((H*4,W*4),'uint8'); cv2.circle(m,(int(cx*4),int(cy*4)),int(d*2)-3,255,-1); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype('float32')[...,None]/255
    return im*(1-m)+np.clip(P*np.array([.93,.97,.70],'float32')*.93,0,255)*m
def save(r,im):
    Image.fromarray(im.clip(0,255).round().astype('uint8')).save(f'v2/{r}.png')
if __name__=='__main__':
    WH=(238,236,226)
    BD=None
    q=np.asarray(Image.open('/tmp/sr/out/harduf-033-l.webp').convert('RGB')); g=cv2.cvtColor(q,cv2.COLOR_RGB2GRAY); hh,ww=g.shape
    c=cv2.HoughCircles(cv2.GaussianBlur(g[hh//2:,ww//2:],(0,0),2),cv2.HOUGH_GRADIENT,1.5,200,param1=80,param2=30,minRadius=ww//18,maxRadius=ww//7); print('badge',q.shape,c); BD=(c[0,0,0]+ww//2,c[0,0,1]+hh//2,c[0,0,2])
    # oats
    r='banana-silan-oat-cake'; im=logo(erase(load(r),[(1366,262,1390,298)]),(1279,193,1383,294),1.04); im=erase(im,[(1230,466,1434,496),(1258,501,1402,531)])
    im=text(im,[(R('שבבי שיבולת שועל אורגניים'),'a6')],1331,481,186,WH,.92); im=text(im,[('Organic Oat Flakes','d5')],1331,516,130,(214,222,190),.9); save(r,im)
    # butter beans and oil
    r='bobs-beans-caramelized-onion'; im=erase(load(r),[(1122,568,1236,591),(1102,596,1250,624)])
    im=erase(im,[(1452,430,1575,477),(1455,485,1572,515),(1475,518,1545,532),(1452,665,1498,683)])
    im=text(im,[(R('שמן זית אורגני'),'a7')],1513,438,116,(250,250,245)); im=text(im,[(R('כתית מעולה'),'a6')],1513,454,79,(250,250,245)); im=text(im,[(R('בכבישה קרה'),'a6')],1513,469,82,(250,250,245))
    im=text(im,[('Organic Extra Virgin','d5')],1513,493,106,(225,232,215),.92); im=text(im,[('Olive Oil','d5')],1513,507,45,(225,232,215),.92); im=text(im,[(R('מ״ל')+' ','h6'),('750','n7')],1475,673,38,(240,240,238)); oil=im; save(r,im)
    r='rice-beet-herb-salad'; save(r,label(load(r),oil,[[1333.5,315.5],[1488.5,315.5],[1487,756.5],[1333.5,756.5]]))
    # white beans
    r='white-bean-cream-soup'; im=label(load(r),oil,[[1446.5,279],[1587.5,279],[1587.5,699.5],[1447.5,699.5]])
    hsv=cv2.cvtColor(im.clip(0,255).astype('uint8'),cv2.COLOR_RGB2HSV); G=((hsv[...,0]>38)&(hsv[...,0]<72)&(hsv[...,1]>110)).astype('uint8'); Z=np.zeros_like(G); Z[372:692,1047:1282]=1; G&=Z
    G=cv2.morphologyEx(G,cv2.MORPH_OPEN,np.ones((5,5))); w=cv2.erode(G,np.ones((3,3))).astype('float32'); b=cv2.GaussianBlur(im*w[...,None],(0,0),24)/np.maximum(cv2.GaussianBlur(w,(0,0),24),1e-3)[...,None]
    rng=np.random.default_rng(1); n=cv2.GaussianBlur(rng.normal(0,1,im.shape[:2]).astype('float32'),(0,0),.8)[...,None]*3.2
    y,x=np.mgrid[:im.shape[0],:im.shape[1]]; amt=np.clip((1262-x)/40,0,1)*np.clip((y-392)/20,0,1)*np.clip((672-y)/22,0,1); k=cv2.GaussianBlur(cv2.erode(G,np.ones((5,5))).astype('float32'),(0,0),1.2)*amt; im=im*(1-k[...,None])+(b+n)*k[...,None]; save(r,im)
    # quinoa salad
    r='quinoa-legumes-salad'; im=logo(load(r),(1385,149,1479,247),1.05); im=erase(im,[(1083,524,1153,549),(1390,394,1468,420)])
    im=text(im,[(R('גרם')+' ','h7'),('500','n7')],1112,536,52,(22,15,10),1,.4); im=text(im,[(R('אורגני'),'a5')],1430,406,57,(222,222,214),.93); save(r,im)
    r='quinoa-mushrooms'; im=erase(load(r),[(1248,478,1266,646),(1278,626,1422,648)]); im=text(im,[(R('גרם')+' ','h7'),('500 ','n7'),(':','n7'),(R('משקל נקי'),'h7')],1350,637,134,(22,15,10),1,.4); im=badge(im,1486.5,593,85); save(r,im)
    for r in ('emmer-spaghetti-caramelized-onion','fried-rice-tofu'): save(r,load(r))
