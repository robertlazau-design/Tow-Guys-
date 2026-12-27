# Things the towns stand on: rock bank, stone guard wall, bridge rail, steel truss, nursery rows, snowy firs, a rowboat.
import sys,os,random; sys.path.insert(0,'.')
from kit import *; import truck,time
from mathutils import noise
s=reset(); s.cycles.samples=48
M=truck.mats(); G=ground(); floor(); R=random.Random(4)
def shot(name,ppm,x0,x1,v0,v1,vis,shadow=True):
    if os.path.exists(f'out/{name}.png'): return
    t=time.time(); cam(ppm,x0,x1,v0,v1); show(vis); G.hide_render=not shadow; render(f'out/{name}.png'); print(name,round(time.time()-t),flush=True)
need=lambda n: not os.path.exists(f'out/{n}.png')
SIN=math.sin(math.radians(62))
ROCK=[mat('rk%d'%i,q,.9,bump=dirt(2.4,.35,.75,.95)) for i,q in enumerate(((.17,.175,.18),(.23,.235,.235),(.12,.125,.13)))]
def rock(c,x,y,z,a,b,h,k):
    n=10;V=[];F=[]; sd=R.uniform(0,99)
    for i in range(n+1):
        ph=-math.pi/2+math.pi*i/n
        for j in range(16):
            th=2*math.pi*j/16; d=Vector((math.cos(ph)*math.cos(th),math.cos(ph)*math.sin(th),math.sin(ph))); q=1+.30*noise.noise(d*1.7+Vector((sd,0,0)))+.10*noise.noise(d*4+Vector((sd,0,0)))
            f=lambda v,e: math.copysign(abs(v)**e,v)
            V.append((x+a*q*f(d.x,.7),y+b*q*f(d.y,.7),z+h*q*f(d.z,.7)))
    for i in range(n):
        for j in range(16): F.append((i*16+j,i*16+(j+1)%16,(i+1)*16+(j+1)%16,(i+1)*16+j))
    obj('rk',V,F,ROCK[k%3],coll=c,smooth=False)
if need('bank'):   # tiles every 6 m across
    c=coll('bank')
    for i in range(70):
        x=R.uniform(0,6); y=R.gauss(0,.33); a=R.uniform(.16,.46); b=a*R.uniform(.7,1); k=R.randrange(3); st=R.getstate()
        for dx in (-6,0,6): R.setstate(st); rock(c,x+dx,y,.02,a,b,a*.55,k)
    shot('bank',90,0,6,-1.1,1.1,['bank'])
if need('wall'):   # Historic Highway guard wall: rubble masonry, a cap, arched drains. Tiles every 3 m down the road
    c=coll('wall'); L=3/SIN
    for yy in (-L,0,L):
        st=R.getstate(); R.seed(11)
        for i in range(int(L/.25)):
            for lay in range(3):
                y=-L/2+(i+.5)*L/int(L/.25)+R.uniform(-.03,.03); rock(c,R.uniform(-.03,.03),yy+y,.14+lay*.24,.23,.16,.14,R.randrange(3))
        for i in range(int(L/.27)):
            for q in (-.13,.13): rock(c,q+R.uniform(-.02,.02),yy-L/2+(i+.5)*L/int(L/.27)+R.uniform(-.03,.03),.80,.17,.155,.11,R.randrange(3))
        R.setstate(st)
    shot('wall',110,-.5,1.1,-1.5,1.5,['wall'])
STEEL=mat('steel_g',(.105,.13,.155),.5,.25,bump=dirt(1.8,.25,.4,.65)); PC=mat('pcr',(.36,.36,.35),.85,bump=dirt(2,.25,.75,.95))
if need('rail-side'):   # bridge rail, tiles every 3 m
    c=coll('rail-side'); L=3/SIN
    box('curb',-.24,.20,-9,9,0,.24,PC,.0,coll=c)
    for z in (.52,.78,1.02): box('rl',-.05,.05,-9,9,z-.05,z+.05,STEEL,.0,coll=c)
    for yy in (-L,0,L):
        for y in (-L/4,L/4): box('post',-.07,.07,yy+y-.07,yy+y+.07,.2,1.02,STEEL,.01,coll=c)
    shot('rail-side',110,-.5,1.1,-1.5,1.5,['rail-side'])
