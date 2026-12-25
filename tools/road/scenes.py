import sys,os,random; sys.path.insert(0,'.')
from kit import *; import truck,cars,time
from cars import paint
s=reset(); s.cycles.samples=60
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
B_SEDAN=Body([(-2.34,.56,.60),(-2.31,.70,.66),(-2.2,.80,.74),(-1.95,.865,.80),(-1.5,.895,.87),(-1.0,.905,.93),(0,.912,.955),(1.0,.91,.97),(1.55,.895,.985),(2.0,.865,.975),(2.24,.80,.93),(2.33,.70,.86),(2.36,.56,.78)],.26,3.6,.035)
def can(c,x,y):
    R=paint('can',(.50,.012,.012),.0); box('can',x-.13,x+.13,y-.09,y+.09,0,.32,R,.03,coll=c); tube('ch',[(x-.09,y,.32),(x-.09,y,.40),(x+.05,y,.40),(x+.05,y,.32)],.016,R,c); tube('sp',[(x+.09,y,.32),(x+.17,y-.05,.44)],.022,M['black'],c)
def loose_wheel(c,x,y,r=.33):
    cyl('lw',(x,y,.12),r,.22,M['rubber'],'Z',c,bevel=.05); cyl('lwr',(x,y,.225),r*.62,.03,M['steel'],'Z',c,bevel=.01)
    for k in range(5):
        a=k*2*math.pi/5; box('spk',x+math.cos(a)*r*.33-.035,x+math.cos(a)*r*.33+.035,y+math.sin(a)*r*.33-.035,y+math.sin(a)*r*.33+.035,.235,.25,M['dark'],.01,coll=c)
# 1. won't start: hood up
c=cars.sedan('hoodup',(.60,.61,.60),M,.1); P=bpy.data.materials['p_hoodup']; b=B_SEDAN
drop(c,'crease','hf')
patch('bay',b,-.70,.70,-2.16,-1.12,M['dark'],c,up=.012,rnd=7)
for q in ((-.35,-1.6,.5,.34),(.1,-1.55,.42,.42),(.45,-1.85,.18,.2)): box('eng',q[0]-q[2]/2,q[0]+q[2]/2,q[1]-q[3]/2,q[1]+q[3]/2,.78,.97,M['frame'],.03,coll=c)
box('batt',-.62,-.38,-1.42,-1.2,.86,1.0,M['black'],.02,coll=c); ball('bt',(-.56,-1.31,1.02),.03,M['red'],c); ball('bt',(-.44,-1.31,1.02),.03,M['steel'],c)
h=patch('hood',b,-.74,.74,-2.16,-1.08,P,c,up=.02,rnd=7); so=h.modifiers.new('so','SOLIDIFY'); so.thickness=.03
hz=b.z(0,-1.08); h.matrix_world=Matrix.Translation((0,-1.08,hz))@Matrix.Rotation(math.radians(-58),4,'X')@Matrix.Translation((0,1.08,-hz)); bpy.context.view_layer.update()
shot('hoodup',150,-1.35,2.35,-2.95,3.1,['hoodup'])
# 2. flat tire: wheel off, spare and jack out, gas can
c=cars.sedan('flat',(.045,.048,.052),M,.6,'suv')
loose_wheel(c,1.55,-1.75,.36); loose_wheel(c,1.62,-.85,.36); can(c,1.45,.35)
box('jack',1.0,1.32,-1.32,-1.18,.03,.12,M['red'],.01,coll=c); tube('jh',[(1.32,-1.25,.1),(1.95,-1.32,.05)],.014,M['steel'],c)
tube('lug',[(1.30,-.35,.03),(1.78,-.18,.03)],.014,M['steel'],c); tube('lug',[(1.46,-.10,.03),(1.62,-.43,.03)],.014,M['steel'],c)
shot('flat',150,-1.35,2.75,-2.95,3.0,['flat'])
# 3. police SUV, black with a white roof
c=cars.sedan('police',(.012,.013,.015),M,.2,'suv'); W=paint('pw',(.62,.63,.64),.0)
for o in c.objects:
    if o.name.startswith('roof'): o.data.materials[0]=W
