import sys,json,os; sys.path.insert(0,'.')
from kit import *; import truck,cars,time
os.makedirs('out',exist_ok=True)
s=reset(); s.cycles.samples=80
M=truck.mats(); G=ground(); floor()
G.hide_render=True
meta={}
def shot(name,ppm,x0,x1,v0,v1,vis,cast=(),shadow=False,only_shadow=False):
    if os.path.exists(f'out/{name}.png'): return
    t=time.time(); cam(ppm,x0,x1,v0,v1); show(vis,cast); G.hide_render=not shadow
    render(f'out/{name}.png'); print(name,round(time.time()-t),flush=True)
truck.build(M)
shot('cab',150,-1.75,1.75,-1.05,8.75,['cab'],['deck','chassis'])
shot('deck',150,-1.75,1.75,-1.05,8.75,['deck'],['cab','chassis'])
shot('chassis',150,-1.75,1.75,-1.05,8.75,['chassis'],['cab'])
s.cycles.samples=40
shot('shadow',50,-2.6,4.2,-2.4,8.8,[],['cab','deck','chassis'],shadow=True)
shot('shadow-deck',50,-2.6,4.2,-2.4,8.8,[],['deck'],shadow=True)
s.cycles.samples=72
c=cars.sedan('car',(.50,.52,.545),M,.7); shot('load-car',150,-1.35,2.35,-2.95,2.75,['car'],shadow=True)
c=cars.pickup('pickup',M); shot('load-pickup',150,-1.5,2.8,-1.9,5.8,['pickup'],shadow=True)
c=cars.bike('bike',M); straps=coll('straps')
for o in list(c.objects):
    if o.name.startswith('strap'): c.objects.unlink(o); straps.objects.link(o)
shot('load-bike',150,-1.25,1.9,-1.6,1.9,['bike'],shadow=True); shot('load-bike-straps',150,-1.25,1.9,-1.6,1.9,['straps'])
c=cars.digger('digger',M); shot('load-digger',150,-1.3,3.0,-1.7,3.9,['digger'],shadow=True)
c=cars.wrecker('wrecker',M); shot('wrecker',130,-1.55,2.8,-1.9,7.4,['wrecker'],shadow=True)
s.cycles.samples=48
for n,k,col,met,rot in (('p1','sedan',(.16,.012,.02),.5,0),('p2','suv',(.03,.032,.035),.5,1),('p3','suv',(.55,.56,.57),.1,0),('p4','sedan',(.02,.075,.055),.5,1),('p5','sedan',(.33,.27,.18),.5,1),('p6','sedan',(.05,.10,.20),.5,0),('p7','suv',(.16,.17,.18),.7,0),('p8','sedan',(.60,.61,.62),.1,1)):
    if os.path.exists(f'out/{n}.png'): continue
    c=cars.sedan(n,col,M,met,k)
    if rot:
        for o in c.objects:
            o.matrix_world=Matrix.Rotation(math.pi,4,'Z')@o.matrix_world
        bpy.context.view_layer.update()
    shot(n,100,-1.35,2.35,-2.95,2.95,[n],shadow=True)
# ── a Douglas fir ──
import random; R=random.Random(4)
def fir(name,H,seed):
    R.seed(seed); C=coll(name); mats=[mat('n%d'%i,c,.7,0,spec=.2) for i,c in enumerate(((.010,.030,.016),(.016,.045,.022),(.028,.066,.030),(.05,.095,.04)))]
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
                    k=min(3,max(0,int(R.gauss(1.1+1.3*t,.75)))); quad(k,p,d,.036+.022*R.random(),wid*R.uniform(.75,1.1),Vector((R.uniform(-.5,.5),R.uniform(-.5,.5),1)).normalized())
                quad(min(3,int(1+2*t)),p,dr,.12,.2,Vector((0,0,1)))
        z+=.16+.10*(1-q)
    for k,m in enumerate(mats):
        me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V[k]],[],F[k]); o=bpy.data.objects.new(name,me); C.objects.link(o); me.materials.append(m)
    cyl('trunk',(0,0,H*.45),.16,H*.9,mat('bark',(.05,.03,.02),.9),'Z',C)
fir('fir1',11,3); shot('fir1',110,-3.4,6.6,-4.6,6.6,['fir1'],shadow=True)
fir('fir2',8,9); shot('fir2',110,-2.8,5.2,-3.6,5.0,['fir2'],shadow=True)
print('ALL DONE')
