import numpy as np
from PIL import Image
rng=np.random.default_rng(7)
def fft_noise(n,lo,hi,seed):
    r=np.random.default_rng(seed); f=np.fft.fft2(r.normal(size=(n,n))); k=np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n))
    f*=np.exp(-(k/hi)**2)*(1-np.exp(-(k/max(lo,1e-6))**2)); x=np.real(np.fft.ifft2(f)); return x/x.std()
def stones(n,cell,seed,rad):
    """Tileable crushed stone: distance to jittered points, each stone its own grey."""
    r=np.random.default_rng(seed); g=n//cell; px=(np.arange(g)[None,:]+r.random((g,g)))*cell; py=(np.arange(g)[:,None]+r.random((g,g)))*cell; val=r.normal(size=(g,g))
    Y,X=np.mgrid[0:n,0:n]; best=np.full((n,n),1e9); v=np.zeros((n,n)); ci,cj=Y//cell,X//cell
    for di in (-1,0,1):
        for dj in (-1,0,1):
            i,j=(ci+di),(cj+dj); ii,jj=i%g,j%g; dx=px[ii,jj]+(j-jj)*cell-X; dy=py[ii,jj]+(i-ii)*cell-Y; d=dx*dx+dy*dy; m=d<best; best[m]=d[m]; v[m]=val[ii,jj][m]
    d=np.sqrt(best); return v,np.clip(1-d/(cell*rad),0,1)
import os; os.makedirs('out',exist_ok=True)
n=640
v,e=stones(n,5,1,.95); v2,e2=stones(n,11,2,.55)
a=48+ v*5.5*e**.5 - (1-e)*9 + (v2>1.0)*e2*26 + fft_noise(n,2,9,3)*1.0+fft_noise(n,10,60,4)*1.2+rng.normal(size=(n,n))*2.2
rgb=np.stack([a*1.0,a*1.015,a*1.03],-1)
Image.fromarray(np.clip(rgb,0,255).astype('uint8')).save('out/asphalt.png')
# the road: the stones tinted pale, tiling every 640 px
x=np.asarray(Image.open('out/asphalt.png').convert('L')).astype(float); grain=(x-x.mean())/x.std()
x=np.stack([np.clip(v+grain*7.5*(.6+.4*v/200),0,255) for v in (203,204,199)],-1).astype('uint8')
Image.fromarray(x).save('../../public/road/road.webp',quality=62,method=6)
