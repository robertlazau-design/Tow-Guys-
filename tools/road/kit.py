import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import numpy as np
ELEV=62.0   # camera degrees above the ground, looking at the front of the truck

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'
    try:   # a graphics card, when there is one, is many times faster
        p=bpy.context.preferences.addons['cycles'].preferences
        for kind in ('METAL','OPTIX','CUDA'):
            try: p.compute_device_type=kind
            except TypeError: continue
            p.get_devices(); d=[x for x in p.devices if x.type==kind]
            if d:
                for x in p.devices: x.use=x.type==kind
                c.device='GPU'; break
    except Exception as e: print(e)
    c.samples=96; c.use_adaptive_sampling=True; c.adaptive_threshold=0.03
    c.use_denoising=True
    try: c.denoiser='OPENIMAGEDENOISE'
    except Exception as e: print(e)
    c.max_bounces=6; c.caustics_reflective=False; c.caustics_refractive=False
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='Khronos PBR Neutral'
    s.render.threads_mode='AUTO'
    world(); sun()
    return s

def world():
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
    n=w.node_tree.nodes; l=w.node_tree.links; n.clear()
    out=n.new('ShaderNodeOutputWorld'); bg=n.new('ShaderNodeBackground')
    tc=n.new('ShaderNodeTexCoord'); sep=n.new('ShaderNodeSeparateXYZ'); ramp=n.new('ShaderNodeValToRGB')
    mp=n.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value=-0.15; mp.inputs['From Max'].default_value=1
    l.new(tc.outputs['Generated'],sep.inputs[0]); l.new(sep.outputs['Z'],mp.inputs['Value']); l.new(mp.outputs[0],ramp.inputs[0])
    e=ramp.color_ramp.elements
    e[0].position=0.0; e[0].color=(.02,.022,.025,1); e[1].position=1; e[1].color=(.12,.20,.36,1)
    for p,c in ((.12,(.02,.03,.025,1)),(.22,(.05,.07,.06,1)),(.27,(1.15,1.15,1.15,1)),(.40,(.50,.62,.80,1)),(.62,(.20,.30,.48,1))):
        x=e.new(p); x.color=c
    noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=2.3; noise.inputs['Detail'].default_value=6
    l.new(tc.outputs['Generated'],noise.inputs['Vector'])
    r2=n.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.46; r2.color_ramp.elements[1].position=.62
    l.new(noise.outputs[0],r2.inputs[0])
    mix=n.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.blend_type='ADD'; mix.inputs[0].default_value=.75
    l.new(ramp.outputs[0],mix.inputs[6]); l.new(r2.outputs[0],mix.inputs[7])
    l.new(mix.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.95
    l.new(bg.outputs[0],out.inputs[0])

def sun(strength=3.5,angle=1.5):
    d=bpy.data.lights.new('sun','SUN'); d.energy=strength; d.angle=math.radians(angle); d.color=(1,.95,.86)
    o=bpy.data.objects.new('sun',d); bpy.context.collection.objects.link(o)
    # light from the upper left of the screen: shadows fall right and a little down
    v=Vector((0.62,-0.30,-0.95)); o.rotation_euler=v.to_track_quat('-Z','Y').to_euler()

def cam(ppm,x0,x1,v0,v1):
    """Frame, in projected metres: x from x0 to x1, v (screen up) from v0 to v1."""
    s=bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type=='CAMERA']: bpy.data.objects.remove(o)
    d=bpy.data.cameras.new('c'); d.type='ORTHO'; o=bpy.data.objects.new('c',d); bpy.context.collection.objects.link(o)
    e=math.radians(ELEV); up=Vector((0,math.sin(e),math.cos(e))); fwd=Vector((0,math.cos(e),-math.sin(e)))
    c=Vector(((x0+x1)/2,0,0))+up*((v0+v1)/2)-fwd*40
    o.location=c; o.rotation_euler=fwd.to_track_quat('-Z','Y').to_euler()
    W,H=x1-x0,v1-v0; d.ortho_scale=max(W,H); d.sensor_fit='AUTO'; d.clip_end=200
    s.render.resolution_x=round(W*ppm); s.render.resolution_y=round(H*ppm); s.render.resolution_percentage=100
    s.camera=o

