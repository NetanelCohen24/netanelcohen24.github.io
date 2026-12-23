import glob,os,numpy as np,cv2
from PIL import Image
D=glob.glob('/tmp/claude-tool-results/*/')[0]; g=lambda k:cv2.imread(glob.glob(D+'*'+k+'*')[0]).astype('float32')
st=lambda a,b,off,y:np.vstack([a[:y],b[y-off:]])
c1=st(g('idwa80'),g('mthvh9'),600,660); c2=st(g('nhzak3'),g('guixmk'),525,640); b1=g('96z7vp'); b2=g('1w2nnm')
def poly(sh,pts,blur=.9):
    H,W=sh[:2]; m=np.zeros((H*4,W*4),'uint8'); cv2.fillPoly(m,[np.int32(np.array(pts)*4)],255); return cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA),(0,0),blur).astype('float32')/255
def can(cx,rim,ytop,ry,xs,ysh,ysd,yb0,yb1,base,rb):
    """half outline: rim ellipse, neck, shoulder, straight side, taper, base ellipse"""
    L,R=xs; t=np.linspace(np.pi,2*np.pi,40); top=[(cx+rim*np.cos(a),ytop+ry+ry*np.sin(a)) for a in t]
    right=[(cx+rim,ytop+ry+9),(cx+rim-6,ytop+ry+22),(cx+rim+1,ytop+ry+36),(cx+rim+14,ytop+ry+58),(R-6,ysh-18),(R,ysh+8),(R,ysd),(R-7,ysd+16),(R-25,yb0-14),(cx+base,yb0+4)]
    t=np.linspace(0,np.pi,40); bot=[(cx+base*np.cos(a),yb0+8+rb*np.sin(a)) for a in t]
    left=[(cx-base,yb0+4),(L+25,yb0-14),(L+7,ysd+16),(L,ysd),(L,ysh+8),(L+6,ysh-18),(cx-rim-14,ytop+ry+58),(cx-rim-1,ytop+ry+36),(cx-rim+6,ytop+ry+22),(cx-rim,ytop+ry+9)]
    return top+right+bot+left
