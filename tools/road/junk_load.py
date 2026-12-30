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
def rust(m,n,l,b):
    t=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.3; no.inputs['Detail'].default_value=11; no.inputs['Roughness'].default_value=.68; l.new(t.outputs['Object'],no.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.44; e[0].color=(.17,.21,.22,1); e[1].position=.60; e[1].color=(.10,.032,.012,1); x=e.new(.53); x.color=(.24,.25,.24,1); x=e.new(.565); x.color=(.20,.075,.03,1)
    l.new(no.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.82; b.inputs['Coat Weight'].default_value=0; b.inputs['Metallic'].default_value=0
c=cars.sedan('load-junk',(.2,.2,.2),M,0); RU=mat('rust',bump=rust); PR=mat('primer',(.055,.05,.05),.9)
for o in c.objects:
    if o.data.materials and o.data.materials[0].name=='p_load-junk': o.data.materials[0]=RU
cars.shape('sedan').quad('hoodp',[(-.61,-2.065),(.61,-2.065),(.725,-1.18),(-.725,-1.18)],PR,c,.008)

if not hasattr(bpy,'x'): cyl('sp',(0,0,-5),.1,.1,M['dark'],'Z',c)
shot('load-junk',150,-1.35,2.35,-2.95,2.75,['load-junk'])
print('J DONE')
