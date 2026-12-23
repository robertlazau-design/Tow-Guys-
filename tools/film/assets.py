import cv2,numpy as np,os,sys
from pymatting import estimate_foreground_ml
P='/home/claude/tow-guys-/public/'; os.makedirs('out',exist_ok=True)
ss=lambda a,lo,hi:(lambda t:t*t*(3-2*t))(np.clip((a-lo)/(hi-lo),0,1))
def spin(img,c,r,deg,inner=0.0):
    """rotational blur inside an ellipse; the light on the wheel stays put, like a real spinning wheel"""
    cx,cy=c; rx,ry=r; N=int(2*np.pi*max(r)); R=int(max(r)); th=np.linspace(0,2*np.pi,N,endpoint=False); rr=np.linspace(0,1,R)
    T,Q=np.meshgrid(th,rr); pol=cv2.remap(img,(cx+Q*rx*np.cos(T)).astype(np.float32),(cy+Q*ry*np.sin(T)).astype(np.float32),cv2.INTER_LINEAR)
    k=int(N*deg/360)|1; e=np.concatenate([pol[:,-k:],pol,pol[:,:k]],1); e=cv2.blur(e,(k,1)); e=cv2.blur(e,(max(3,k//4)|1,1)); pol=e[:,k:-k]
    h,w=img.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); X,Y=(x-cx)/rx,(y-cy)/ry; q=np.hypot(X,Y); t=(np.arctan2(Y,X)%(2*np.pi))/(2*np.pi)*N
    polw=np.concatenate([pol,pol[:,:2]],1); b=cv2.remap(polw,t.astype(np.float32),(q*(R-1)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); b=b if b.ndim==3 else b[:,:,None]
    m=(1-ss(q,.965,1.0))[:,:,None]; return img*(1-m)+b*m
def sprite(up,box,alpha,wheels,name,shadow=None,grade=None,under=None):
    im=cv2.imread(up).astype(np.float32)/255; x0,y0,x1,y1=box; a=cv2.resize(alpha[y0:y1,x0:x1],(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1); a=ss(a,.22,.8).astype(np.float32)
    fg=estimate_foreground_ml(im.astype(np.float64),a.astype(np.float64)).astype(np.float32).clip(0,1)
    for (cx,cy),(rx,ry),d in wheels: fg=spin(fg,((cx-x0)*2,(cy-y0)*2),(rx*2,ry*2),d)
    if grade is not None: fg=grade(fg)
    fg=fg.clip(0,1); col,al=fg,a
    if shadow is not None:
        s=cv2.resize(shadow[y0:y1,x0:x1],(im.shape[1],im.shape[0]))[:,:]; al=a+s*(1-a); col=fg*(a/np.maximum(al,1e-4))[:,:,None]
    if under is not None: pass
    o=np.dstack([col.clip(0,1),al]); np.save(f'out/{name}.npy',o.astype(np.float16)); cv2.imwrite(f'out/{name}.png',(o*255).round().astype(np.uint8)); print(name,o.shape)
def blurpoly(p,s,k): z=np.zeros((1200,1600),np.float32); cv2.fillPoly(z,[np.array(p,np.int32)],1.); return cv2.GaussianBlur(z,(0,0),s)*k
def pop(f):  # a little more contrast and depth
    l=f.mean(2,keepdims=True); c=f+(f-l)*.06; return c-(c*(1-c)*(1-2*c))*.35
at=np.load('alpha_truck.npy'); asv=np.load('alpha_suv.npy')
which=sys.argv[1:]
if 'day' in which:
    sh=np.maximum(blurpoly([[185,842],[430,856],[1180,786],[1375,742],[1330,718],[600,770],[200,800]],13,.86),blurpoly([[235,838],[318,860],[402,842],[1170,783],[1165,760],[430,800]],6,.7))
    sprite('u_tow1.png',(120,390,1420,870),at,[((317.5,779),(87.5,79.5),44),((1115.5,732),(51,52.5),44)],'truck22',sh,pop)
    sprite('u_tow1.png',(120,390,1420,870),asv,[],'suv',None,pop)
if 'night' in which:
    n=cv2.imread('b_night.png',0).astype(np.float32)/255
    sh=np.maximum(blurpoly([[110,650],[250,735],[480,745],[1160,640],[1500,560],[1480,545],[900,585],[400,640]],14,.8),blurpoly([[290,735],[384,750],[480,735],[1155,630],[1100,600]],6,.6))
    sprite('u_night.png',(70,270,1560,920),n,[((384.5,653),(103,93),40),((1108,573),(52,60),40),((1478,543),(18,22),60),((1517,534),(17,22),60)],'night',sh)
if 'dig' in which:
    n=cv2.imread('b_tow6.png',0).astype(np.float32)/255
    im=cv2.imread(P+'images/tow6.jpg').astype(np.float32)/255; L=cv2.GaussianBlur(im.mean(2),(0,0),2); ref=.47
    s=np.clip(1-(L/ref),0,1); yy,xx=np.mgrid[0:1200,0:1600]; s=s*ss(yy.astype(np.float32),770,840)*(1-ss(yy.astype(np.float32),1000,1040)); s=cv2.GaussianBlur(s,(0,0),3)*.95; s[:, :22]*=0; s[:,22:230]*=np.linspace(0,1,208)**1.5
    def g(f): f=f**.86; return pop(f)
    sprite('u_tow6.png',(20,340,1596,910),n,[((146,828),(77.5,70.5),44),((1031,813),(78.5,75.5),44)],'dig',None,g)
    q=np.zeros((1200,1600,4),np.uint8); q[:,:,3]=(s*255*.92).astype(np.uint8); cv2.imwrite('out/digshadow.png',q[760:1050,0:1600]); np.save('out/digshadow4.npy',q[760:1050].astype(np.float32)/255)
    np.save('out/digshadow.npy',s)
