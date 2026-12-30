from PIL import Image
import os,sys
D='../../public/road/'; os.makedirs(D,exist_ok=True)
import numpy as np
def clean(im,lo=.075,tall=False,flat=False):
    '''The shadow catcher leaves a faint film over the whole frame: take it off.'''
    a=np.asarray(im.convert('RGBA')).astype('float32'); al=a[...,3]/255; lum=a[...,:3].max(-1)
    dark=np.clip((90-lum)/60,0,1); fixed=np.clip((al-lo)/(1-lo),0,1); fixed=np.where(al<.985,fixed*.84,1)
    if flat: t=np.clip((al-.22)/.40,0,1); fixed=np.where(al<.985,t*t*(3-2*t)*.50,1); dark=np.clip((12-lum)/8,0,1)   # one even tone, so compression can't slice it into rings
    H,W=al.shape
    x=np.minimum(np.arange(W),W-1-np.arange(W))[None]/(W*.05); y=np.minimum(np.arange(H),H-1-np.arange(H))[:,None]/(H*.03); e=(x if tall else np.minimum(x,y)).clip(0,1)
    a[...,3]=(al*(1-dark)+fixed*e*dark)*255; return Image.fromarray(a.round().astype('uint8'))
def sv(im,name,q=82,aq=90): im.save(D+name+'.webp',quality=q,alpha_quality=aq,method=6); return os.path.getsize(D+name+'.webp')
def fit(im,w): return im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
def has(n): return os.path.exists(f'out/{n}.png')
for n in ('cab','deck','chassis'):
    if has(n):
        i=Image.open(f'out/{n}.png')
        for w in (300,525): print(n,w,sv(i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) if w!=i.width else i,f'{n}-{w}'))
for n in ('shadow','shadow-deck'):
    if has(n): print(n,sv(clean(Image.open(f'out/{n}.png'),.20),n,40,80))   # .20: only the sun's shadow, not the haze round it
for n in ('load-car','load-pickup','load-bike','load-bike-straps','load-digger','wrecker'):
    if has(n): print(n,sv(clean(Image.open(f'out/{n}.png')),n,80,85))
from PIL import ImageEnhance
# parked cars stay in the background: most of their color taken out, so Truck 22 is the one that has any
for n in ['p%d'%i for i in range(1,9)]:
    if has(n): print(n,sv(ImageEnhance.Color(clean(Image.open(f'out/{n}.png'))).enhance(.22),n,74,70))
for n in ('fir1','fir2'):
    if has(n): print(n,sv(ImageEnhance.Color(fit(clean(Image.open(f'out/{n}.png'),flat=True),{'fir1':840,'fir2':672}[n])).enhance(.72),n,50,72))
for n in ('hoodup','flat','police','wreck','junk','classic','cone'):
    if has(n): print(n,sv(clean(Image.open(f'out/{n}.png')),n,*((60,45) if n=='junk' else (78,80))))
for n in ('jump','lockout','fuel','ditch','boxtruck','load-suv','load-low','load-junk','boat'):
    if has(n): print(n,sv(ImageEnhance.Color(clean(Image.open(f'out/{n}.png'))).enhance(.45 if n=='fuel' else 1),n,*((64,50) if n=='ditch' else (78,80))))
if has('bank'): print('bank',sv(Image.open('out/bank.png'),'bank',70,70))
for n in ('wall','rail-side'):
    if has(n): print(n,sv(clean(Image.open(f'out/{n}.png'),tall=True),n,74,75))
if has('truss'): print('truss',sv(Image.open('out/truss.png'),'truss',74,80))
if has('nursery'): print('nursery',sv(ImageEnhance.Color(Image.open('out/nursery.png').convert('RGB')).enhance(.66),'nursery',62))
if has('fir-snow'): print('fir-snow',sv(fit(clean(Image.open('out/fir-snow.png'),flat=True),700),'fir-snow',52,70))
if has('rail'): print('rail',sv(Image.open('out/rail.png').convert('RGB'),'rail',74))
