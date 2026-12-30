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
b=cars.shape('sedan'); loose_wheel=lambda c,x,y,r=.33: cars.loose_wheel(c,M,x,y,r)
def can(c,x,y):
    R=paint('can',(.50,.012,.012),.0); box('can',x-.13,x+.13,y-.09,y+.09,0,.32,R,.03,coll=c); tube('ch',[(x-.09,y,.32),(x-.09,y,.40),(x+.05,y,.40),(x+.05,y,.32)],.016,R,c); tube('sp',[(x+.09,y,.32),(x+.17,y-.05,.44)],.022,M['black'],c)
# 1. won't start: hood up
c=cars.sedan('hoodup',(.60,.61,.60),M,.1); cars.hood_up(c,'hoodup',M)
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
drop(c,'rr','sun')
box('lbb',-.62,.62,-.02,.28,1.76,1.83,M['dark'],.008,2,c); box('lbt',-.58,.58,.05,.21,1.88,1.905,M['black'],.006,2,c)
BL=mat('blu',(.005,.03,.7),.2,0,coat=1,emit=(.02,.12,1),es=1.2); RD=mat('rdl',(.6,.005,.01),.2,0,coat=1,emit=(1,.02,.02),es=.9)
for i in range(6): box('pl%d'%i,-.61+i*.203,-.61+i*.203+.195,-.01,.27,1.825,1.89,(RD if i<3 else BL),.008,2,c)
box('push',-.46,.46,-2.50,-2.43,.42,.86,M['black'],.010,2,c); [box('psh',x-.04,x+.04,-2.54,-2.40,.36,.90,M['black'],.010,2,c) for x in (-.34,.34)]
shot('police',130,-1.4,2.4,-2.95,3.0,['police'])
# 4. a car that's been hit
c=cars.sedan('wreck',(.44,.46,.48),M,.7); R=random.Random(5)
drop(c,'hl','crease','hf','gr','pl','hs')
from mathutils import noise
def crush(x,y,z):
    """Shoved back and creased: flat facets that meet at hard folds, worse on the right-hand side of the picture."""
    k=max(0,min(1,(-1.25-y)/1.1)); s_=.55+.45*max(0,min(1,(x+.9)/1.4))
    f=lambda a,b,q: abs(((x*a+y*b+q)%1)*2-1)-.5      # a zigzag: straight runs, sharp turns
    return (x-.05*k*math.copysign(1,x)+.07*k*f(1.1,2.3,.2), y+.58*s_*k**1.6+.10*k*f(1.7,.4,.1), z-.10*k*s_+.13*k*f(.9,1.9,.35)+.07*k*f(2.3,-1.3,.6))
for o in c.objects:
    if o.type!='MESH': continue
    o.data.transform(o.matrix_world); o.matrix_world=Matrix()
    if o.name.startswith('body'):   # few, large facets at the front
        for v in o.data.vertices:
            if v.co.y<-1.25: v.co.y=-1.25-round((-1.25-v.co.y)/.14)*.14
    for v in o.data.vertices: v.co=crush(*v.co)
    bm=bmesh.new(); bm.from_mesh(o.data)      # smooth panels, hard folds
    for e in bm.edges:
        if len(e.link_faces)==2 and e.verts[0].co.y<-1.15: e.smooth=e.calc_face_angle(0)<math.radians(24)
    bm.to_mesh(o.data); bm.free()
WP=bpy.data.materials['p_wreck']; GP=M['gap']
# engine bay laid open, and the hood folded up like a tent
box('void',-.60,.58,-1.80,-1.14,.55,.86,GP,.0,coll=c)
for x0,x1,y0,y1,z1,m in ((-.42,.02,-1.70,-1.34,.93,M['frame']),(.10,.34,-1.74,-1.46,.90,M['black']),(-.58,-.44,-1.62,-1.40,.90,M['alu'])): box('eng',x0,x1,y0,y1,.6,z1,m,.012,2,c)
box('radi',-.52,.46,-1.93,-1.87,.50,.80,M['frame'],.004,coll=c).rotation_euler=(0,0,.06)
V=[];nx,ny=8,12
for i in range(nx+1):
    for j in range(ny+1):
        u=-1+2*i/nx; t=j/ny; w=.62+.115*t; fold=.50+.13*u; h=(t/fold if t<fold else (1-t)/(1-fold)); V.append((u*w+.03*h,-1.76-.05*u+(.60+.05*u)*t,b.z(u*w*.9,-1.17)-.05*(1-t)+.012+.30*h+.05*h*max(0,abs(u+.25)-.35)))
h_=obj('hoodw',V,[(i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1) for i in range(nx) for j in range(ny)],WP,coll=c,autosmooth=16); so=h_.modifiers.new('so','SOLIDIFY'); so.thickness=.018
# what's left of the lamp and bumper
prism('hlw',[(-.80,-2.02),(-.56,-2.12),(-.60,-1.92),(-.80,-1.84)],.66,.72,M['lens'],c,.004); o=box('bmpw',-.75,.62,-2.48,-2.36,.03,.26,WP,.02,2,c); o.matrix_world=Matrix.Translation((.10,-.20,0))@Matrix.Rotation(.16,4,'Z')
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
b.quad('hoodp',[(-.61,-2.065),(.61,-2.065),(.725,-1.18),(-.725,-1.18)],PR,c,.008)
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
cars.classic('classic',M)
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
