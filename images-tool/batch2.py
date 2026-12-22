from cut import *
import sys
OUT='/tmp/sr/out/'; os.makedirs(OUT,exist_ok=True)
so=ort.SessionOptions(); so.intra_op_num_threads=2
S=ort.InferenceSession('isnet-general-use.onnx',so); inp=S.get_inputs()[0].name
def matte(im):
    x=np.asarray(im.resize((1024,1024),2)).astype('float32')/255-0.5
    a=S.run(None,{inp:x.transpose(2,0,1)[None]})[0][0,0]; a=(a-a.min())/(a.max()-a.min()+1e-6)
    return cv2.resize(a,im.size,interpolation=cv2.INTER_CUBIC)
CW,CH=900,1200
import json
MODE=json.load(open('mode.json'))
def one(n):
    lr=Image.open(P+n+'.webp').convert('RGB')
    if n in ('harduf-054','hasade-020','hasade-021','lm-005','lm-019','lm-023'):
        A=np.asarray(lr).copy(); d=(255-A.min(2)>30).sum(0); x=A.shape[1]-1
        while x>0 and d[x]<2: x-=1
        while x>0 and d[x]>=2: x-=1
        if x>A.shape[1]*.8: A[:,x-1:]=255; print('dots off',n,x)
        lr=Image.fromarray(A)
    # pad so packs that touch the frame keep a clean edge
    p=10; pad=Image.new('RGB',(lr.width+2*p,lr.height+2*p),'white'); pad.paste(lr,(p,p))
    hi=bp(pad,run(gen,pad),4); a=matte(Image.fromarray(hi))
    H0,W0=a.shape
    def big(b,fr=.05,near=None):
        c,lab,st,ce=cv2.connectedComponentsWithStats(b)
        if c<=2: return b
        k=np.zeros(c,bool); k[1:]=st[1:,4]>fr*st[1:,4].max(); return k[lab].astype('uint8')
    def fill(b):
        cs,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); f=np.zeros_like(b); cv2.drawContours(f,cs,-1,1,-1); return f
    m=np.clip((a-.25)/.5,0,1); core=fill(big((m>.5).astype('uint8')))
    m*=cv2.dilate(core,np.ones((9,9)))
    # anything that is not white backdrop belongs to the pack: clear bags fool the model
    sm=cv2.GaussianBlur(hi,(0,0),2).astype('float32'); dw=255-sm.min(2); sat=sm.max(2)-sm.min(2)
    tex=cv2.GaussianBlur(np.abs(sm.mean(2)-cv2.GaussianBlur(sm.mean(2),(0,0),10)),(0,0),6)
    nw=((dw>22)|((dw>7)&((tex>2.0)|(sat>9)))).astype('uint8')
    # grey floor shadow: smooth, colourless, light, below the pack
    nw=big(cv2.morphologyEx(nw,cv2.MORPH_OPEN,np.ones((5,5))),.04)
    r=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    P0=np.pad(nw,80); P0=cv2.morphologyEx(P0,cv2.MORPH_CLOSE,r(61)); nw=fill(P0[80:-80,80:-80].copy())
    nw=cv2.morphologyEx(nw,cv2.MORPH_OPEN,r(15)); nw=fill(big(nw,.2))
    extra=(nw>0)&(cv2.dilate(core,r(13))==0); one.extra=extra.sum()/max(core.sum(),1)
    # keep extras that rise above the pack's foot; what lies under it is only shadow
    ys=np.where(core.any(1))[0]; foot=ys.max() if len(ys) else H0
    lo=extra[max(0,foot-6):]
    if lo.any() and tex[max(0,foot-6):][lo].mean()<2.6: lo[:]=False
    mode=MODE.get(n)
    ex=cv2.morphologyEx(np.pad(extra.astype('uint8'),80),cv2.MORPH_OPEN,r(27))[80:-80,80:-80]
    c,lab,st,_=cv2.connectedComponentsWithStats(ex); ok=np.zeros(c,bool)
    for i in range(1,c):
        z=lab==i; low=st[i,1]>H0*.62
        ok[i]=st[i,4]>.004*core.sum() and dw[z].mean()>4 and not (low and sat[z].mean()<9 and tex[z].mean()<2.2)
    ex=ok[lab].astype('uint8'); use=(ex.any() and mode!='core') or mode in('union','hull')
    one.use=use
    if use:
        nwt=cv2.erode(nw,r(7)); ex=cv2.dilate(ex if mode is None else extra.astype('uint8'),r(45))&nwt
        u=fill(((core>0)|(ex>0)).astype('uint8')); u=fill(big(cv2.morphologyEx(np.pad(u,80),cv2.MORPH_CLOSE,r(41))[80:-80,80:-80].copy()))
        u=cv2.morphologyEx(u,cv2.MORPH_OPEN,r(13))
        if mode=='hull':
            cs,_=cv2.findContours(u,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); u=np.zeros_like(u); cv2.fillPoly(u,[cv2.convexHull(np.vstack(cs))],1)
        u=(cv2.GaussianBlur(u.astype('float32'),(0,0),5)>.5).astype('float32')
        m=np.maximum(m,u)
    if mode=='rect':
        z=big(cv2.morphologyEx((dw>4).astype('uint8'),cv2.MORPH_OPEN,r(11)),.5); yy,xx=np.where(z>0); m[:]=0; m[yy.min()+2:yy.max()-1,xx.min()+2:xx.max()-1]=1
    f=cv2.erode(fill((m>.5).astype('uint8')),np.ones((5,5))); m=np.maximum(m,f.astype('float32'))
    # pull the edge in slightly so no white fringe is left
    m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),1.0)
    ys,xs=np.where(m>.3); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    rgb=hi[y0:y1,x0:x1].astype('float32'); al=m[y0:y1,x0:x1]
    # gentle levels + vibrance
    L=rgb.mean(2)[al>.9]; lo,hiq=np.percentile(L,[.5,99.5]); lo=min(lo,18)*.7; hiq=max(hiq,238)
    rgb=np.clip((rgb-lo)*255/(hiq-lo),0,255); g=rgb.mean(2,keepdims=True); rgb=np.clip(g+(rgb-g)*1.06,0,255).astype('uint8')
    h,w=al.shape; s=min(CW*.86/w,CH*.86/h,1.0); W,H=round(w*s),round(h*s)
    rgb=cv2.resize(rgb,(W,H),interpolation=cv2.INTER_AREA); al=np.clip(cv2.resize(al,(W,H),interpolation=cv2.INTER_AREA),0,1)
    ox=(CW-W)//2; base=int(CH*.93); 
    oy=base-H if H>CH*.55 else int((CH-H)/2+CH*.06); 
    # contact shadow, drawn at quarter size
    q=np.zeros((CH//4,CW//4),'float32'); foot=al[int(H*.93):].max(0)>.5; fx=np.where(foot)[0]; fl,fr=(fx.min(),fx.max()) if len(fx) else (0,W)
    cx=(ox+(fl+fr)/2)/4; yb=(oy+H)/4; rw=(fr-fl)/8
    s1=q.copy(); cv2.ellipse(s1,((cx,yb-1),(rw*2*1.0,9),0),1,-1); s1=cv2.GaussianBlur(s1,(0,0),2.2)*.5
    s2=q.copy(); cv2.ellipse(s2,((cx,yb-1),(rw*2*1.12,26),0),1,-1); s2=cv2.GaussianBlur(s2,(0,0),8)*.26
    sh=cv2.resize(np.clip(s1+s2,0,.62),(CW,CH),interpolation=cv2.INTER_CUBIC).clip(0,1)
    A=np.zeros((CH,CW),'float32'); C=np.zeros((CH,CW,3),'float32'); A[oy:oy+H,ox:ox+W]=al; C[oy:oy+H,ox:ox+W]=rgb
    T=A+sh*(1-A); col=(C*A[...,None]+np.array([24,38,26],'float32')*(sh*(1-A))[...,None])/np.maximum(T,1e-4)[...,None]
    im=Image.fromarray(np.dstack([col.clip(0,255),T*255]).round().astype('uint8'),'RGBA')
    im.save(OUT+n+'-l.webp',quality=84,alpha_quality=90,method=4); im.resize((540,720),3).save(OUT+n+'.webp',quality=82,alpha_quality=90,method=4)
if __name__=='__main__':
    ns=sys.argv[1:] or [os.path.basename(f)[:-5] for f in sorted(glob.glob(P+'*.webp'))]
    t=time.time()
    for n in ns:
        one(n); print(n,'extra',round(float(one.extra),3),'U' if one.use else '',flush=True)
    print(len(ns),round(time.time()-t))
