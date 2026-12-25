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
# concrete deck
v,e=stones(n,4,5,1.0); c=176+fft_noise(n,2,14,6)*1.5+fft_noise(n,20,90,7)*3+v*2.2*e-(rng.random((n,n))>.9985)*60+rng.normal(size=(n,n))*2
Image.fromarray(np.clip(np.stack([c*.995,c,c*.985],-1),0,255).astype('uint8')).save('out/concrete.png')
# gravel yard
v,e=stones(n,9,8,.85); v3,e3=stones(n,17,9,.6); g=128+v*17*e**.4-(1-e)**1.5*62+(v3>.9)*e3*36+fft_noise(n,2,10,10)*5+rng.normal(size=(n,n))*3
Image.fromarray(np.clip(np.stack([g*1.03,g*1.0,g*.95],-1),0,255).astype('uint8')).save('out/gravel.png')
# grass verge
gr=np.zeros((n,n)); 
for s,k in ((11,.6),(12,.8),(13,1)): gr+=k*np.roll(fft_noise(n,30,170,s),s,0)
gr+=fft_noise(n,2,12,14)*1.6; gr=gr/gr.std()
Image.fromarray(np.clip(np.stack([52+gr*10,62+gr*11,38+gr*8],-1),0,255).astype('uint8')).save('out/grass.png')
# worn paint: an alpha tile. Mostly solid, chipped where tires have been
w=fft_noise(n,20,120,21)*.55+fft_noise(n,3,16,22)*.75+fft_noise(n,80,300,23)*.5
al=np.clip((w+2.15)/.55,0,1); al=.10+.90*al; al*=np.clip(.965+.03*fft_noise(n,60,250,24),0,1)
print('paint mean alpha',al.mean())
m=np.zeros((n,n,4),'uint8'); m[...,3]=np.clip(al*255,0,255); Image.fromarray(m).save('out/worn.png')
