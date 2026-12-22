import torch,numpy as np,cv2,time,sys,glob,os
from PIL import Image
import onnxruntime as ort
from sr import load,run,P
gen=load('realesr-general-x4v3.pth')
VAR=60
def bp(lr,sr,scale):
    """keep the enhanced picture faithful to the original: back-projection + fall back where the model invented detail"""
    L=np.asarray(lr).astype('float32'); S=np.asarray(sr).astype('float32'); h,w=L.shape[:2]
    H,W=S.shape[:2]
    up=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); dn=lambda a:cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
    e0=np.abs(dn(S)-L).mean(2); e0=cv2.GaussianBlur(e0,(0,0),2.0)
    B=up(L); B=np.clip(B+.9*(B-cv2.GaussianBlur(B,(0,0),2.6)),0,255)
    # fine text = many strong alternations at the 1-2px scale in the source
    g=cv2.cvtColor(L.astype('uint8'),cv2.COLOR_RGB2GRAY).astype('float32')
    hf=cv2.GaussianBlur(np.abs(g-cv2.GaussianBlur(g,(0,0),1.0)),(0,0),2.5)
    m=cv2.GaussianBlur(g,(0,0),3); sd=np.sqrt(np.maximum(cv2.GaussianBlur(g*g,(0,0),3)-m*m,0))
    fine=cv2.GaussianBlur(np.abs(cv2.Laplacian(g,cv2.CV_32F)),(0,0),2.5)/(sd+5)
    bp.fine=fine; bp.e0=e0
    wt=np.clip((1.15-fine)/.55,0,1)*np.clip((32-e0)/14,0,1); wt=np.clip(wt,.2,1); wt=cv2.GaussianBlur(up(wt),(0,0),4)[...,None]
    S=np.clip(S+up(cv2.GaussianBlur(L-dn(S),(0,0),1.2)),0,255)
    bp.wt=wt
    return np.clip(S*wt+B*(1-wt),0,255).astype('uint8')