_m={}
def mat(name,color=(.5,.5,.5),rough=.5,metal=0,coat=0,emit=None,es=0,bump=None,spec=.5,flake=0):
    if name in _m and name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; _m[name]=1
    n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.04
    b.inputs['Specular IOR Level'].default_value=spec
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    if bump: bump(m,n,l,b)
    return m

def dirt(scale=2.2,amount=.12,rlo=.35,rhi=.6,stretch=1):
    def f(m,n,l,b):
        t=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.65
        mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1/stretch,1); l.new(t.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],no.inputs['Vector'])
        mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.35; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=rlo; mr.inputs['To Max'].default_value=rhi
        l.new(no.outputs[0],mr.inputs[0]); l.new(mr.outputs[0],b.inputs['Roughness'])
        c=b.inputs['Base Color'].default_value[:]
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=c; mx.inputs[7].default_value=(.32,.29,.25,1)
        m2=n.new('ShaderNodeMapRange'); m2.inputs['From Min'].default_value=.5; m2.inputs['From Max'].default_value=.8; m2.inputs['To Max'].default_value=amount
        l.new(no.outputs[0],m2.inputs[0]); l.new(m2.outputs[0],mx.inputs[0]); l.new(mx.outputs[2],b.inputs['Base Color'])
    return f

def obj(name,verts,faces,material,smooth=True,bevel=0,seg=3,sub=0,coll=None,autosmooth=40):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],faces); me.validate()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); (coll or bpy.context.collection).objects.link(o)
    if material: me.materials.append(material)
    if smooth:
        for p in me.polygons: p.use_smooth=True
        bm=bmesh.new(); bm.from_mesh(me)
        for e in bm.edges:
            if len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(autosmooth): e.smooth=False
        bm.to_mesh(me); bm.free()
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(28); b.harden_normals=False
    if sub:
        s=o.modifiers.new('s','SUBSURF'); s.levels=sub; s.render_levels=sub
    if smooth and not sub:
        w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=True
    return o

def box(name,x0,x1,y0,y1,z0,z1,material,bevel=.02,seg=3,coll=None,top=None,smooth=True):
    """top=(dx,dy0,dy1): pull the top in for a taper."""
    tx,t0,t1=top or (0,0,0)
    v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0+tx,y0+t0,z1),(x1-tx,y0+t0,z1),(x1-tx,y1-t1,z1),(x0+tx,y1-t1,z1)]
    f=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return obj(name,v,f,material,bevel=bevel,seg=seg,coll=coll,smooth=smooth)

def loft(name,secs,material,caps=True,sub=0,coll=None,bevel=0,closed=True):
    n=len(secs[0]); v=[p for s in secs for p in s]; f=[]
    for i in range(len(secs)-1):
        for j in range(n if closed else n-1):
            k=(j+1)%n; f.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    if caps: f+= [tuple(range(n)),tuple(range((len(secs)-1)*n,len(secs)*n))]
    return obj(name,v,f,material,sub=sub,coll=coll,bevel=bevel)

def shell(y,w,zb,zt,n=2.6,k=28,crown=0,x=0,lower=.5):
    """Cross-section: flat bottom at zb, superellipse shoulders up to zt."""
    out=[]
    for i in range(k+1):
        t=math.pi*i/k; c,s=math.cos(t),math.sin(t)
        px=w*math.copysign(abs(c)**(2/n),c); pz=zb+(zt-zb)*abs(s)**(2/n)
        out.append((x+px,y,pz+crown*(1-(px/w)**2)))
    return out

def tube(name,pts,r,material,coll=None,res=10):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new(name,cu); (coll or bpy.context.collection).objects.link(o); cu.materials.append(material); return o

def ball(name,c,r,material,coll=None,n=None,seg=40,ring=24):
    rx,ry,rz=r if isinstance(r,(tuple,list)) else (r,r,r); n=n or 2
    v=[];f=[]
    sg=lambda a,p: math.copysign(abs(a)**p,a)
    for i in range(ring+1):
        ph=-math.pi/2+math.pi*i/ring
        for j in range(seg):
            th=2*math.pi*j/seg
            v.append((c[0]+rx*sg(math.cos(ph),2/n)*sg(math.cos(th),2/n),c[1]+ry*sg(math.cos(ph),2/n)*sg(math.sin(th),2/n),c[2]+rz*sg(math.sin(ph),2/n)))
    for i in range(ring):
        for j in range(seg): f.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    return obj(name,v,f,material,coll=coll)

