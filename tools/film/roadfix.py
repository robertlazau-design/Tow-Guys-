# Clean asphalt to the bottom of every road: photo edges and leftovers go, and the last rows
# fade to one tone so nothing streaks where the texture runs out.
import numpy as np, cv2, os
from PIL import Image
O='/home/claude/tow-guys-/public/film/'
CLEAN={'day':(1178,1252,1400),'dig':(1105,1204,1400),'night':(1010,1100,1200)}
for n,(a,b,R) in CLEAN.items():
    T=np.load(f'plate_{n}0.npy').astype(np.float32); k=T.shape[0]/R; a,b=int(a*k),int(b*k); L=b-a
    out=T.copy()
    r=np.arange(b,T.shape[0]); f=(r-b)%(2*L); src=np.where(f<L,b-1-f,a+(f-L)); fill=T[src]
    # wrap-around blur along the direction of travel
    w=T.shape[1]//3|1; tri=np.concatenate([fill,fill,fill],1); tri=cv2.blur(tri,(w,5)); fill=0.35*fill+0.65*tri[:,T.shape[1]:2*T.shape[1]]
    out[b:]=fill
    s=cv2.GaussianBlur(out,(1,41),0); m=np.clip(1-np.abs(np.arange(T.shape[0])-b)/30,0,1)[:,None,None]; out=out*(1-m)+s*m
    end=np.clip((np.arange(T.shape[0])-(T.shape[0]-0.10*T.shape[0]))/(0.09*T.shape[0]),0,1)[:,None,None]
    out=out*(1-end)+out.mean(1,keepdims=True)*end
    np.save(f'plate_{n}.npy',out.astype(np.float32)); print(n,T.shape,out[-1].std(0))
# Night: keep falling off into the dark below the lights. Dig: one continuous sky, deeper blue as it goes up.
T=np.load('plate_night.npy'); b=int(1050*T.shape[0]/1200); r=np.clip((np.arange(T.shape[0])-b)/(T.shape[0]-b),0,1)[:,None,None]; T=T*(1-0.5*r); np.save('plate_night.npy',T.astype(np.float32))
T=np.load('plate_dig.npy'); rows=T.mean((1,2)); y0=230; k=np.arange(T.shape[0])
base=T[y0:y0+30].mean((0,1)); up=np.clip((y0-k)/y0,0,1)[:,None,None]; sky=base*(1-up*np.array([0.10,0.20,0.30]))
m=np.clip((y0+110-k)/110,0,1)[:,None,None]; m=m*m*(3-2*m); T=T*(1-m)+sky*m; np.save('plate_dig.npy',T.astype(np.float32))
