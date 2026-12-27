from kit import *

def mats():
    M={}
    M['blue']=mat('blue',(.002,.135,.50),.30,.5,coat=1)
    M['black']=mat('black',(.012,.012,.014),.42,0,coat=.3,bump=dirt(3,.10,.3,.55))
    M['steel']=mat('steel',(.62,.63,.65),.34,1,bump=dirt(5,.18,.25,.5))
    M['alu']=mat('alu',(.72,.73,.75),.42,1,bump=dirt(7,.35,.35,.6))
    M['chrome']=mat('chrome',(.86,.87,.89),.07,1)
    M['glass']=mat('glass',(.006,.009,.012),.03,0,coat=1,spec=.8)
    M['rubber']=mat('rubber',(.014,.014,.015),.85)
    M['dark']=mat('dark',(.02,.021,.023),.7)
    M['frame']=mat('frame',(.03,.03,.032),.6,.2,bump=dirt(4,.4,.45,.8))
    M['amber']=mat('amber',(.62,.13,.0),.28,0,coat=.5,emit=(1,.26,.0),es=.32)
    M['red']=mat('red',(.42,.006,.008),.25,0,coat=.6,emit=(.8,.01,.01),es=.12)
    M['lamp']=mat('lamp',(.50,.54,.58),.10,.6,coat=1,emit=(1,.97,.9),es=.12)
    M['white']=mat('white',(.8,.81,.82),.25,0,coat=1)
    M['orange']=mat('orange',(.9,.13,.0),.4)
    def plate(m,n,l,b):
        t=n.new('ShaderNodeTexCoord'); sep=n.new('ShaderNodeSeparateXYZ'); l.new(t.outputs['Object'],sep.inputs[0])
        def mth(op,a,bv=None):
            x=n.new('ShaderNodeMath'); x.operation=op
            for i,q in enumerate((a,bv)):
                if q is None: continue
                if isinstance(q,(int,float)): x.inputs[i].default_value=q
                else: l.new(q,x.inputs[i])
            return x.outputs[0]
        # diamond plate: two sets of slanted lozenges on a checker
        S=9.0
        X,Y=sep.outputs['X'],sep.outputs['Y']
        u=mth('MULTIPLY',mth('ADD',X,Y),S); v=mth('MULTIPLY',mth('SUBTRACT',X,Y),S)
        fu=mth('SUBTRACT',mth('FRACT',u),.5); fv=mth('SUBTRACT',mth('FRACT',v),.5)
        chk=mth('MODULO',mth('ABSOLUTE',mth('ADD',mth('FLOOR',u),mth('FLOOR',v))),2)
        def loz(a,bb): return mth('SUBTRACT',1,mth('MINIMUM',mth('ADD',mth('POWER',mth('MULTIPLY',mth('ABSOLUTE',a),2.3),2),mth('POWER',mth('MULTIPLY',mth('ABSOLUTE',bb),7.5),2)),1))
        a=loz(fu,fv); c=loz(fv,fu)
        h=mth('ADD',mth('MULTIPLY',a,chk),mth('MULTIPLY',c,mth('SUBTRACT',1,chk)))
        bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.02
        l.new(h,bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
        # worn metal on the raised bits and down the wheel paths
        no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.6; no.inputs['Detail'].default_value=8; l.new(t.outputs['Object'],no.inputs['Vector'])
        path=mth('SUBTRACT',1,mth('MINIMUM',mth('MULTIPLY',mth('ABSOLUTE',mth('SUBTRACT',mth('ABSOLUTE',X),.72)),2.4),1))
        wear=mth('MULTIPLY',mth('ADD',mth('MULTIPLY',h,.9),.12),mth('MULTIPLY',mth('ADD',path,.35),mth('ADD',no.outputs[0],.1)))
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.012,.013,.016,1); mx.inputs[7].default_value=(.46,.48,.51,1)
        l.new(wear,mx.inputs[0]); l.new(mx.outputs[2],b.inputs['Base Color'])
        mr=n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.6; mr.inputs['To Max'].default_value=.3; l.new(wear,mr.inputs[0]); l.new(mr.outputs[0],b.inputs['Roughness'])
        l.new(wear,b.inputs['Metallic'])
    M['plate']=mat('plate',rough=.5,bump=plate)
    def mesh(m,n,l,b):
        t=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(26,1,26); mp.inputs['Rotation'].default_value=(0,math.pi/4,0); l.new(t.outputs['Object'],mp.inputs[0])
        k=n.new('ShaderNodeTexBrick'); k.offset=0; k.inputs['Color1'].default_value=(.004,.004,.005,1); k.inputs['Color2'].default_value=(.004,.004,.005,1); k.inputs['Mortar'].default_value=(.42,.43,.45,1)
        k.inputs['Mortar Size'].default_value=.12; k.inputs['Brick Width'].default_value=1; k.inputs['Row Height'].default_value=1; k.inputs['Scale'].default_value=1
        sw=n.new('ShaderNodeSeparateXYZ'); cb=n.new('ShaderNodeCombineXYZ'); l.new(mp.outputs[0],sw.inputs[0]); l.new(sw.outputs[0],cb.inputs[0]); l.new(sw.outputs[2],cb.inputs[1]); l.new(cb.outputs[0],k.inputs[0])
        l.new(k.outputs[0],b.inputs['Base Color']); b.inputs['Metallic'].default_value=.7
    M['mesh']=mat('mesh',rough=.3,bump=mesh)
    return M