def cyl(name,c,r,h,material,axis='X',coll=None,seg=48,bevel=.01,r2=None):
    v=[];f=[]; r2=r if r2 is None else r2
    for z,rr in ((-h/2,r),(h/2,r2)):
        for j in range(seg):
            a=2*math.pi*j/seg; p=(rr*math.cos(a),rr*math.sin(a))
            v.append({'X':(c[0]+z,c[1]+p[0],c[2]+p[1]),'Y':(c[0]+p[0],c[1]+z,c[2]+p[1]),'Z':(c[0]+p[0],c[1]+p[1],c[2]+z)}[axis])
    f=[tuple(range(seg)),tuple(range(seg,2*seg))]+[(j,(j+1)%seg,seg+(j+1)%seg,seg+j) for j in range(seg)]
    return obj(name,v,f,material,bevel=bevel,coll=coll)

def coll(name):
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c

def show(vis,cast=()):
    """vis: collections the camera sees. cast: still there for light and shadow. Everything else is off."""
    bpy.context.view_layer.update()
    for c in list(bpy.context.scene.collection.children):
        for o in [bpy.data.objects[n] for n in [x.name for x in c.objects]]:
            on=c.name in vis or c.name in cast
            o.hide_render=not on; o.visible_camera=c.name in vis

def ground():
    if 'ground' not in bpy.data.objects:
        me=bpy.data.meshes.new('ground'); me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)])
        o=bpy.data.objects.new('ground',me); bpy.context.scene.collection.objects.link(o); o.is_shadow_catcher=True
        me.materials.append(mat('road_g',(.36,.36,.35),.85))
    return bpy.data.objects['ground']

def render(path):
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)

def pchip(xs,ys,q):
    xs=np.array(xs,float); ys=np.array(ys,float); h=np.diff(xs); d=np.diff(ys)/h; m=np.zeros_like(ys)
    for i in range(1,len(xs)-1):
        if d[i-1]*d[i]>0:
            w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    m[0],m[-1]=d[0],d[-1]
    i=np.clip(np.searchsorted(xs,q)-1,0,len(h)-1); t=(q-xs[i])/h[i]
    return (2*t**3-3*t**2+1)*ys[i]+(t**3-2*t**2+t)*h[i]*m[i]+(-2*t**3+3*t**2)*ys[i+1]+(t**3-t**2)*h[i]*m[i+1]

class Body:
    """A car body: rows of (y, half width, top height), lofted along y."""
    def __init__(s,rows,zb,n=3.4,crown=.03):
        s.r=list(zip(*rows)); s.zb=zb; s.n=n; s.crown=crown
    def at(s,y): return pchip(s.r[0],s.r[1],y),pchip(s.r[0],s.r[2],y)
    def z(s,x,y):
        w,t=s.at(y); u=min(.999,abs(x)/w); return s.zb+(t-s.zb)*(1-u**s.n)**(1/s.n)+s.crown*(1-u*u)
    def make(s,name,m,c,k=60,seg=44,y0=None,y1=None,grow=0):
        a=s.r[0][0] if y0 is None else y0; b=s.r[0][-1] if y1 is None else y1
        ys=a+(b-a)*(.5-.5*np.cos(np.pi*np.linspace(0,1,k)))
        return loft(name,[shell(y,s.at(y)[0]+grow,s.zb,s.at(y)[1]+grow,s.n,seg,s.crown) for y in ys],m,coll=c)
    def seam(s,name,pts,m,c,r=.008,up=.001):
        P=[]
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            for t in np.linspace(0,1,14): 
                x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; P.append((x,y,s.z(x,y)+up))
        tube(name,P,r,m,c)

def floor():
    """The pale road, for reflections and bounce light only."""
    me=bpy.data.meshes.new('floor'); me.from_pydata([(-40,-40,-.02),(40,-40,-.02),(40,40,-.02),(-40,40,-.02)],[],[(0,1,2,3)])
    o=bpy.data.objects.new('floor',me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat('road_g',(.36,.36,.35),.85)); o.visible_camera=False; return o

