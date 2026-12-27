# Flat ground that repeats: river water, snow, gravel shoulder. Drawn from noise that wraps, so tiles never show a seam.
import numpy as np
from PIL import Image
rng=np.random.default_rng(7)
def spec(n,f):
    k=np.fft.fftfreq(n)*n; kx,ky=np.meshgrid(k,k); K=np.hypot(kx,ky); K[0,0]=1
    z=np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*f(kx,ky,K)).real; return (z-z.mean())/z.std()
D='../../public/road/'
n=640
# water: small wind waves crossing the frame, lit from the upper left, over a slow dark/light drift
w=spec(n,lambda x,y,K: K**-1.9*np.exp(-(K/70)**2)*(K>5)*(.25+(np.abs(y)/K)**2)); gx=np.roll(w,-1,1)-np.roll(w,1,1); gy=np.roll(w,-1,0)-np.roll(w,1,0)
s=-(gx*.5+gy); s/=s.std(); drift=spec(n,lambda x,y,K: K**-2.2*(K<9)*(K>.5))
base=np.array([25,52,74],float); hi=np.clip(s-1.25,0,2.5)/2.5; v=base[None,None]*(1+.10*s[...,None]+.07*drift[...,None])+hi[...,None]*np.array([66,80,88])
Image.fromarray(np.clip(v,0,255).astype('uint8')).save(D+'water.webp',quality=52,method=6)
# snow: soft drifts and a little sparkle
w=spec(n,lambda x,y,K: K**-2.0*(K>1.5)); gx=np.roll(w,-1,1)-np.roll(w,1,1); gy=np.roll(w,-1,0)-np.roll(w,1,0); s=(gx+gy*.6); s/=s.std()
v=np.array([232,236,240.])[None,None]+(s[...,None]*np.array([5,4.4,3.6])); v+=np.clip(rng.standard_normal((n,n))-3.1,0,1)[...,None]*30
Image.fromarray(np.clip(v,0,255).astype('uint8')).save(D+'snow.webp',quality=56,method=6)
# an edge for snow: soft and uneven, repeats across (white where snow is, clear above)
E=128; x=np.arange(n); f=np.fft.ifft(np.fft.fft(rng.standard_normal(n))*np.where((np.abs(np.fft.fftfreq(n)*n)>0)&(np.abs(np.fft.fftfreq(n)*n)<22),1/np.maximum(1,np.abs(np.fft.fftfreq(n)*n))**.8,0)).real; f/=f.std()
y=np.arange(E)[:,None]; top=(E*.5+f*17)[None]; a=np.clip((y-top)/2.2+.5,0,1); im=np.zeros((E,n,4)); im[...,:3]=(232,236,240); sh=np.clip(1-np.abs(y-top-3)/9,0,1)*(y>top); im[...,:3]-=sh[...,None]*np.array([34,28,20]); im[...,3]=a*255
Image.fromarray(im.clip(0,255).astype('uint8')).save(D+'snow-edge.webp',quality=70,method=6)
import os; print({k:os.path.getsize(D+k+'.webp') for k in ('water','snow','snow-edge')})
# headlight beams: two soft cones on the road ahead (9 m by 11.2 m)
W,H=240,300; yy,xx=np.mgrid[0:H,0:W]; X=(xx/W-.5)*9; Y=yy/H*11.2; a=np.zeros((H,W))
for hx in (-.78,.78):
    d=np.maximum(Y,.02); c=(X-hx-.04*np.sign(hx)*Y)/(.30+.34*d); a+=np.exp(-c**4*1.1)*np.exp(-d/4.6)*np.clip(d/.35,0,1)
a*=.62*np.clip((11.2-Y)/4,0,1); im=np.zeros((H,W,4)); im[...,:3]=(255,240,205); im[...,3]=np.clip(a,0,.95)*255
Image.fromarray(im.astype('uint8')).save(D+'beams.webp',quality=40,alpha_quality=100,method=6); print('beams',os.path.getsize(D+'beams.webp'))
