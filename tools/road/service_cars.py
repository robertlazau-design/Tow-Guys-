import sys,os,random; sys.path.insert(0,'.')
from kit import *; import truck,cars,time
from cars import paint,patch
s=reset(); s.cycles.samples=56
M=truck.mats(); G=ground(); floor()
def shot(name,ppm,x0,x1,v0,v1,vis,shadow=True):
    if os.path.exists(f'out/{name}.png'): return
    t=time.time(); cam(ppm,x0,x1,v0,v1); show(vis); G.hide_render=not shadow; render(f'out/{name}.png'); print(name,round(time.time()-t),flush=True)
def turn(c,deg):
    R=Matrix.Rotation(math.radians(deg),4,'Z')
    for o in c.objects: o.matrix_world=R@o.matrix_world
    bpy.context.view_layer.update()
def drop(c,*names):
    for o in list(c.objects):
        if any(o.name==n or o.name.startswith(n+'.') for n in names): bpy.data.objects.remove(o)
want=sys.argv[1:]
def on(n): return (not want or n in want) and not os.path.exists(f'out/{n}.png')
B=Body([(-2.34,.56,.60),(-2.31,.70,.66),(-2.2,.80,.74),(-1.95,.865,.80),(-1.5,.895,.87),(-1.0,.905,.93),(0,.912,.955),(1.0,.91,.97),(1.55,.895,.985),(2.0,.865,.975),(2.24,.80,.93),(2.33,.70,.86),(2.36,.56,.78)],.26,3.6,.035)
def can(c,x,y,k=1):
    R=paint('can',(.50,.012,.012),.0); box('can',x-.15*k,x+.15*k,y-.10*k,y+.10*k,0,.36*k,R,.03,coll=c); tube('ch',[(x-.09*k,y,.36*k),(x-.09*k,y,.45*k),(x+.06*k,y,.45*k),(x+.06*k,y,.36*k)],.018,R,c); tube('sp',[(x+.10*k,y,.36*k),(x+.2*k,y-.06,.50*k)],.026,M['black'],c)
def hood_up(c,name):
    P=bpy.data.materials['p_'+name]; drop(c,'crease','hf')
    patch('bay',B,-.70,.70,-2.16,-1.12,M['dark'],c,up=.012,rnd=7)
    for q in ((-.35,-1.6,.5,.34),(.1,-1.55,.42,.42),(.45,-1.85,.18,.2)): box('eng',q[0]-q[2]/2,q[0]+q[2]/2,q[1]-q[3]/2,q[1]+q[3]/2,.78,.97,M['frame'],.03,coll=c)
    box('batt',.34,.64,-1.42,-1.16,.86,1.02,M['black'],.02,coll=c); ball('bt',(.41,-1.29,1.04),.035,M['red'],c); ball('bt',(.57,-1.29,1.04),.035,M['steel'],c)
    h=patch('hood',B,-.74,.74,-2.16,-1.08,P,c,up=.02,rnd=7); so=h.modifiers.new('so','SOLIDIFY'); so.thickness=.03
    hz=B.z(0,-1.08); h.matrix_world=Matrix.Translation((0,-1.08,hz))@Matrix.Rotation(math.radians(-58),4,'X')@Matrix.Translation((0,1.08,-hz)); bpy.context.view_layer.update()
def sag(p,q,n=16,d=.35):
    return [(p[0]+(q[0]-p[0])*t+.18*math.sin(t*5),p[1]+(q[1]-p[1])*t,max(.03,p[2]+(q[2]-p[2])*t-d*math.sin(math.pi*t))) for t in np.linspace(0,1,n)]
# jump start: hood up, pack on the ground, a red and a black lead
if on('jump'):
    c=cars.sedan('jump',(.10,.13,.17),M,.4); hood_up(c,'jump')
    box('pk',1.30,1.86,-2.30,-1.92,.02,.40,M['black'],.05,coll=c); box('pk2',1.34,1.82,-2.26,-1.96,.40,.43,paint('jpk',(.72,.16,.0),0),.02,coll=c); tube('pkh',[(1.38,-2.11,.42),(1.38,-2.11,.56),(1.78,-2.11,.56),(1.78,-2.11,.42)],.024,M['black'],c)
    RW=mat('leadr',(.62,.01,.01),.4); BW=mat('leadk',(.02,.02,.02),.4)
    tube('l1',sag((1.42,-1.95,.38),(.41,-1.29,1.08),d=.25),.022,RW,c); tube('l2',sag((1.62,-1.95,.38),(.57,-1.29,1.08),d=.12),.022,BW,c)
    shot('jump',150,-1.35,2.45,-2.95,3.1,['jump'])
