from PIL import Image
import os,sys
D='../../public/road/'; os.makedirs(D,exist_ok=True)
import numpy as np
def clean(im,lo=.075):
    '''The shadow catcher leaves a faint film over the whole frame: take it off.'''
    a=np.asarray(im.convert('RGBA')).astype('float32'); al=a[...,3]/255; lum=a[...,:3].max(-1)
    dark=np.clip((90-lum)/60,0,1); fixed=np.clip((al-lo)/(1-lo),0,1); H,W=al.shape
    x=np.minimum(np.arange(W),W-1-np.arange(W))[None]/(W*.05); y=np.minimum(np.arange(H),H-1-np.arange(H))[:,None]/(H*.03); e=np.minimum(x,y).clip(0,1)
    a[...,3]=(al*(1-dark)+fixed*e*dark)*255; return Image.fromarray(a.round().astype('uint8'))
def sv(im,name,q=82,aq=90): im.save(D+name+'.webp',quality=q,alpha_quality=aq,method=6); return os.path.getsize(D+name+'.webp')
tot=0
def has(n): return os.path.exists(f'out/{n}.png')
for n in ('cab','deck','chassis'):
    if has(n):
        i=Image.open(f'out/{n}.png')
        for w in (300,525): print(n,w,sv(i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) if w!=i.width else i,f'{n}-{w}'))
for n in ('shadow','shadow-deck'):
    if has(n): print(n,sv(clean(Image.open(f'out/{n}.png')),n,40,60))
for n in ('load-car','load-pickup','load-bike','load-bike-straps','load-digger','wrecker'):
    if has(n): print(n,sv(clean(Image.open(f'out/{n}.png')),n,80,85))
for n in ['p%d'%i for i in range(1,9)]+['fir1','fir2']:
    if has(n): print(n,sv(clean(Image.open(f'out/{n}.png')),n,74,70))
for n,q in (('asphalt',66),('concrete',55),('gravel',50),('grass',50)):
    i=Image.open(f'out/{n}.png'); print(n,sv(i,n,q))
w=Image.open('out/worn.png'); print('worn',sv(w,'worn',10,40))
