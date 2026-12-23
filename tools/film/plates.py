# His own backgrounds, warped so the road runs straight, truck removed, then blurred along the direction of travel.
import cv2,numpy as np
P='/home/claude/tow-guys-/public/'
def box(a,L):  # circular box blur along U
    n=a.shape[1]; c=np.cumsum(np.concatenate([a,a,a],1),1,dtype=np.float64); i=np.arange(n)+n; return ((c[:,i+L//2]-c[:,i-L//2-1])/(L//2*2+1)).astype(np.float32)
def plate(src,masks,VP,out,V0,V1,L,road,sky=None,skyfrom=None,US=2,force=None):
    im=cv2.imread(P+src).astype(np.float32)/255; h,w=im.shape[:2]; m=np.ones((h,w),np.float32)
    for k in masks: m*=1-k
    m=cv2.erode(m,np.ones((15,15))); P0=VP[0]-w/2; Ua,Ub=P0*P0/VP[0],P0*P0/(VP[0]-w)
    W=int((Ub-Ua)/US); Hh=int(V1-V0); u=Ua+(np.arange(W)+.5)*US; v=V0+np.arange(Hh)+.5; UU,VV=np.meshgrid(u,v); p=P0*P0/UU; x=(VP[0]-p).astype(np.float32); y=(VP[1]+VV*p/P0).astype(np.float32)
    lin=im**2.2; T=cv2.remap(lin,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); M=cv2.remap(m,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); M[(y<2)|(y>h-3)]=0
    T=np.concatenate([T,T[:,::-1]],1); M=np.concatenate([M,M[:,::-1]],1); num=T*M[:,:,None]
    def nc(L): return np.dstack([box(num[:,:,i],L) for i in range(3)]),box(M,L)
    a,b=nc(L); a2,b2=nc(T.shape[1]//2*2-1); g=np.clip(b/ .25,0,1)[:,:,None]; far=a2/np.maximum(b2,1e-4)[:,:,None]; ok=b2[:,0]>.01
    # rows with nothing in them borrow the nearest row that has something
    idx=np.where(ok)[0]; near=idx[np.abs(np.arange(Hh)[:,None]-idx[None]).argmin(1)]; far=far[near]
    if force: k=int(force[2]-V0); f_=(v>force[0])&(v<force[1]); n_=int(f_.sum()); ii=np.abs((np.arange(n_)+150)%300-150)+k; far[f_]=far[ii.clip(0,Hh-1)]*np.array([.86,.82,.80],np.float32); far[v>=force[1]]*=np.array([.86,.82,.80],np.float32); g=g*np.where(f_,0,1)[:,None,None]
    R=a/np.maximum(b,1e-4)[:,:,None]*g+far*(1-g)
    if sky is not None:
        q=np.arange(Hh); top=int(-640-V0); q[:top]=np.clip(2*top-q[:top],0,Hh-1); R=R[q]
        k=np.clip((skyfrom[0]-v)/(skyfrom[0]-skyfrom[1]),0,1)[:,None,None]**1.2; R=R*(1-k)+np.array(sky,np.float32)[None,None,::-1]**2.2*k
    R=(R.clip(0,1)**(1/2.2)); np.save(out+'.npy',R); cv2.imwrite(out+'.png',(R*255).astype(np.uint8)); print(out,R.shape,'P0',P0,'U',Ua,Ub)
mk=lambda f:cv2.dilate(cv2.imread(f,0).astype(np.float32)/255,np.ones((9,9)))
import sys
def poly(p): z=np.zeros((1200,1600),np.float32); cv2.fillPoly(z,[np.array(p,np.int32)],1.); return z
if 'day' in sys.argv:
    im=cv2.imread(P+'images/tow1.jpg').astype(np.float32); b,g,r=im[:,:,0],im[:,:,1],im[:,:,2]; skym=((b>g*1.12)&(b>110)).astype(np.float32); skym[700:]=0; skym=cv2.dilate(skym,np.ones((13,13)))
    sh=poly([[140,800],[1400,650],[1400,770],[420,880],[150,880]])
    plate('images/tow1.jpg',[mk('b_tow1.png'),sh,skym],(3137,600),'plate_day',-1300,640,int(1812*.13),None,sky=(.33,.52,.80),skyfrom=(-760,-1450))
if 'night' in sys.argv:
    walk=poly([[-10,960],[200,945],[1190,855],[1610,815],[1610,1210],[-10,1210]]); amb=poly([[70,640],[330,640],[330,950],[70,950]]); sh=poly([[100,600],[1540,480],[1540,580],[1180,670],[480,770],[120,720]]); red=poly([[560,320],[1000,320],[1000,500],[560,500]])
    plate('images/hero-bg.jpg',[mk('b_night.png'),walk,amb,sh,red],(2350,440),'plate_night',-900,640,620,None)
    T=np.load('plate_night.npy')**2.2; Hh,W=T.shape[:2]; v=np.arange(Hh)-900+.5; rng=np.random.default_rng(22); up=np.clip((-v+60)/500,0,1)[:,None,None]
    T=T*(1-.55*up)*np.where(v<30,.62,.36)[:,None,None]; T[v>30]=T[v>30]*np.array([1.05,1,1.0],np.float32)
    def streak(vc,wd,col,amp,refl):   # lights going by, and their smear on the wet road
        L=np.zeros(W,np.float32)
        for _ in range(rng.integers(2,5)): a=rng.integers(0,W); l=rng.integers(160,620); L[(np.arange(l)+a)%W]+=np.hanning(l)**.35*rng.uniform(.5,1)
        L=L.clip(0,1.3)[None,:,None]; T[:]=T+np.exp(-((v-vc)/wd)**2)[:,None,None]*L*np.array(col[::-1],np.float32)*amp
        if refl: rv=60-vc*.9; T[:]=T+(np.exp(-((v-rv-60)/70)**2)*(v>55))[:,None,None]*L*np.array(col[::-1],np.float32)*amp*.075
    for vc,wd,c,amp in ((-300,2.2,(1,.86,.62),1.5),(-262,1.4,(1,.5,.15),1.1),(-205,3.0,(1,.93,.8),1.7),(-168,1.3,(.45,.7,1),1.0),(-120,2.0,(1,.42,.1),1.3),(-86,1.2,(1,.12,.08),1.4),(-60,2.6,(1,.85,.6),1.0),(-30,1.6,(1,.1,.06),1.3),(-340,1.0,(.6,.8,1),.8),(-12,1.2,(1,.9,.7),.9)): streak(vc,wd,c,amp,True)
    R=T.clip(0,1)**(1/2.2); np.save('plate_night.npy',R.astype(np.float32)); cv2.imwrite('plate_night.png',(R*255).astype(np.uint8))
if 'dig' in sys.argv:
    s=np.load('out/digshadow.npy'); road=poly([[-5,1215],[-5,1030],[1605,1030],[1605,1215]])
    plate('images/tow6.jpg',[mk('b_tow6.png'),cv2.dilate((s>.05).astype(np.float32),np.ones((21,21))),poly([[-5,770],[1605,770],[1605,1035],[-5,1035]])],(20000,655),'plate_dig',-760,560,300,None,force=(128,388,392))
