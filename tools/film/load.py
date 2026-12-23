import bpy,sys,math,numpy as np,json
from mathutils import Vector,Matrix
A=json.loads(sys.argv[1]); rows=A['rows']; out=A['out']; pct=A.get('pct',50); spp=A.get('spp',48)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
f=26/36*1600; yaw=math.atan2(3137-800,f); r=Vector((math.sin(yaw),math.cos(yaw),0)); n=Vector((-math.cos(yaw),math.sin(yaw),0))
def side(x,y,D):
    d=Vector((x-800,f,600-y)); k=D/d.dot(n); X=d*k; return X
# camera = the photo's camera
c=bpy.data.cameras.new('c'); c.lens=26; c.sensor_width=36; cam=bpy.data.objects.new('c',c); S.collection.objects.link(cam); cam.rotation_euler=(math.pi/2,0,0); S.camera=cam
S.render.resolution_x=1600; S.render.resolution_y=1200; S.render.resolution_percentage=pct; S.render.film_transparent=True
EX=A.get('extra',0); c.sensor_fit='HORIZONTAL'; S.render.resolution_y=1200+EX; c.shift_y=(EX/2)/1600
if 'crop' in A:
    x0,y0,x1,y1=A['crop']; S.render.use_border=True; S.render.use_crop_to_border=True
    S.render.border_min_x=x0/1600; S.render.border_max_x=x1/1600; S.render.border_min_y=1-(y1+EX)/(1200+EX); S.render.border_max_y=1-(y0+EX)/(1200+EX)