def wheel(c,x,y,r,w,M,side,name='w'):
    cyl(name,(x,y,r),r,w,M['rubber'],'X',c,bevel=.05)
    cyl(name+'r',(x+side*w*.42,y,r),r*.62,w*.2,M['chrome'],'X',c,bevel=.02)

def build(M):
    # ── cab ────────────────────────────────────────────────────────────────
    C=coll('cab'); B=M['blue']
    # hood: from the grille (y=-.86) back to the cowl
    prof=[(-.86,.60,1.52),(-.80,.625,1.60),(-.6,.66,1.655),(-.2,.72,1.715),(.2,.78,1.77),(.55,.87,1.805),(.76,.95,1.825)]
    Body(prof,.62,3.1,.035).make('hood',B,C)
    # raised spine down the hood
    loft('spine',[shell(y,.30+.10*(y+.86),1.45,1.545+.105*(1-math.exp(-(y+.86)*2.2))+.155*(y+.86)/1.7+.035,4,16) for y in np.linspace(-.83,.72,10)],B,coll=C)
    # fenders
    for s in (-1,1):
        secs=[]
        for t in np.linspace(0,1,17):
            y=-.93+1.72*t; h=(math.sin(math.pi*min(1,max(0,.10+.86*t))))**.55
            w=.33*(1-.55*abs(2*t-.95)**5); xc=s*(.80-.05*(1-t)**2)
            secs.append(shell(y,max(.05,w),.62,.62+.60*h,2.5,20,x=xc))
        loft('fender',secs,B,coll=C)
        wheel(C,s*.98,-.02,.50,.28,M,s)
        # headlamp: clear lens with an amber corner
        ball('lamp',(s*.86,-.80,.98),(.17,.12,.10),M['lamp'],C,2.6)
        ball('turn',(s*1.02,-.70,.98),(.075,.13,.085),M['amber'],C,2.6)
        box('ltrim',s*.86-.2,s*.86+.2,-.84,-.62,.845,.885,M['chrome'],.01,coll=C)
        # badge and air intake on the side of the hood
        # tank and steps
        cyl('tank',(s*1.0,1.55,.62),.30,1.15,M['chrome'],'Y',C,bevel=.05)
        box('step',s*1.24-.10,s*1.24+.10,1.12,1.98,.50,.56,M['alu'],.01,coll=C)
        # mirrors
        mx=s*1.42
        tube('arm',[(s*.98,.82,2.35),(mx,.62,2.42),(mx,.62,1.62),(s*1.0,.80,1.55)],.016,M['chrome'],C)
        box('mir',mx-.10,mx+.10,.56,.64,1.70,2.30,M['chrome'],.035,coll=C)
        ball('mir2',(mx,.60,1.55),(.10,.05,.09),M['chrome'],C)
        # grab rail, door handle
        tube('grab',[(s*1.045,1.9,1.35),(s*1.075,1.95,1.4),(s*1.075,1.95,2.2),(s*1.03,1.9,2.25)],.014,M['chrome'],C)
    # bumper
    secs=[]
    for x in np.linspace(-1.24,1.24,25):
        a=abs(x)/1.24; y0=-1.20+.26*a**3.2
        secs.append([(x,y0+.03,.36),(x,y0,.42),(x,y0-.015,.62),(x,y0,.84),(x,y0+.05,.90),(x,-.80,.90),(x,-.80,.36)])
    loft('bumper',secs,M['chrome'],coll=C,bevel=.008)
    for s in (-1,1): box('tow',s*.3-.09,s*.3+.09,-1.23,-1.1,.52,.60,M['dark'],.01,coll=C)
    box('plate_or',.02-.16,.02+.16,-1.235,-1.215,.66,.80,mat('oplate',(.85,.42,.03),.5),.005,coll=C)
    # grille
    loft('gsur',[shell(y,w,.86,z,5,36) for y,w,z in ((-.98,.60,1.50),(-.99,.615,1.53),(-.92,.63,1.565),(-.80,.625,1.575))],M['chrome'],coll=C)
    loft('gmesh',[shell(y,w,.90,z,5,36) for y,w,z in ((-1.0,.52,1.44),(-.97,.525,1.445))],M['mesh'],coll=C)
    for x in np.linspace(-.43,.43,7): box('bar',x-.013,x+.013,-1.03,-.98,.92,1.42,M['chrome'],.006,coll=C)
    ball('gbadge',(0,-.985,1.50),(.085,.03,.03),M['red'],C)
    # cab body and greenhouse
    box('cabl',-1.03,1.03,.80,2.32,.85,1.82,B,.07,5,C,top=(.02,.0,.0))
    # greenhouse: pillars and roof
    v0=[(-1.0,.86,1.78),(1.0,.86,1.78),(1.0,2.31,1.78),(-1.0,2.31,1.78)]
    v1=[(-.86,1.18,2.62),(.86,1.18,2.62),(.88,2.29,2.62),(-.88,2.29,2.62)]
    obj('cabu',v0+v1,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],B,bevel=.085,seg=6,coll=C)
    # roof crown
    loft('roof',[shell(y,w,2.52,z,3.2,32,.03) for y,w,z in ((1.10,.80,2.64),(1.16,.86,2.70),(1.4,.885,2.735),(2.0,.89,2.74),(2.24,.87,2.71),(2.31,.82,2.64))],B,coll=C)
    for x in (-.5,-.25,0,.25,.5): box('rib',x-.012,x+.012,1.35,2.15,2.755,2.79,B,.01,coll=C)
    # windshield: curved, dark
    g=[];K=20
    for i in range(K+1):
        a=-1+2*i/K
        for t in np.linspace(0,1,8):
            w=.90+(.79-.90)*t; y=.90+(1.155-.90)*t-.065*(1-a*a); z=1.80+(2.575-1.80)*t
            g.append((a*w,y-.012,z))
    obj('wsh',g,[(i*8+j,i*8+j+1,(i+1)*8+j+1,(i+1)*8+j) for i in range(K) for j in range(7)],M['glass'],coll=C)
    loft('cowl',[shell(y,w,1.5,z,4,30,.03) for y,w,z in ((.72,.93,1.815),(.80,.95,1.83),(.92,.95,1.80))],M['dark'],coll=C)
    for s in (-1,1):
        tube('wiper',[(s*.10,.80,1.875),(s*.62,.855,1.93)],.011,M['steel'],C)
        obj('swin',[(s*1.0,.98,1.86),(s*1.0,1.98,1.86),(s*.90,1.94,2.5),(s*.90,1.22,2.5)],[(0,1,2,3)],M['glass'],coll=C)
    # stainless visor
    secs=[]
    for a in np.linspace(-1,1,25):
        x=a*.93; y=.80+.16*abs(a)**2.4; 
        secs.append([(x,y,2.50),(x,y-.004,2.525),(x*.95,1.14,2.70),(x*.95,1.14,2.675)])
    loft('visor',secs,M['steel'],coll=C)
    # five amber lights, horns, round lamps
    for x in (-.66,-.33,0,.33,.66): ball('clr',(x,1.24,2.775),(.062,.085,.05),M['amber'],C)
    for s in (-1,1):
        cyl('rl',(s*.5,1.36,2.86),.085,.09,M['chrome'],'Y',C,bevel=.02); ball('rlg',(s*.5,1.31,2.86),(.072,.02,.072),M['lamp'],C)
    cyl('horn',(.18,1.62,2.83),.028,.62,M['chrome'],'Y',C,r2=.02); cyl('hornb',(.18,1.30,2.83),.06,.05,M['chrome'],'Y',C,r2=.03)
    tube('ant',[(-.84,1.5,2.7),(-.86,1.75,3.3)],.006,M['dark'],C)
    # headache rack: black hoop with the light bar on top
    K=M['black']
    tube('hoop',[(-1.12,2.62,1.18),(-1.12,2.62,2.42),(-.90,2.62,2.80),(.90,2.62,2.80),(1.12,2.62,2.42),(1.12,2.62,1.18)],.062,K,C)
    box('rackp',-1.10,1.10,2.585,2.655,1.2,1.92,K,.015,coll=C)
    for s in (-1,1): box('gus',s*1.12-.05,s*1.12+.05,2.5,2.82,1.14,1.42,K,.02,coll=C)
    box('lbb',-.80,.80,2.50,2.76,2.87,2.93,M['dark'],.02,coll=C)
    cols=['amber','amber','lamp','amber','amber','lamp','amber','amber']
    for i,k in enumerate(cols):
        x=-.78+i*.195; box('lb%d'%i,x+.006,x+.189,2.51,2.75,2.925,3.02,M[k],.025,coll=C)
    # ── chassis: seen when the deck is back ─────────────────────────────────
    H=coll('chassis')
    for s in (-1,1):
        box('rail',s*.42-.045,s*.42+.045,2.3,7.9,.72,.98,M['frame'],.01,coll=H)
        box('sub',s*.50-.03,s*.50+.03,2.7,7.7,.98,1.06,M['alu'],.01,coll=H)
        for k in (0,.30): wheel(H,s*(.86+k),6.2,.49,.27,M,s)
        cyl('hub',(s*1.24,6.2,.49),.14,.10,M['chrome'],'X',H)
        box('tbox',s*1.05-.22,s*1.05+.22,2.85,4.75,.50,1.0,K,.02,coll=H)
        # the wrap's orange slashes on the toolbox lids
        for q in range(3): obj('sl',[(s*1.05-.2,3.0+q*.5,1.006),(s*1.05-.2,3.05+q*.5,1.006),(s*1.05+.2,3.5+q*.5,1.006),(s*1.05+.2,3.42+q*.5,1.006)],[(0,1,2,3)],M['orange'],coll=H)
        box('flap',s*1.0-.3,s*1.0+.3,6.86,6.88,.25,.95,M['rubber'],.005,coll=H)
        cyl('ram',(s*.22,4.9,.88),.055,2.4,M['chrome'],'Y',H)
        cyl('ramb',(s*.22,3.5,.88),.08,1.2,K,'Y',H)
    for y in (2.6,3.4,4.3,5.2,5.75,6.65,7.3,7.85): box('xm',-.42,.42,y-.05,y+.05,.74,.94,M['frame'],.01,coll=H)
    box('axle',-1.1,1.1,6.1,6.3,.40,.58,M['frame'],.06,coll=H)
    box('stinger',-.09,.09,7.6,8.7,.42,.56,K,.02,coll=H); box('stx',-.85,.85,8.6,8.74,.42,.54,K,.02,coll=H)
    box('tailb',-1.0,1.0,7.9,8.0,.62,.80,K,.01,coll=H)
    for s in (-1,1):
        for q in (0,.14): box('tl',s*.86-.05-s*q,s*.86+.05-s*q,8.0,8.02,.66,.76,M['red'],.01,coll=H)
    # ── deck ───────────────────────────────────────────────────────────────
    D=coll('deck'); y0,y1=2.78,9.15
    obj('floor',[(-1.16,y0,1.16),(1.16,y0,1.16),(1.16,y1-.75,1.16),(-1.16,y1-.75,1.16),(1.16,y1,1.04),(-1.16,y1,1.04)],[(0,1,2,3),(3,2,4,5)],M['plate'],smooth=False,coll=D)
    box('under',-1.16,1.16,y0,y1-.8,1.02,1.15,K,.01,coll=D)
    for s in (-1,1):
        x=s*1.225
        box('drail',x-.065,x+.065,y0-.02,y1-.75,1.0,1.245,M['alu'],.02,coll=D)
        box('drail2',x-.065,x+.065,y1-.76,y1-.02,.95,1.13,M['alu'],.02,coll=D)
        box('skirt',x+s*.05-.012,x+s*.05+.012,y0,y1-.3,.86,1.02,K,.005,coll=D)
        for y in np.linspace(y0+.5,y1-1.1,6):
            box('slot',x-.022,x+.022,y-.10,y+.10,1.22,1.25,M['dark'],.01,coll=D)
        for y in np.linspace(y0+.25,y1-.9,5): ball('mk',(x+s*.07,y,1.09),(.022,.05,.03),M['amber'],D)
        for y in (3.5,5.1,6.7,8.0): cyl('key',(s*.86,y,1.163),.055,.006,M['dark'],'Z',D,bevel=0)
    for x in (-.39,.39): box('seam',x-.005,x+.005,y0,y1-.75,1.158,1.164,M['dark'],0,coll=D)
    box('tailedge',-1.16,1.16,y1-.03,y1+.02,.98,1.05,M['alu'],.01,coll=D)
    # winch at the front of the deck
    cyl('winch',(0,2.93,1.30),.085,.46,M['steel'],'X',D); 
    for s in (-1,1): box('wm',s*.27-.035,s*.27+.035,2.82,3.04,1.16,1.44,K,.02,coll=D)
    cyl('cable',(0,2.93,1.30),.095,.30,M['alu'],'X',D)
    box('fair',-.16,.16,3.1,3.16,1.2,1.36,M['steel'],.015,coll=D)
