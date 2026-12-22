import torch,spandrel,numpy as np,time,sys,cv2
from PIL import Image
torch.set_num_threads(2)
P='/home/claude/base/images/products/'
def load(n): return spandrel.ModelLoader(device='cpu').load_from_file(n).model.eval()
def run(m,im):
    x=torch.from_numpy(np.asarray(im.convert('RGB')).copy()).permute(2,0,1)[None].float()/255
    with torch.inference_mode(): y=m(x)
    return Image.fromarray((y[0].clamp(0,1).permute(1,2,0).numpy()*255).round().astype('uint8'))
if __name__=='__main__':
    ms={'gen':load('realesr-general-x4v3.pth'),'plus':load('RealESRGAN_x4plus.pth')}
    rows=[]
    for n in ['harduf-000','drb-001','hasade-037','lm-011']:
        im=Image.open(P+n+'.webp').convert('RGB'); r=[im.resize((im.width*4,im.height*4),3)]
        for k,m in ms.items():
            t=time.time(); r.append(run(m,im)); print(n,k,round(time.time()-t,1))
        w,h=r[0].size; rows.append([i.crop((int(w*.1),int(h*.3),int(w*.1)+640,int(h*.3)+420)) for i in r])
    S=Image.new('RGB',(1920,1680))
    for j,r in enumerate(rows):
        for i,m in enumerate(r): S.paste(m,(i*640,j*420))
    S.save('/tmp/dx/cmp.jpg',quality=92)
