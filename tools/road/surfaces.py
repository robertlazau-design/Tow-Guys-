# The road and its shoulder, drawn from noise that wraps, so a tile never shows a seam.
#   road.webp    pale concrete, brushed across the lane the way road crews finish it (shown at 420 px)
#   gravel.webp  the crushed rock beside it, on wide screens only (shown at 250 px)
import os
import numpy as np
from PIL import Image
D='../../public/road/'
def band(n,seed,f):
    r=np.random.default_rng(seed); k=np.fft.fftfreq(n)*n; kx,ky=np.meshgrid(k,k); K=np.hypot(kx,ky); K[0,0]=1
    z=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*f(kx,ky,K)).real; return (z-z.mean())/z.std()
def save(rgb,name,q): Image.fromarray(np.clip(rgb,0,255).astype('uint8')).save(D+name+'.webp',quality=q,method=6); print(name,os.path.getsize(D+name+'.webp'))
n=640
sand=band(n,1,lambda x,y,K: (K>70)*np.exp(-(K/230)**2))
tine=band(n,3,lambda x,y,K: np.exp(-(x/12)**2)*(np.abs(y)>50)*np.exp(-(y/180)**2))
mott=band(n,4,lambda x,y,K: K**-1.0*(K>9)*(K<60))
pits=band(n,5,lambda x,y,K: (K>40)*np.exp(-(K/130)**2)); chip=band(n,6,lambda x,y,K: (K>50)*np.exp(-(K/150)**2))
g=sand*4.6+tine*3.4+mott*1.0-np.clip(pits-2.6,0,1)*46-np.clip(chip-2.6,0,1)*26+np.clip(np.roll(chip,(3,3),(0,1))-2.8,0,1)*20
save(np.stack([v+g for v in (203.4,204.2,199.2)],-1),'road',72)

def stones(n,cell,seed,squash=1.0):
    """Broken rock: each stone a flat face tipped its own way, with a dark gap round it."""
    r=np.random.default_rng(seed); g=n//cell; px=(np.arange(g)[None,:]+r.random((g,g)))*cell; py=(np.arange(g)[:,None]+r.random((g,g)))*cell
    val=r.normal(size=(g,g)); ax=r.normal(size=(g,g)); ay=r.normal(size=(g,g)); Y,X=np.mgrid[0:n,0:n]; b1=np.full((n,n),1e9); b2=b1.copy(); v=np.zeros((n,n)); ci,cj=Y//cell,X//cell
    for di in range(-2,3):
        for dj in range(-2,3):
            i,j=ci+di,cj+dj; ii,jj=i%g,j%g; dx=px[ii,jj]+(j-jj)*cell-X; dy=py[ii,jj]+(i-ii)*cell-Y; d=np.sqrt(dx*dx+dy*dy)
            m=d<b1; b2=np.where(m,b1,np.minimum(b2,d)); v=np.where(m,val[ii,jj]*9-(dx*ax[ii,jj]+dy*ay[ii,jj])*.9,v); b1=np.where(m,d,b1)
    return v,b2-b1
n=400; warp=[band(n,q,lambda x,y,K: (K>30)*np.exp(-(K/80)**2))*1.1 for q in (21,22)]
v,e=stones(n,8,11); v2,e2=stones(n,5,12); big=band(n,13,lambda x,y,K: (K>20)*np.exp(-(K/45)**2))>.9
iy,ix=np.mgrid[0:n,0:n]; at=((iy+warp[0].round().astype(int))%n,(ix+warp[1].round().astype(int))%n)
v,e=(np.where(big,p,q)[at] for p,q in ((v*1.2,v2*.8),(e*.8,e2*1.3))); lit=np.clip(e/2.2,0,1)
g=v*lit*.8-(1-lit)*24+band(n,14,lambda x,y,K: K>90)*5+band(n,15,lambda x,y,K: (K>4)*np.exp(-(K/18)**2))*1.4
save(np.stack([q+g for q in (174,174,167)],-1),'gravel',44)
