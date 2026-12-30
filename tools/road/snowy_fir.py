import sys,os; sys.path.insert(0,'.')
from kit import *; import truck,time
s=reset(); s.cycles.samples=56; M=truck.mats(); G=ground(); floor()
import random; R=random.Random(4)
def fir(name,H,seed):
    R.seed(seed); C=coll(name); mats=[mat('n%d'%i,c,.7,0,spec=.2) for i,c in enumerate(((.012,.032,.020),(.03,.055,.04),(.62,.66,.70),(.80,.83,.86)))]
    V=[[] for _ in mats];F=[[] for _ in mats]
    def quad(k,p,d,w,l,up):
        side=d.cross(up).normalized()*w; v=V[k]; i=len(v)
        v+= [p-side*.5,p+side*.5,p+d*l+side*.12,p+d*l-side*.12]; F[k].append((i,i+1,i+2,i+3))
    z=1.2; a0=0
    while z<H-.1:
        q=z/H; rad=(H*.235)*(1-q)**.85+.08; n=max(6,int(14*(1-q)+6)); a0+=R.random()*2
        for i in range(n):
            a=a0+2*math.pi*i/n+R.uniform(-.18,.18); L=rad*(R.uniform(.62,1.0) if R.random()<.45 else R.uniform(.9,1.16)); dr=Vector((math.cos(a),math.sin(a),0))
            steps=max(8,int(L/.055))
            for st in range(steps):
                t=(st+.5)/steps; p=dr*(L*t)+Vector((0,0,z-.32*L*t*t+.10*L*t)); wid=(.62*L*(1-t)**.75+.10)*R.uniform(.8,1.15)*.62
                for sd in (-1,1):
                    d=(dr*.75+Vector((-dr.y,dr.x,0))*sd*R.uniform(.7,1.2)+Vector((0,0,-.12+R.uniform(-.1,.12)))).normalized()
                    k=min(3,max(0,int(R.gauss(.6+2.3*t,.8)))); quad(k,p,d,.036+.022*R.random(),wid*R.uniform(.75,1.1),Vector((R.uniform(-.5,.5),R.uniform(-.5,.5),1)).normalized())
                quad(min(3,int(1+2*t)),p,dr,.12,.2,Vector((0,0,1)))
        z+=.16+.10*(1-q)
    for k,m in enumerate(mats):
        me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V[k]],[],F[k]); o=bpy.data.objects.new(name,me); C.objects.link(o); me.materials.append(m)
    cyl('trunk',(0,0,H*.45),.16,H*.9,mat('bark',(.05,.03,.02),.9),'Z',C)

fir('fir-snow',11,3); cam(110,-3.4,6.6,-4.6,6.6); show(['fir-snow']); G.hide_render=False; render('out/fir-snow.png'); print('FIR DONE')