# lockout: the driver's door is open again
if on('lockout'):
    c=cars.sedan('lockout',(.46,.44,.40),M,.2); P=bpy.data.materials['p_lockout']
    # car's left (driver) side is +x when the nose points at -y
    d=[(0,0,.36),(0,1.12,.36),(0,1.12,.94),(0,.0,.94)]; th=.09
    v=[(x+dx,y,z) for dx in (-th/2,th/2) for x,y,z in d]; o=obj('door',v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],P,bevel=.025,coll=c)
    fr=[(0,.10,.94),(-.10,.46,1.34),(-.12,1.02,1.36),(0,1.10,.94)]; t1=tube('dfr',fr,.026,P,c)
    gl=obj('dgl',fr,[(0,1,2,3)],M['glass'],coll=c,smooth=False); br=box('dbr',-.07,-.05,.12,1.02,.45,.86,M['dark'],.01,coll=c)
    for q in (o,t1,gl,br): q.matrix_world=Matrix.Translation((.90,-.98,0))@Matrix.Rotation(math.radians(-62),4,'Z')
    box('sill',.72,.93,-.92,.14,.30,.96,M['dark'],.03,coll=c); box('seat',.20,.62,-.50,.05,.5,.86,M['frame'],.06,coll=c)
    shot('lockout',150,-1.35,2.75,-2.95,3.0,['lockout'])
# out of gas
if on('fuel'):
    c=cars.sedan('fuel',(.30,.10,.085),M,.4); can(c,1.38,1.30,1.35)
    box('fd',.885,.93,1.52,1.72,.70,.88,M['dark'],.01,coll=c); fl=box('fl',.93,1.10,1.70,1.73,.68,.88,bpy.data.materials['p_fuel'],.01,coll=c)
    shot('fuel',150,-1.35,2.45,-2.95,3.0,['fuel'])
# off the road: nose down in the mud
if on('ditch'):
    from mathutils import noise
    c=cars.sedan('ditch',(.52,.53,.52),M,.3,'suv'); R=random.Random(8)
    T=Matrix.Rotation(math.radians(-17),4,'Z')@Matrix.Rotation(math.radians(6),4,'Y')@Matrix.Translation((0,0,-.12))
    for o in c.objects: o.matrix_world=T@o.matrix_world
    MU=mat('mud',(.060,.040,.024),.42,bump=None,spec=.6); GR=[mat('gr%d'%i,q,.8,spec=.2) for i,q in enumerate(((.03,.055,.018),(.07,.095,.03),(.13,.12,.05)))]
    n=110; V=[];F=[]
    for i in range(n+1):
        for j in range(n+1):
            x=-2.3+4.6*i/n; y=-3.0+5.8*j/n; p=Vector((x*1.3,y*1.3,0)); r=math.hypot(x/2.15,(y+.1)/2.75)+.16*noise.noise(p*1.2)
            z=.10*noise.noise(p*2.3)+.05*noise.noise(p*6)+.05
            for sx in (-.70,.70):   # ruts behind the wheels
                a=math.radians(-17); u=math.cos(a)*x+math.sin(a)*y; 
                if y>.8 and abs(u-sx)<.15: z-=.13*(1-abs(u-sx)/.15)
            V.append((x,y,z*max(0,min(1,(1-r)*4)) if r<1 else -.3))
    for i in range(n):
        for j in range(n): F.append((i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1))
    obj('mudp',V,F,MU,coll=c)
    WV=[[],[],[]]
    for i in range(1500):
        a=R.uniform(0,6.283); rr=.93+R.gauss(0,.07); x=2.12*rr*math.cos(a); y=-.1+2.72*rr*math.sin(a); hh=R.uniform(.10,.36); lx,ly=R.uniform(-.13,.13),R.uniform(-.13,.13); w=.012
        WV[i%3]+=[(x-w,y,0),(x+w,y,0),(x+lx+w*.3,y+ly,hh),(x+lx-w*.3,y+ly,hh)]
    for k in range(3): obj('wd',WV[k],[(q,q+1,q+2,q+3) for q in range(0,len(WV[k]),4)],GR[k],smooth=False,coll=c)
    shot('ditch',140,-2.5,2.9,-3.1,3.2,['ditch'])