drop(c,'rr')
box('lbb',-.62,.62,-.02,.28,1.79,1.83,M['dark'],.02,coll=c)
BL=mat('blu',(.005,.03,.7),.2,0,coat=1,emit=(.02,.12,1),es=1.2); RD=mat('rdl',(.6,.005,.01),.2,0,coat=1,emit=(1,.02,.02),es=.9)
for i in range(6): box('pl%d'%i,-.61+i*.203,-.61+i*.203+.195,-.01,.27,1.825,1.90,(RD if i<3 else BL),.025,coll=c)
box('push',-.46,.46,-2.50,-2.42,.42,.86,M['black'],.03,coll=c)
shot('police',130,-1.4,2.4,-2.95,3.0,['police'])
# 4. a car that's been hit
c=cars.sedan('wreck',(.44,.46,.48),M,.7); R=random.Random(5)
drop(c,'hl','crease','hf','gr','pl','hs')
from mathutils import noise
for o in c.objects:
    if o.type!='MESH': continue
    o.data.transform(o.matrix_world); o.matrix_world=Matrix()
    for v in o.data.vertices:
        k=max(0,(-1.15-v.co.y)/1.2)
        if k<=0: continue
        k=min(1,k); n=noise.noise_vector(Vector((v.co.x*2.6,v.co.y*2.2,v.co.z*2.0)))
        v.co.y+=.62*k*k*(1+.55*max(0,-v.co.x)); v.co.x+=n.x*.20*k; v.co.z+=(n.z*.26+.10*math.sin(v.co.y*9))*k
for i in range(26):
    x,y,z=R.uniform(-1.1,1.0),R.uniform(-2.65,-1.95),R.uniform(.02,.05); a=R.uniform(0,3.1); w=R.uniform(.03,.10); l=R.uniform(.05,.2)
    ca,sa=math.cos(a),math.sin(a); q=[(x+ca*dx-sa*dy,y+sa*dx+ca*dy,z+R.uniform(0,.05)) for dx,dy in ((-l,-w),(l,-w*.4),(l*.7,w),(-l*.8,w*.7))]
    obj('deb',q,[(0,1,2,3)],[M['dark'],M['steel'],M['glass'],bpy.data.materials['p_wreck']][i%4],smooth=False,coll=c)