def patch(name,b,x0,x1,y0,y1,m,c,up=.006,skew=0,rnd=4,nx=18,ny=14):
    """A lamp that follows the body: superellipse patch laid on its surface."""
    v=[];f=[]; cx,cy=(x0+x1)/2,(y0+y1)/2; rx,ry=(x1-x0)/2,(y1-y0)/2; R=8; A=40
    ids=[]
    for i in range(R+1):
        for j in range(A):
            a=2*math.pi*j/A; e=2/rnd; q=i/R; ca,sa=math.cos(a),math.sin(a)
            x=cx+rx*q*math.copysign(abs(ca)**e,ca); y=cy+ry*q*math.copysign(abs(sa)**e,sa)+skew*(x-cx)
            y=max(b.r[0][0]+.002,min(b.r[0][-1]-.002,y)); w=b.at(y)[0]; X=max(-w*.992,min(w*.992,x))
            v.append((X,y,b.z(X,y)+up*(1-.6*q**6)))
    for i in range(R):
        for j in range(A): f.append((i*A+j,i*A+(j+1)%A,(i+1)*A+(j+1)%A,(i+1)*A+j))
    return obj(name,v,f,m,coll=c)

# ── Panels with real shoulders ───────────────────────────────────────────────
def rsec(y,w,zb,zt,r=.06,crown=.02,x=0,tum=0,arc=5,flat=8):
    """Cross-section with straight sides, a corner of radius r and a nearly flat top. tum: how far the top leans in."""
    h=[(w,zb),(w-tum*.4,zb+(zt-r-zb)*.5)]
    for i in range(arc+1):
        a=math.pi/2*i/arc; h.append((w-tum-r+r*math.cos(a),zt-r+r*math.sin(a)))
    e=w-tum-r
    for i in range(1,flat+1): h.append((e*(1-i/flat),zt))
    h=[(px,pz+(crown*(1-(px/w)**2) if pz>zt-r*.6 else 0)) for px,pz in h]
    return [(x+px,y,pz) for px,pz in h]+[(x-px,y,pz) for px,pz in reversed(h[:-1])]

def prism(name,poly,z0,z1,m,c,bevel=.012,z1b=None,yb=None):
    """A shape drawn from above and given height. z1b: height at the back (y=yb), for a sloping top."""
    ys=[p[1] for p in poly]; a,b=min(ys),max(ys) if yb is None else yb
    top=lambda y: z1 if z1b is None else z1+(z1b-z1)*(y-a)/(b-a)
    n=len(poly); v=[(x,y,z0) for x,y in poly]+[(x,y,top(y)) for x,y in poly]
    return obj(name,v,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,bevel=bevel,seg=2,coll=c)

class Car:
    """A car body with flat-ish panels. Rows: (y, half width, shoulder height, how far in the deck starts, deck edge height, centre height)."""
    FR=(0,.35,.7,1)
    def __init__(s,rows,zb,r=.022): s.r=list(zip(*rows)); s.zb=zb; s.f=r
    def row(s,y): return [float(pchip(s.r[0],q,y)) for q in s.r[1:]]
    def at(s,y): q=s.row(y); return q[0],q[4]
    def half(s,y):
        w,zs,i,zd,zc=s.row(y); f=s.f; zb=s.zb
        h=[(w-.055,zb),(w-.012,zb+(zs-zb)*.30),(w,zb+(zs-zb)*.62),(w-.006,zs-f)]
        for k in range(1,4): a=math.pi/2*k/3*.86; h.append((w-.006-f+f*math.cos(a),zs-f+f*math.sin(a)))
        h+=[(w-i*.6,zs+(zd-zs)*.62),(w-i,zd)]
        e=w-i
        for t in (.12,.3,.5,.7,.85,1): h.append((e*(1-t),zd+(zc-zd)*(1-(1-t)**2)))
        return h
    def sec(s,y,grow=0):
        h=s.half(y); return [(x+(grow if x>.3 else 0),y,z+grow) for x,z in h]+[(-x-(grow if x>.3 else 0),y,z+grow) for x,z in reversed(h[:-1])]
    def z(s,x,y):
        h=s.half(y); x=min(abs(x),h[2][0]-.001); h=h[2:]
        for (x0,z0),(x1,z1) in zip(h,h[1:]):
            if x1<=x<=x0: return z0+(z1-z0)*((x0-x)/max(1e-6,x0-x1))
        return h[-1][1]
    def make(s,name,m,c,k=90):
        a,b=s.r[0][0],s.r[0][-1]; ys=a+(b-a)*(.5-.5*np.cos(np.pi*np.linspace(0,1,k)))
        return loft(name,[s.sec(y) for y in ys],m,coll=c)
    def seam(s,name,pts,m,c,r=.007,up=0):
        P=[]
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            n=max(3,int(math.hypot(x1-x0,y1-y0)/.03))
            for t in np.linspace(0,1,n): x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; P.append((x,y,s.z(x,y)+up))
        return tube(name,P,r,m,c)
    def quad(s,name,p,m,c,up=.004,nx=10,ny=8):
        """A four-cornered piece laid on the body: lamps, badges, vents, a hood."""
        v=[]
        for i in range(nx+1):
            for j in range(ny+1):
                a,b=i/nx,j/ny; x=(1-b)*((1-a)*p[0][0]+a*p[1][0])+b*((1-a)*p[3][0]+a*p[2][0]); y=(1-b)*((1-a)*p[0][1]+a*p[1][1])+b*((1-a)*p[3][1]+a*p[2][1])
                y=max(s.r[0][0]+.001,min(s.r[0][-1]-.001,y)); v.append((x,y,s.z(x,y)+up))
        return obj(name,v,[(i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1) for i in range(nx) for j in range(ny)],m,coll=c)