O={}
O['sw-can']=(c1,can(258.5,169,41,24,(60,457.5),148,820,874,0,164,26))
O['sw-can-sparkling']=(c2,can(252.5,172.5,37,25,(42.5,462.5),150,828,868,0,168,28))
O['sw-pack']=(b1,[(35,71),(75,68),(215,66),(322,65.5),(420,66),(590,68),(709,71),(711.5,76),(710,546),(322,606),(312,606),(38,547),(34,543)])
O['sw-pack-sparkling']=(b2,None)
for k,(im,p) in O.items():
    if p is None:
        # the note bar of the brochure covers the foot of the coconut: its left half, mirrored, completes it
        cx=664; w=128; f=im.copy()
        # the note bar hides the foot of the coconut: its visible left side is widened to the middle and mirrored
        Lh=im[:,cx-w:626]; Lw=cv2.resize(Lh,(w+1,im.shape[0]),interpolation=cv2.INTER_CUBIC); yy=np.arange(im.shape[0]); kl=np.clip((yy-556)/14,0,1)[:,None,None]
        half=im[:,cx-w:cx+1]*(1-kl)+Lw*kl; gn=im[535:560,cx+8:cx+100].mean((0,1))/im[535:560,cx-100:cx-8].mean((0,1)); xr=np.clip(np.arange(w+1)/60,0,1)[None,:,None]; fade=np.clip(1-(yy-560)/50,0,1)[:,None,None]
        mir=half[:,::-1]*(1+(gn-1)*xr*fade); k0=np.clip((yy-532)/26,0,1)[:,None,None]
        f[:,cx-w:cx+1]=half; f[:,cx:cx+w+1]=im[:,cx:cx+w+1]*(1-k0)+mir*k0
        im=f; box=poly(im.shape,[(37,63),(40,60),(180,49),(330,43),(400,42),(560,49),(716,59),(720,63),(719,560),(560,585),(316,616),(306,617),(40,549),(37,545)]); co=np.zeros((im.shape[0]*4,im.shape[1]*4),'uint8')
        cv2.ellipse(co,(664*4,int(512*4)),(int(123.5*4),int(126*4)),0,0,360,255,-1); co=cv2.GaussianBlur(cv2.resize(co,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_AREA),(0,0),.9).astype('float32')/255; yy=np.arange(im.shape[0])[:,None]; wh=(im.min(2)>120)&(yy>530); ko=np.where(wh,0,(co>.5)).astype('uint8'); ko=cv2.morphologyEx(ko,cv2.MORPH_OPEN,np.ones((9,9))); ko=cv2.morphologyEx(ko,cv2.MORPH_CLOSE,np.ones((9,9))); co=np.where(yy>530,np.minimum(co,cv2.GaussianBlur(cv2.erode(ko,np.ones((3,3))).astype('float32'),(0,0),.9)),co); m=np.maximum(box,co)
    else:
        m=poly(im.shape,p)
        if 'can' in k:
            cx=258.5 if k=='sw-can' else 252.5; bgw=(im.min(2)>222).astype('uint8'); H,W=m.shape
            _,l=cv2.connectedComponents(((bgw>0)|(m<.05)).astype('uint8')); out=(l==l[H//2,5]); y=np.arange(H); band=((y>72)&(y<872))[:,None]
            left=np.where(out&band,0,m); left=np.minimum(m,cv2.GaussianBlur(cv2.erode(left,np.ones((3,3))),(0,0),.9)); hw=int(cx); m2=left.copy(); xs=np.arange(int(cx)+1,W); src=np.round(2*cx-xs).astype(int); ok=src>=0; m2[:,xs[ok]]=left[:,src[ok]]; m2[:,xs[~ok]]=0; m=np.minimum(m2,1)
    y,x=np.where(m>.5); x0,x1,y0,y1=x.min()-3,x.max()+4,max(0,y.min()-3),y.max()+4; x0=max(0,x0)
    P=im[y0:y1,x0:x1]; A=m[y0:y1,x0:x1]; cv2.imwrite(f'chk-{k}.png',P*A[...,None]+np.array([180,120,200.])*(1-A[...,None]))
    h,w=A.shape; s=min(930/h,690/w); W2,H2=round(w*s),round(h*s); q=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC; P=cv2.resize(P,(W2,H2),interpolation=q).clip(0,255); A=cv2.resize(A,(W2,H2),interpolation=q).clip(0,1)
    C=np.zeros((1200,900,3),'float32'); a=np.zeros((1200,900),'float32'); X=(900-W2)//2; Y=1116-H2
    sh=np.zeros((1200,900),'float32'); cv2.ellipse(sh,(450,1100 if 'can' in k else 1082),(int(W2*(.44 if 'can' in k else .49)),14 if 'can' in k else 24),0,0,360,1,-1); sh=cv2.GaussianBlur(sh,(0,0),14)*.42+cv2.GaussianBlur(sh,(0,0),4)*.25
    a[Y:Y+H2,X:X+W2]=A; C[Y:Y+H2,X:X+W2]=P; al=a+sh*(1-a); C=C*(a/np.maximum(al,1e-4))[...,None]+np.array([22,30,26.])*(1-a/np.maximum(al,1e-4))[...,None]
    r=np.dstack([C[...,::-1],al*255]).clip(0,255).round().astype('uint8'); i=Image.fromarray(r,'RGBA'); i.save(f'/home/claude/up/packs4/{k}-l.webp',quality=88,method=6); i.resize((540,720),3).save(f'/home/claude/up/packs4/{k}.webp',quality=86,method=6)
o=Image.new('RGB',(2000,700),(229,235,215))
for j,k in enumerate(O): i=Image.open(f'/home/claude/up/packs4/{k}-l.webp').resize((500,667),3); o.paste(i,(j*500,20),i)
o.save('all.png')