turn(c,13); shot('wreck',140,-1.7,2.6,-2.95,2.95,['wreck'])
# 5. the junker: sun-dead paint, rust, one odd fender, on blocks in the weeds
def rust(m,n,l,b):
    t=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.3; no.inputs['Detail'].default_value=11; no.inputs['Roughness'].default_value=.68; l.new(t.outputs['Object'],no.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.44; e[0].color=(.17,.21,.22,1); e[1].position=.60; e[1].color=(.10,.032,.012,1); x=e.new(.53); x.color=(.24,.25,.24,1); x=e.new(.565); x.color=(.20,.075,.03,1)
    l.new(no.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.82; b.inputs['Coat Weight'].default_value=0; b.inputs['Metallic'].default_value=0
c=cars.sedan('junk',(.2,.2,.2),M,0); RU=mat('rust',bump=rust); PR=mat('primer',(.055,.05,.05),.9)
for o in c.objects:
    if o.data.materials and o.data.materials[0].name=='p_junk': o.data.materials[0]=RU
patch('hoodp',b,-.72,.72,-2.12,-1.1,PR,c,up=.008,rnd=7)
for s_ in (-1,1):
    for y in (-1.42,1.42): box('blk',s_*.72-.2,s_*.72+.2,y-.12,y+.12,0,.26,mat('cblk',(.30,.30,.29),.9),.01,coll=c)
drop(c,'w','wr'); loose_wheel(c,1.5,1.15,.33)
g=[mat('weed%d'%i,q,.8,0,spec=.2) for i,q in enumerate(((.03,.055,.018),(.07,.095,.03),(.15,.13,.05)))]
WV=[[],[],[]]
for i in range(900):
    a=R.uniform(0,6.283); rr=1+abs(R.gauss(0,.16)); x=1.02*rr*math.copysign(abs(math.cos(a))**.45,math.cos(a)); y=2.42*rr*math.copysign(abs(math.sin(a))**.45,math.sin(a))
    if R.random()<.35 and x>0: continue
    hh=R.uniform(.12,.55); lx,ly=R.uniform(-.16,.16),R.uniform(-.16,.16); w=.014
    WV[i%3]+=[(x-w,y,0),(x+w,y,0),(x+lx+w*.3,y+ly,hh),(x+lx-w*.3,y+ly,hh)]
for k in range(3): obj('wd',WV[k],[(q,q+1,q+2,q+3) for q in range(0,len(WV[k]),4)],g[k],smooth=False,coll=c)
shot('junk',150,-1.6,2.5,-3.0,3.1,['junk'])
# 6. a classic: long hood, flat trunk, chrome at both ends
C=coll('classic'); P=paint('cl',(.60,.57,.49),.02); T=paint('cl2',(.66,.66,.64),.0); D=M['dark']
k=Body([(-2.62,.70,.70),(-2.58,.84,.80),(-2.4,.92,.87),(-1.9,.95,.92),(-1.0,.955,.96),(0,.96,.97),(1.2,.955,.96),(2.0,.94,.95),(2.5,.90,.92),(2.62,.80,.86),(2.66,.66,.76)],.30,5.2,.02); k.make('body',P,C)
gl=[(-.95,.80,.95),(-.72,.78,1.16),(-.45,.74,1.34),(-.2,.72,1.41),(.55,.71,1.42),(.8,.72,1.36),(1.05,.76,1.16),(1.25,.80,.95)]; g2=Body(gl,.7,3.4,.03); g2.make('glass',M['glass'],C); g2.make('roof',T,C,y0=-.24,y1=.66,grow=.014)
for s_ in (-1,1):
    for ya,yb in ((-.95,-.22),(.64,1.22)): tube('pil',[(s_*g2.at(y)[0]*.92,y,g2.z(g2.at(y)[0]*.92,y)) for y in np.linspace(ya,yb,12)],.035,T,C)
    ball('hl',(s_*.62,-2.58,.70),(.13,.06,.13),M['lamp'],C); ball('hl2',(s_*.34,-2.60,.70),(.11,.05,.11),M['lamp'],C)
    for y in (-1.6,1.55): wheel=truck.wheel(C,s_*.86,y,.35,.22,M,s_)
    k.seam('fin',[(s_*.90,-2.35),(s_*.925,0),(s_*.89,2.45)],M['chrome'],C,.014); k.seam('hs',[(s_*.66,-2.45),(s_*.74,-1.02)],D,C,.006); k.seam('ts',[(s_*.70,1.32),(s_*.70,2.45)],D,C,.006)
    box('tl',s_*.60-.2,s_*.60+.2,2.60,2.68,.66,.76,M['red'],.01,coll=C); ball('mir',(s_*1.02,-.62,1.06),(.07,.05,.05),M['chrome'],C)
k.seam('mid',[(0,-2.45),(0,-1.02)],M['chrome'],C,.012); k.seam('tr',[(-.70,2.45),(.70,2.45)],D,C,.006); k.seam('hf',[(-.66,-2.45),(.66,-2.45)],D,C,.006)
for y0,y1 in ((-2.80,-2.62),(2.64,2.80)): box('bmp',-.98,.98,y0,y1,.44,.62,M['chrome'],.06,5,C)
loft('grl',[shell(y,.78,.56,.80,6,24) for y in (-2.665,-2.62)],M['mesh'],coll=C)
shot('classic',150,-1.4,2.4,-3.2,3.2,['classic'])
# 7. cone, warning triangle
C=coll('cone'); O=mat('co',(.75,.13,.0),.45); WH=mat('cw',(.75,.75,.74),.35)
box('base',-.18,.18,-.18,.18,0,.04,M['rubber'],.02,coll=C); r=lambda z:.135-(z-.04)*.155
for z0,z1,mm in ((.04,.30,O),(.30,.42,WH),(.42,.50,O),(.50,.58,WH),(.58,.72,O)): cyl('cn',(0,0,(z0+z1)/2),r(z0),z1-z0,mm,'Z',C,bevel=0,r2=r(z1))
s.cycles.samples=90; shot('cone',220,-.3,.8,-.45,.6,['cone'])
# 8. rail crossing: one repeatable 2 m tile, 3.4 m deep
C=coll('rail'); pc=mat('pc',(.27,.27,.26),.85,bump=dirt(3,.35,.7,.95)); 
for i in range(-3,4):
    for a,z in ((-1.72,-.86),(-.60,.60),(.86,1.72)): box('pan',i*2+.012,i*2+1.988,a,z,-.05,.012,pc,.012,coll=C)
for y in (-.7175,.7175):
    box('fl',-8,8,y-.10,y+.13,-.06,-.03,M['rubber'],0,coll=C); box('rl',-8,8,y-.035,y+.035,-.05,.02,mat('rs',(.62,.63,.65),.5,.55),.008,coll=C)
G.location.z=-.07; shot('rail',100,0,2,-1.7,1.7,['rail'],shadow=False)
print('SCENES DONE')
