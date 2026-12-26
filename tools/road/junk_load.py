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
def rust(m,n,l,b):
    t=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.3; no.inputs['Detail'].default_value=11; no.inputs['Roughness'].default_value=.68; l.new(t.outputs['Object'],no.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.44; e[0].color=(.17,.21,.22,1); e[1].position=.60; e[1].color=(.10,.032,.012,1); x=e.new(.53); x.color=(.24,.25,.24,1); x=e.new(.565); x.color=(.20,.075,.03,1)
    l.new(no.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.82; b.inputs['Coat Weight'].default_value=0; b.inputs['Metallic'].default_value=0
c=cars.sedan('load-junk',(.2,.2,.2),M,0); RU=mat('rust',bump=rust); PR=mat('primer',(.055,.05,.05),.9)
for o in c.objects:
    if o.data.materials and o.data.materials[0].name=='p_load-junk': o.data.materials[0]=RU
patch('hoodp',B_SEDAN,-.72,.72,-2.12,-1.1,PR,c,up=.008,rnd=7)

if not hasattr(bpy,'x'): cyl('sp',(0,0,-5),.1,.1,M['dark'],'Z',c)
shot('load-junk',150,-1.35,2.35,-2.95,2.75,['load-junk'])
print('J DONE')