if need('truss'):   # through truss over the lane: chords, cross beam, X bracing. Tiles every 6 m. Overhead at 5.2 m
    c=coll('truss'); L=6/SIN; W=2.35; H=5.2
    def beam(p,q,w,h):
        p,q=Vector(p),Vector(q); d=(q-p); n=d.length; o=box('bm',-n/2,n/2,-w/2,w/2,-h/2,h/2,STEEL,.012,coll=c); o.matrix_world=Matrix.Translation((p+q)/2)@d.to_track_quat('X','Z').to_matrix().to_4x4()
    for k in (-1,0,1):
        y=k*L
        for x in (-W,W):
            beam((x,y-L/2,H),(x,y+L/2,H),.34,.40)
            for i in range(24): ball('rv',(x+R.choice((-.11,.11)),y-L/2+(i+.5)*L/24,H+.205),.022,STEEL,c,seg=8,ring=6)
            box('gus',x-.30,x+.30,y-.42,y+.42,H-.02,H+.225,STEEL,.01,coll=c)
        beam((-W,y,H),(W,y,H),.30,.34); beam((-W,y,H-.03),(W,y+L,H-.03),.15,.16); beam((W,y,H+.05),(-W,y+L,H+.05),.15,.16)
    v=H*math.cos(math.radians(62)); shot('truss',90,-2.9,2.9,v-3,v+3,['truss'],shadow=False)
if need('nursery'):   # young conifers in rows, 1.5 m by 1.5 m each, tile 3 x 3 m projected
    c=coll('nursery'); L=3/SIN; g=[mat('nz%d'%i,q,.8,spec=.2) for i,q in enumerate(((.022,.055,.024),(.035,.075,.03),(.05,.09,.035)))]
    SO=mat('soil',(.105,.072,.047),.95,bump=dirt(5,.3,.85,1))
    for ix in range(-1,4):
        for iy in range(-2,3):
            x=ix*1.5+.75; y=iy*L/2+L/4; sd=(ix%2)*7+(iy%2)*3+1; r=random.Random(sd); V=[];F=[]
            for k in range(420):
                h=r.uniform(.05,1.0)**1.0; a=r.uniform(0,6.283); rad=.56*(1-h)**.85+.03; w=.05*(1.2-h); hh=h*1.35; q=len(V)
                dx,dy=math.cos(a),math.sin(a); V+=[(x+dx*rad*.35-dy*w,y+dy*rad*.35+dx*w,hh+.07),(x+dx*rad*.35+dy*w,y+dy*rad*.35-dx*w,hh+.07),(x+dx*rad+dy*w*.3,y+dy*rad-dx*w*.3,hh-.06),(x+dx*rad-dy*w*.3,y+dy*rad+dx*w*.3,hh-.06)]; F.append((q,q+1,q+2,q+3))
            obj('tr',V,F,g[sd%3],smooth=False,coll=c)
    me=bpy.data.meshes.new('sg'); me.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('sg',me); c.objects.link(o); me.materials.append(SO)
    shot('nursery',100,0,3,-1.5,1.5,['nursery'],shadow=False)
if need('boat'):
    c=coll('boat'); W1=mat('bw',(.62,.60,.54),.5); WD=mat('wd',(.30,.19,.10),.6,bump=dirt(4,.2,.5,.7))
    hull=[(-1.9,.05,.42),(-1.7,.26,.40),(-1.2,.48,.37),(-.4,.62,.35),(.6,.62,.35),(1.3,.55,.36),(1.65,.50,.37)]
    out=[[(-w,y,z),(-w*.8,y,.08),(-w*.4,y,-.02),(w*.4,y,-.02),(w*.8,y,.08),(w,y,z),(w-.05,y,z),(w*.76,y,.12),(w*.38,y,.03),(-w*.38,y,.03),(-w*.76,y,.12),(-w+.05,y,z)] for y,w,z in hull]
    loft('hull',out,W1,coll=c); 
    for y in (-.75,.25,1.15): box('th',-.56,.56,y-.13,y+.13,.27,.31,WD,.01,coll=c)
    for k in (-1,1): tube('oar',[(k*.28,-.9,.36),(k*.34,1.5,.38)],.025,WD,c); box('bl',k*.28-.07,k*.28+.07,-1.35,-.9,.35,.37,WD,.01,coll=c)
    for y in range(11): box('dk',1.05,3.6,-1.9+y*.36,-1.9+y*.36+.33,.42,.47,WD,.008,coll=c)
    for x,y in ((1.2,-1.75),(1.2,2.0),(3.3,-1.75),(3.3,2.0)): cyl('pl',(x,y,.45),.10,1.0,mat('pile',(.18,.13,.09),.8),'Z',c)
    tube('rp',[(.45,1.3,.36),(.8,1.6,.3),(1.2,2.0,.85)],.018,mat('rope',(.45,.40,.30),.8),c)
    shot('boat',110,-1.1,3.9,-2.3,2.5,['boat'])
print('GROUND DONE',flush=True)