def mat(name,col,rough=.35,metal=0,coat=0,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08; return m
lin=lambda h:[((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(1,3,5)]
face=mat('face',lin(A.get('face','#f3f2ee')),.32,coat=.6); sidem=mat('side',lin(A.get('side','#0b3fae')),.3,.25,coat=.8); strap=mat('strap',lin('#8f9c34'),.9); dark=mat('dark',(.02,.02,.022),.5); chrome=mat('ch',(.8,.8,.8),.15,1)
font=bpy.data.fonts.load(A.get('font','/home/claude/film/saira75i.ttf'))
D=A.get('D',6.42); depth=A.get('depth',.5)
p0=side(A.get('x0',704),A.get('y0',634),D); p1=side(A.get('x1',1385),A.get('y1',646),D); ax=(p1-p0); L=ax.length; ux=ax.normalized(); up=n.cross(ux) if n.cross(ux).z>0 else ux.cross(n); up.normalize()
W=A.get('W',L); z=0; objs=[]
def text(t,fit=None,cap=None):
    cu=bpy.data.curves.new(t,'FONT'); cu.body=t; cu.font=font; cu.size=1; cu.extrude=0; cu.resolution_u=8; cu.space_character=A.get('track',1.02)
    o=bpy.data.objects.new(t,cu); S.collection.objects.link(o); bpy.context.view_layer.update(); return o,cu
def capbox(o):
    bb=[Vector(b) for b in o.bound_box]; return min(b.x for b in bb),min(b.y for b in bb),max(b.x for b in bb),max(b.y for b in bb)
rowsinfo=[]
for t in reversed(rows):
    o,cu=text(t); bx0,by0,bx1,by1=capbox(o); s=A['cap']/(by1-by0) if 'cap' in A else W/(bx1-bx0)
    if 'size' in A: s=A['size']; bx0=by0=0
    cu.size=s; cu.extrude=depth/2; cu.bevel_depth=.018; cu.bevel_resolution=2; cu.offset=-.012
    cu.materials.append(face); 
    M=Matrix((( ux.x,up.x,-n.x,0),(ux.y,up.y,-n.y,0),(ux.z,up.z,-n.z,0),(0,0,0,1)))
    org=p0+up*z-ux*(bx0*s)-up*(by0*s)+n*(depth/2)
    o.matrix_world=Matrix.Translation(org)@M; objs.append(o); rowsinfo.append((t,(bx1-bx0)*s,(by1-by0)*s,z)); z+=(by1-by0)*s+A.get('gap',.03)
print('rows',rowsinfo,'L',L,'size',s)
# split faces/sides: convert and assign by normal
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for o in list(objs):
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m=bpy.data.objects.new(o.name+'m',me); m.matrix_world=o.matrix_world; S.collection.objects.link(m); bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(face); me.materials.append(sidem)
    for p in me.polygons: p.material_index=0 if p.normal.z>.5 else 1
# straps over the load
def ribbon(s,ztop,w=.075,mt=strap,lean=0):
    pts=[(-.34,-.02,lean),(-.014,ztop+.012,0),(depth+.02,ztop+.012,0),(depth+.3,-.02,lean)]
    cu=bpy.data.curves.new('st','CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,(d,h,q) in enumerate(pts): sp.points[i].co=(*(p0+ux*(s+q)+up*h+n*d),1)
    prof=bpy.data.curves.new('pr','CURVE'); prof.dimensions='2D'; ps=prof.splines.new('POLY'); ps.points.add(3); ps.use_cyclic_u=True
    for i,(a,b) in enumerate(((-w/2,-.004),(w/2,-.004),(w/2,.004),(-w/2,.004))): ps.points[i].co=(a,b,0,1)
    po=bpy.data.objects.new('pr',prof); S.collection.objects.link(po); po.hide_render=True; cu.bevel_mode='OBJECT'; cu.bevel_object=po; cu.twist_mode='Z_UP'; cu.materials.append(mt)
    o=bpy.data.objects.new('st',cu); S.collection.objects.link(o)
for s,h,lean in A.get('straps',[]): ribbon(s*L,h,lean=lean,w=A.get('sw',.06))
def tie(a,b,w=.05):
    P_=lambda q:p0+ux*(q[0]*L)+up*q[1]+n*q[2]
    A_,B_=P_(a),P_(b); t=(B_-A_).normalized(); v=n.cross(t).normalized()*w/2
    me=bpy.data.meshes.new('t'); me.from_pydata([A_-v,B_-v,B_+v,A_+v],[],[(0,1,2,3)]); me.materials.append(strap); o=bpy.data.objects.new('t',me); S.collection.objects.link(o); so_=o.modifiers.new('s','SOLIDIFY'); so_.thickness=.008
for q in A.get('ties',[]): tie(*q)
# deck, so the letters bounce light off something and sit in shade at the bottom
def quad(a,b,c_,d,mt):
    me=bpy.data.meshes.new('q'); me.from_pydata([a,b,c_,d],[],[(0,1,2,3)]); me.materials.append(mt); o=bpy.data.objects.new('q',me); S.collection.objects.link(o); return o
dk=quad(p0-ux*2-n*.5,p1+ux*2-n*.5,p1+ux*2+n*1.4,p0-ux*2+n*1.4,dark); dk.visible_camera=False
gm=mat('g',lin('#6d6d6c'),.9); g=quad(Vector((-60,-20,-1.25)),Vector((60,-20,-1.25)),Vector((60,60,-1.25)),Vector((-60,60,-1.25)),gm); g.visible_camera=False
# cab behind-left blocks some sky and gives blue bounce
cabm=mat('cab',lin('#0b4fb5'),.3); cb=p0-ux*.55; q=quad(cb-n*.4,cb+n*1.4,cb+n*1.4+up*1.3,cb-n*.4+up*1.3,cabm); q.visible_camera=False
su=bpy.data.lights.new('sun','SUN'); su.energy=A.get('sun',4.2); su.angle=.009; su.color=(1,.955,.88); so=bpy.data.objects.new('sun',su); S.collection.objects.link(so)
el,az=math.radians(A.get('el',50)),math.radians(A.get('az',205)); dirv=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); so.rotation_euler=dirv.to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; nt.links.new(sx.outputs['Z'],mr.inputs[0]); nt.links.new(mr.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],nt.nodes['Background'].inputs[0])
E_=cr.color_ramp.elements; E_[0].position=.0; E_[0].color=(.16,.16,.16,1); E_[1].position=1; E_[1].color=(.16,.36,.9,1)
for p,col in ((.49,(.18,.18,.17)),(.5,(.10,.14,.05)),(.60,(.16,.24,.07)),(.68,(.45,.62,.95))): e=E_.new(p); e.color=(*col,1)
nt.nodes['Background'].inputs[1].default_value=A.get('sky',.9)
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.max_bounces=6; S.render.threads_mode='FIXED'; S.render.threads=2
S.view_settings.view_transform='Standard'; S.view_settings.exposure=A.get('exp',0)
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.color_depth='8'; S.render.filepath=out
bpy.ops.render.render(write_still=True)