class Cabin:
    """Windows and roof. Rows: (y, half width at the belt, half width at the top, height)."""
    def __init__(s,rows,zb,r=.05,crown=.03): s.r=list(zip(*rows)); s.zb=zb; s.f=r; s.c=crown
    def row(s,y): return [float(pchip(s.r[0],q,y)) for q in s.r[1:]]
    def at(s,y): q=s.row(y); return q[1],q[2]
    def sec(s,y,g=0):
        wb,wt,zt=s.row(y); f=min(s.f,max(.004,(zt-s.zb)*.45)); h=[(wb,s.zb)]
        for i in range(6): a=math.pi/2*i/5; h.append((wt-f+f*math.cos(a),zt-f+f*math.sin(a)))
        for t in (.12,.3,.5,.75,1): h.append(((wt-f)*(1-t),zt))
        return [(x+(g if x>.2 else 0),z+g+(s.c*(1-(x/wt)**2) if k>3 else 0)) for k,(x,z) in enumerate(h)]
    def full(s,y,g=0): h=s.sec(y,g); return [(x,y,z) for x,z in h]+[(-x,y,z) for x,z in reversed(h[:-1])]
    def z(s,x,y):
        h=s.sec(y)[1:]; x=min(abs(x),h[0][0]-.001)
        for (x0,z0),(x1,z1) in zip(h,h[1:]):
            if x1<=x<=x0: return z0+(z1-z0)*((x0-x)/max(1e-6,x0-x1))
        return h[-1][1]
    def glass(s,m,c,k=50):
        return loft('glass',[s.full(y) for y in np.linspace(s.r[0][0],s.r[0][-1],k)],m,coll=c)
    def roof(s,m,c,y0,y1,g=.012,k=26):
        """The roof skin only: it stops at the top of the side windows."""
        rows=[]
        for y in np.linspace(y0,y1,k):
            h=s.sec(y,g)[1:]; h=[(h[0][0]-.004,h[0][1]-.030)]+h
            rows.append([(x,y,z) for x,z in h]+[(-x,y,z) for x,z in reversed(h[:-1])])
        return loft('roof',rows,m,coll=c)
    def side(s,y,t,k):
        wb,wt,zt=s.row(y); f=min(s.f,max(.004,(zt-s.zb)*.45)); return (k*(wb+(wt-wb)*t),y,s.zb+(zt-f-s.zb)*t)
    def pillar(s,name,k,b0,b1,t0,t1,m,c,out=.008,n=8):
        """A strip up the side: from b0..b1 at the belt to t0..t1 at the roof."""
        v=[]
        for i in range(n+1):
            t=i/n
            for q in (0,1):
                y=(1-t)*(b0,b1)[q]+t*(t0,t1)[q]; x,yy,z=s.side(y,t,k); v.append((x+k*out,yy,z+out*.5))
        return obj(name,v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],m,coll=c)
    def rail(s,name,k,y0,y1,m,c,r=.016,frac=1.0,up=.006,n=20):
        """A line on the top surface, following the corner of the glass or roof."""
        P=[]
        for y in np.linspace(y0,y1,n): w=s.row(y)[1]*frac; P.append((k*w,y,s.z(w,y)+up))
        return tube(name,P,r,m,c)

