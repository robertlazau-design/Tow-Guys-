import cv2,numpy as np,os
from PIL import Image
O='/home/claude/tow-guys-/public/film/'; os.makedirs(O,exist_ok=True)
def rgba(p):
    if p.endswith('.npy'): a=np.load(p).astype(np.float32); return Image.fromarray((a[:,:,[2,1,0,3]]*255).round().clip(0,255).astype(np.uint8),'RGBA')
    return Image.open(p).convert('RGBA')
def put(p,name,ws,q=80,aq=85,crop=None):
    im=rgba(p); im=im.crop(crop) if crop else im
    for w in ws:
        # premultiplied resize keeps edges clean
        a=np.asarray(im).astype(np.float32)/255; a[:,:,:3]*=a[:,:,3:]; h=round(im.height*w/im.width); b=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA) if w<im.width else a; b=b.copy(); b[:,:,:3]/=np.maximum(b[:,:,3:],1e-4)
        Image.fromarray((b.clip(0,1)*255).round().astype(np.uint8),'RGBA').save(f'{O}{name}-{w}.webp',quality=q,alpha_quality=aq,method=6); print(name,w,b.shape[:2],os.path.getsize(f'{O}{name}-{w}.webp')//1024,'KB')
put('out/truck22.npy','truck22',[2600,1500],q=78)
put('out/suv.npy','suv',[1340,780],q=78,crop=(1120,0,2460,540))     # photo box 680,390 .. 1350,660
put('out/number.png','number',[1560,860],q=82)
put('out/tower.png','tower',[1320,760],q=82)
put('out/dig.npy','dig',[2600,1500],q=76); put('out/night.npy','night',[2600,1500],q=76)
s=np.asarray(rgba('out/digshadow.npy' if False else 'out/digshadow.png')); Image.fromarray(s).resize((800,145)).save(O+'dig-shadow.webp',quality=60,method=6)
# wrecker for the property managers poster
i=cv2.cvtColor(cv2.imread('/home/claude/tow-guys-/public/images/tow5.jpg'),cv2.COLOR_BGR2RGB); m=cv2.imread('b_tow5.png',0)
from pymatting import estimate_foreground_ml
f=estimate_foreground_ml(i.astype(np.float64)/255,m.astype(np.float64)/255); ys,xs=np.where(m>40); bx=(xs.min(),ys.min(),xs.max()+1,ys.max()+1); w=np.dstack([(f*255).clip(0,255).astype(np.uint8),m])[bx[1]:bx[3],bx[0]:bx[2]]; print('wrecker box',bx)
Image.fromarray(w,'RGBA').save('out/wrecker.png'); put('out/wrecker.png','wrecker',[w.shape[1],900],q=80)
# streaming textures (one repeat across), and first-paint stills in photo coordinates
for n,VP,V0 in (('day',(3137,600),-1300),('dig',(20000,655),-760),('night',(2350,440),-900)):
    T=np.load(f'plate_{n}.npy').astype(np.float32); t=cv2.resize(T,(1024,1400 if n!='night' else 1200),interpolation=cv2.INTER_AREA); Image.fromarray((t[:,:,::-1]*255).clip(0,255).astype(np.uint8)).save(f'{O}road-{n}.webp',quality=74,method=6)
    P0=VP[0]-800; Ua=P0*P0/VP[0]; x,y=np.meshgrid(np.arange(880)*2.5-300+1.25,np.arange(840)*2.5-700+1.25); p=VP[0]-x; U=P0*P0/p; V=(y-VP[1])*P0/p
    o=cv2.remap(T,(((U-Ua)/2+150)%T.shape[1]).astype(np.float32),(V-V0).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); Image.fromarray((o[:,:,::-1]*255).clip(0,255).astype(np.uint8)).save(f'{O}still-{n}.webp',quality=58,method=6)
    print(n,'tex',T.shape,os.path.getsize(f'{O}road-{n}.webp')//1024,'KB still',os.path.getsize(f'{O}still-{n}.webp')//1024,'KB')