# a plain white box truck
if on('boxtruck'):
    c=coll('boxtruck'); P=paint('bt',(.66,.66,.65),0); D=M['dark']
    b=Body([(-3.42,.70,.92),(-3.36,.86,1.04),(-3.1,.93,1.14),(-2.7,.96,1.22),(-2.3,.98,1.28),(-1.2,1.0,1.30),(-.9,1.0,1.28)],.42,4.2,.03); b.make('cab',P,c)
    gl=[(-2.52,.84,1.24),(-2.25,.85,1.52),(-1.95,.84,1.80),(-1.7,.82,1.98),(-1.2,.82,2.03),(-.95,.82,2.0)]; g=Body(gl,.95,3.8,.02); g.make('glass',M['glass'],c); g.make('roof',P,c,y0=-1.74,y1=-.95,grow=.014)
    for k in (-1,1):
        tube('pil',[(k*g.at(y)[0]*.92,y,g.z(g.at(y)[0]*.92,y)) for y in np.linspace(-2.5,-1.72,12)],.05,P,c); ball('hl',(k*.72,-3.34,.86),(.15,.06,.10),M['lamp'],c,3)
        box('mir',k*1.24-.10,k*1.24+.10,-2.2,-2.12,1.3,1.66,M['black'],.03,coll=c); tube('ma',[(k*.95,-2.1,1.4),(k*1.2,-2.16,1.5)],.02,M['black'],c)
        truck.wheel(c,k*.90,-2.55,.40,.25,M,k); truck.wheel(c,k*.92,1.75,.40,.40,M,k); b.seam('hs',[(k*.62,-3.3),(k*.72,-2.55)],D,c,.007)
    loft('gr',[shell(y,.52,.62,.92,5,20) for y in (-3.46,-3.40)],M['mesh'],coll=c)
    box('frame',-.5,.5,-.9,3.0,.45,.75,M['frame'],.02,coll=c); box('van',-1.13,1.13,-.86,3.28,.82,2.92,P,.05,4,c)
    AL=mat('alu',(.55,.56,.57),.35,.8)
    for x in (-1.13,1.13): box('rl',x-.04,x+.04,-.88,3.30,2.86,2.95,AL,.015,coll=c)
    for y in (-.86,3.28): box('rl',-1.15,1.15,y-.04,y+.04,2.86,2.95,AL,.015,coll=c)
    for i in range(1,8): box('rib',-1.08,1.08,-.86+i*.5175-.012,-.86+i*.5175+.012,2.915,2.93,AL,.004,coll=c)
    box('bmp',-.95,.95,-3.55,-3.42,.38,.62,M['chrome'],.04,coll=c); box('rb',-1.0,1.0,3.3,3.5,.42,.52,AL,.02,coll=c)
    shot('boxtruck',130,-1.6,3.1,-3.6,4.6,['boxtruck'])
# loads that ride on the deck
if on('load-suv'):
    c=cars.sedan('load-suv',(.13,.16,.14),M,.5,'suv'); shot('load-suv',150,-1.35,2.35,-2.95,2.95,['load-suv'])
if on('load-low'):
    c=cars.sedan('load-low',(.030,.032,.036),M,.6)
    for o in c.objects:
        if not o.name.startswith('w'): o.location.z-=.09
    box('spl',-.80,.80,-2.44,-2.24,.20,.24,M['black'],.01,coll=c); box('wng',-.72,.72,2.16,2.36,1.10,1.13,M['black'],.012,coll=c)
    for x in (-.5,.5): box('wp',x-.015,x+.015,2.2,2.32,.88,1.11,M['black'],.004,coll=c)
    shot('load-low',150,-1.35,2.35,-2.95,2.75,['load-low'])
print('CARS2 DONE',flush=True)