# ── Laying things on a finished shape: lamps, seams, badges ──────────────────
def skin(objs):
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); V=[];F=[]
    for o in objs:
        e=o.evaluated_get(dg); me=e.to_mesh(); q=len(V); V+=[o.matrix_world@v.co for v in me.vertices]; F+=[[q+i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V,F)
def fall(t,x,y,view=False):
    """Where a point lands on the skin: straight down, or (view) from the camera, with y as height in the picture."""
    if view:
        e=math.radians(ELEV); up=Vector((0,math.sin(e),math.cos(e))); d=Vector((0,math.cos(e),-math.sin(e))); o=Vector((x,0,0))+up*y-d*20
    else: o,d=Vector((x,y,9)),Vector((0,0,-1))
    h,n,_,_=t.ray_cast(o,d); return (h,n if n.dot(d)<0 else -n) if h else (None,None)
def drape(name,p,t,m,c,up=.004,nx=14,ny=14,view=False):
    v=[];ok=[]
    for i in range(nx+1):
        for j in range(ny+1):
            a,b=i/nx,j/ny; x=(1-b)*((1-a)*p[0][0]+a*p[1][0])+b*((1-a)*p[3][0]+a*p[2][0]); y=(1-b)*((1-a)*p[0][1]+a*p[1][1])+b*((1-a)*p[3][1]+a*p[2][1])
            h,n=fall(t,x,y,view); ok.append(h is not None); v.append(h+n*up if h else Vector((x,y,0)))
    f=[q for q in ((i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1) for i in range(nx) for j in range(ny)) if all(ok[z] for z in q)]
    return obj(name,v,f,m,coll=c)
def line(name,pts,t,m,c,r=.006,up=0,view=False,step=.02):
    P=[]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        n=max(2,int(math.hypot(x1-x0,y1-y0)/step))
        for q in np.linspace(0,1,n):
            h,nn=fall(t,x0+(x1-x0)*q,y0+(y1-y0)*q,view)
            if h: P.append(h+nn*(up+r*.25))
    return tube(name,P,r,m,c)
def frame(name,outer,d,y0,y1,m,c,bevel=.01):
    """Square steel tube bent into an open shape in the x-z plane. d: how thick."""
    I=[]
    n=len(outer); P=[Vector(p) for p in outer]
    for i,p in enumerate(P):
        a=(P[i]-P[i-1]).normalized() if i else (P[1]-P[0]).normalized(); b=(P[i+1]-P[i]).normalized() if i<n-1 else a
        na,nb=Vector((a.y,-a.x)),Vector((b.y,-b.x)); q=(na+nb).normalized(); I.append(p+q*(d/max(.3,q.dot(na))))
    v=[(p.x,y,p.y) for y in (y0,y1) for p in P]+[(p.x,y,p.y) for y in (y0,y1) for p in I]; f=[]
    O0,O1,I0,I1=0,n,2*n,3*n
    for i in range(n-1):
        for a,b in ((O0,O1),(I0,I1),(O0,I0),(O1,I1)): f.append((a+i,a+i+1,b+i+1,b+i))
    f+=[(O0,O1,I1,I0),(O0+n-1,O1+n-1,I1+n-1,I0+n-1)]
    return obj(name,v,f,m,bevel=bevel,seg=2,coll=c)
def lathe(name,c0,prof,m,c,seg=72,caps=True):
    """Turned about an x axis through c0. prof: (x, radius)."""
    v=[(c0[0]+x,c0[1]+r*math.cos(2*math.pi*j/seg),c0[2]+r*math.sin(2*math.pi*j/seg)) for x,r in prof for j in range(seg)]; n=len(prof)
    return obj(name,v,[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]+([tuple(range(seg)),tuple(range((n-1)*seg,n*seg))] if caps else []),m,coll=c,autosmooth=30)
