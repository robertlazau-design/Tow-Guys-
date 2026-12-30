from kit import *

def mats():
    M={}
    M['body']=mat('body',(.70,.71,.715),.30,0,coat=1)   # Truck 22 is white (Robert, Dec 30, 2026)
    M['gap']=mat('gap',(.006,.006,.007),.7)
    M['black']=mat('black',(.014,.014,.016),.40,0,coat=.3,bump=dirt(6,.05,.32,.48,12))
    M['steel']=mat('steel',(.62,.63,.65),.34,1,bump=dirt(16,.06,.26,.42,14))
    M['visor']=mat('visor',(.55,.56,.58),.30,1,bump=dirt(18,.05,.24,.34,.08))
    M['mirror']=mat('mirror',(.70,.71,.73),.20,1)
    M['lens']=mat('lens',(.34,.37,.40),.08,.75,coat=1,emit=(1,.97,.9),es=.05)
    M['alu']=mat('alu',(.66,.67,.69),.42,1,bump=dirt(22,.14,.34,.52,30))
    M['chrome']=mat('chrome',(.86,.87,.89),.07,1)
    M['glass']=mat('glass',(.006,.009,.012),.03,0,coat=1,spec=.8)
    M['rubber']=mat('rubber',(.014,.014,.015),.85)
    M['dark']=mat('dark',(.02,.021,.023),.7)
    M['frame']=mat('frame',(.03,.03,.032),.6,.2,bump=dirt(4,.4,.45,.8))
    M['amber']=mat('amber',(.58,.12,.0),.28,0,coat=.6,emit=(1,.24,.0),es=.16)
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
    """A tyre with square shoulders and grooves, and a steel rim."""
    h=w/2; g=[]
    for q in (-.56,-.19,.19,.56): g+=[(q*h-.007,r),(q*h-.005,r-.014),(q*h+.005,r-.014),(q*h+.007,r)]
    lathe(name,(x,y,r),[(-h*.92,r*.70),(-h,r*.86),(-h*.97,r-.022),(-h*.86,r)]+g+[(h*.86,r),(h*.97,r-.022),(h,r*.86),(h*.92,r*.70)],M['rubber'],c,caps=False)
    lathe(name+'r',(x+side*h*.80,y,r),[(-.02,r*.68),(.0,r*.68),(.012,r*.62),(-.03,r*.56),(-.04,r*.3),(.02,r*.24),(.03,r*.1)][::side],M['steel'],c)

def lightbar(C,M,y,z,w=.82):
    K,GAP=M['black'],M['gap']; e=w-.10; n=10; q=2*e/n
    def deck(name,g,z0,z1): prism(name,[(-e+g*.2,y-.14+g),(e-g*.2,y-.14+g),(w-g,y-.06+g*.4),(w-g,y+.06-g*.4),(e-g*.2,y+.14-g),(-e+g*.2,y+.14-g),(-w+g,y+.06-g*.4),(-w+g,y-.06+g*.4)],z0,z1,K,C,.006)
    deck('lbb',0,z,z+.043); deck('lbt',.035,z+.083,z+.106)
    for i in range(n):
        x=-e+i*q; m=M['lens'] if i in (2,7) else M['amber']
        for y0,y1 in ((y-.133,y-.07),(y+.07,y+.133)): box('lb%d'%i,x+.006,x+q-.006,y0,y1,z+.04,z+.094,m,.006,2,C)
    for s in (-1,1):
        for f in (-1,1): prism('lbc',[(s*(e+.008),y+f*.13),(s*(w-.008),y+f*.052),(s*(w-.055),y+f*.03),(s*(e-.01),y+f*.08)],z+.04,z+.094,M['amber'],C,.005)
    for x in (-e/2,0,e/2): box('lbj',x-.004,x+.004,y-.105,y+.105,z+.105,z+.109,GAP,0,coll=C)

def build(M):
    # ── cab ────────────────────────────────────────────────────────────────
    C=coll('cab'); B=M['body']; K=M['black']; D=M['dark']; GAP=M['gap']
    # hood: a long flat top with a corner down each side, and a raised middle
    def ys(p,n=26): return np.linspace(p[0][0],p[-1][0],n)
    H=[(-.88,.565,1.50),(-.83,.585,1.555),(-.5,.625,1.625),(0,.69,1.70),(.45,.77,1.765),(.775,.855,1.815)]
    hw=lambda y: float(pchip([p[0] for p in H],[p[1] for p in H],y)); hz=lambda y: float(pchip([p[0] for p in H],[p[2] for p in H],y))
    hood=loft('hood',[rsec(y,hw(y),.62,hz(y),.055,.025,tum=.03) for y in ys(H,34)],B,coll=C)
    dome=loft('dome',[rsec(y,.30+.115*(y+.8)/1.5,1.4,hz(y)+.030+.022*min(1,(y+.80)/.25),.014,.022) for y in np.linspace(-.80,.70,24)],B,coll=C)
    # fenders: flat on top, falling away to the outside, with a hard outer edge
    FY=[-.955,-.90,-.78,-.55,-.2,.12,.42,.62,.72]; FZ=[.86,.965,1.05,1.135,1.195,1.20,1.15,1.05,.92]; FX=[.98,1.03,1.085,1.135,1.165,1.175,1.175,1.17,1.165]
    fen=[]
    for s in (-1,1):
        secs=[]
        for y in np.linspace(FY[0],FY[-1],40):
            z=float(pchip(FY,FZ,y)); xo=float(pchip(FY,FX,y)); xi=min(.52,hw(max(-.88,min(.775,y)))-.06); r=.038
            h=[(xo-.01,.60),(xo,z-r)]+[(xo-r+r*math.cos(t),z-r+r*math.sin(t)) for t in np.linspace(.3,math.pi/2*.93,5)]
            h+=[(xo-r-(xo-r-xi)*q,z+.115*q**1.5) for q in (.1,.25,.45,.65,.85,1)]+[(xi,.60)]
            secs.append([(s*x,y,zz) for x,zz in h])
        f=loft('fender',secs,B,coll=C); fen.append(f)
        t=skin([f])
        # headlamp: a clear lens with two reflectors behind it, amber at the corner, in a dark frame
        drape('lframe',[(s*.635,-.925),(s*1.035,-.895),(s*1.135,-.50),(s*.70,-.70)],t,GAP,C,.003)
        drape('lens',[(s*.655,-.915),(s*.955,-.90),(s*1.035,-.59),(s*.715,-.715)],t,M['lens'],C,.007)
        drape('turn',[(s*.967,-.897),(s*1.02,-.885),(s*1.115,-.53),(s*1.047,-.585)],t,M['amber'],C,.007)
        for qx,qy,qr in ((.77,-.825,.050),(.905,-.80,.055)):
            h,n=fall(t,s*qx,qy)
            for rr,mm,u in ((qr,M['chrome'],.010),(qr*.62,D,.0125),(qr*.42,M['lamp'],.015)):
                ax=n.orthogonal().normalized(); bx=n.cross(ax); obj('refl',[h+n*u+(ax*math.cos(q)+bx*math.sin(q))*rr for q in np.linspace(0,2*math.pi,33)[:-1]],[tuple(range(32))],mm,smooth=False,coll=C)
        line('fseam',[(s*(hw(y)+.012),y) for y in np.linspace(-.80,.62,30)],t,GAP,C,.007)
        wheel(C,s*.98,-.02,.50,.28,M,s)
        # rubber hood latch
        box('latch',s*.90-.022,s*.90+.022,.60,.74,1.18,1.40,K,.008,coll=C)
        # fuel tank with its straps, and two steps
        cyl('tank',(s*1.0,1.55,.62),.30,1.15,M['chrome'],'Y',C,bevel=.03)
        for y in (1.18,1.92): cyl('strap',(s*1.0,y,.62),.307,.06,M['steel'],'Y',C,bevel=.004)
        box('step',s*1.23-.11,s*1.23+.11,1.10,2.0,.50,.55,M['alu'],.008,coll=C)
        for y in np.linspace(1.16,1.94,14): box('tread',s*1.23-.09,s*1.23+.09,y-.008,y+.008,.548,.558,D,.0,coll=C)
        # mirrors on their arms
        mx=s*1.42
        for z in (1.62,2.42): tube('arm',[(s*.98,.86,z-.04),(mx,.66,z)],.014,M['steel'],C)
        tube('armv',[(mx,.66,1.56),(mx,.66,2.44)],.014,M['steel'],C)
        box('mir',mx-.095,mx+.095,.575,.645,1.76,2.32,M['mirror'],.014,2,C); box('mirg',mx-.105,mx+.105,.64,.66,1.75,2.33,D,.006,coll=C)
        cyl('mir2',(mx,.61,1.63),.095,.05,M['mirror'],'Y',C,bevel=.012)
        tube('grab',[(s*1.045,1.9,1.35),(s*1.08,1.95,1.4),(s*1.08,1.95,2.2),(s*1.03,1.9,2.25)],.014,M['steel'],C)
    t=skin([hood,dome])
    line('domeL',[(-(.305+.115*(y+.8)/1.5),y) for y in np.linspace(-.78,.70,30)],t,GAP,C,.0035); line('domeR',[(.305+.115*(y+.8)/1.5,y) for y in np.linspace(-.78,.70,30)],t,GAP,C,.0035)
    # bumper: tall polished steel, flat across, folded back at the ends
    secs=[]
    for x in sorted(set([-1.25,-1.20,-.86,-.84,.84,.86,1.20,1.25]+list(np.linspace(-.8,.8,9)))):
        a=abs(x); y0=-1.24 if a<=.84 else -1.24+.34*((a-.84)/.41)**1.05
        secs.append([(x,y0+.05,.33),(x,y0,.37),(x,y0-.004,.60),(x,y0,.83),(x,y0+.035,.875),(x,max(y0+.10,-.90),.875),(x,max(y0+.10,-.90),.33)])
    loft('bumper',secs,M['chrome'],coll=C)
    for s in (-1,1): box('tow',s*.33-.10,s*.33+.10,-1.255,-1.1,.50,.60,GAP,.008,coll=C)
    box('plate_or',-.155,.155,-1.262,-1.243,.645,.80,mat('oplate',(.72,.30,.015),.5),.004,coll=C); box('plate_t',-.10,.10,-1.265,-1.255,.695,.745,D,.0,coll=C)
    # grille: a square polished surround, mesh behind upright bars
    loft('gsur',[rsec(y,w,.86,z,.045,.018) for y,w,z in ((-1.02,.585,1.485),(-1.015,.60,1.515),(-.985,.605,1.535),(-.86,.60,1.565))],M['chrome'],coll=C)
    box('gdark',-.515,.515,-1.034,-1.0,.92,1.425,GAP,.006,coll=C); box('gmesh',-.50,.50,-1.038,-1.0,.935,1.41,M['mesh'],0,coll=C)
    for x in np.linspace(-.40,.40,5): box('bar',x-.011,x+.011,-1.058,-1.03,.93,1.415,M['chrome'],.004,coll=C)
    ball('gbadge',(0,-1.0,1.485),(.082,.028,.024),M['red'],C)
    # cab: doors and belt line
    box('cabl',-1.03,1.03,.80,2.32,.85,1.80,B,.032,4,C,top=(.02,.0,.0)); 
    for s in (-1,1): box('belt',s*1.0-.035,s*1.0+.035,.96,2.02,1.79,1.812,K,.006,coll=C)
    v0=[(-.985,.87,1.78),(.985,.87,1.78),(.985,2.31,1.78),(-.985,2.31,1.78)]; v1=[(-.875,1.20,2.62),(.875,1.20,2.62),(.885,2.29,2.62),(-.885,2.29,2.62)]
    obj('cabu',v0+v1,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],B,bevel=.04,seg=4,coll=C)
    R=[(1.13,.83,2.60),(1.16,.865,2.655),(1.24,.885,2.69),(1.45,.895,2.705),(2.1,.895,2.705),(2.24,.89,2.685),(2.30,.87,2.62)]
    roof=loft('roof',[rsec(y,float(pchip([p[0] for p in R],[p[1] for p in R],y)),2.50,float(pchip([p[0] for p in R],[p[2] for p in R],y)),.05,.030) for y in list(np.linspace(1.13,1.24,8))+list(np.linspace(1.3,2.2,12))+[2.25,2.28,2.30]],B,coll=C); t=skin([roof])
    line('cap',[(-.86,1.47),(.86,1.47)],t,GAP,C,.005)
    for s in (-1,1): line('drip',[(s*.815,1.20),(s*.825,2.26)],t,GAP,C,.007)
    for x in (-.60,-.36,-.12,.12,.36,.60):
        z=fall(t,x,1.85)[0].z; box('rib',x-.030,x+.030,1.60,2.17,z-.02,z+.013,B,.009,2,C)
    # windshield: two flat panes that meet at a slight angle, black around the edge
    def pane(name,g,out,m):
        v=[];N=24
        for i in range(N+1):
            a=-1+2*i/N
            for q in np.linspace(0,1,8): v.append((a*((.895-g)*(1-q)+(.80-g)*q),.885+(1.185-.885)*q-.055*(1-abs(a)**1.6)-out,1.80+g*.8+(2.585-1.80-g*1.6)*q))
        return obj(name,v,[(i*8+j,i*8+j+1,(i+1)*8+j+1,(i+1)*8+j) for i in range(N) for j in range(7)],m,coll=C)
    pane('wsk',0,.004,K); pane('wsh',.035,.010,M['glass'])
    # cowl: louvred black panel, two wipers
    loft('cowl',[rsec(y,w,1.5,z,.02,.03) for y,w,z in ((.785,.90,1.800),(.80,.905,1.812),(.93,.905,1.812))],K,coll=C)
    for x in np.linspace(-.74,.74,30): box('lv',x-.007,x+.007,.80,.865,1.838-.03*(x/.9)**2,1.846-.03*(x/.9)**2,GAP,0,coll=C)
    for s in (-1,1):
        tube('wiper',[(s*.13-.02,.79,1.862),(s*.40,.845,1.945)],.010,K,C); tube('blade',[(s*.16,.812,1.905),(s*.70,.868,1.94)],.0085,GAP,C)
        obj('swin',[(s*1.0,.98,1.84),(s*1.0,1.98,1.84),(s*.905,1.94,2.5),(s*.905,1.24,2.5)],[(0,1,2,3)],M['glass'],coll=C)
    # visor: one folded sheet of steel
    secs=[]
    for a in (-1,-.985,-.70,-.68,-.35,0,.35,.68,.70,.985,1):
        x=a*.945; y=.80 if abs(a)<=.68 else .80+.17*(abs(a)-.68)/.32
        secs.append([(x,y,2.475),(x,y-.004,2.50),(x*.955,1.15,2.665),(x*.955,1.15,2.645)])
    vis=loft('visor',secs,M['visor'],coll=C); t=skin([vis])
    for s in (-1,1): line('fold',[(s*.655,.82),(s*.63,1.14)],t,GAP,C,.004)
    # five amber markers, two round lamps, two air horns
    for x in (-.70,-.35,0,.35,.70):
        box('clb',x-.036,x+.036,1.205,1.325,2.70,2.722,K,.006,2,C); box('clr',x-.028,x+.028,1.212,1.312,2.72,2.752,M['amber'],.010,3,C,top=(.006,.0,.035))
    for s in (-1,1):
        cyl('rl',(s*.525,1.42,2.83),.078,.085,M['steel'],'Y',C,bevel=.010); cyl('rlg',(s*.525,1.375,2.83),.066,.012,M['lens'],'Y',C,bevel=.004); cyl('rls',(s*.525,1.42,2.745),.018,.05,K,'Z',C)
    for x,L in ((.215,.60),(-.215,.46)):
        cyl('horn',(x,1.40+L/2,2.80),.022,L,M['chrome'],'Y',C,r2=.017,bevel=.002); cyl('hornb',(x,1.375,2.80),.052,.07,M['chrome'],'Y',C,r2=.024,bevel=.002); box('hornf',x-.03,x+.03,1.40+L*.7,1.45+L*.7,2.73,2.79,K,.004,coll=C)
    tube('ant',[(-.80,1.6,2.7),(-.82,1.85,3.3)],.005,D,C)
    # headache rack: square tube with mitred corners, light bar on top
    frame('rack',[(-1.18,1.16),(-1.18,2.44),(-.95,2.86),(.95,2.86),(1.18,2.44),(1.18,1.16)],.105,2.56,2.68,K,C,.010)
    box('rackp',-1.08,1.08,2.60,2.64,1.2,1.95,K,.006,coll=C); box('rackb',-1.08,1.08,2.57,2.67,1.93,2.02,K,.010,coll=C)
    for s in (-1,1):
        prism('gus',[(s*1.18,2.56),(s*1.06,2.56),(s*1.06,2.80),(s*1.18,2.80)],1.14,1.20,K,C,.006)
        for z in (1.35,2.3): 
            for y in (2.59,2.65): cyl('bolt',(s*1.0,2.555,z),.014,.012,M['steel'],'Y',C,seg=6,bevel=0)
    lightbar(C,M,2.63,2.872)
    # ── chassis: seen when the deck is back ─────────────────────────────────
    H=coll('chassis')
    for s in (-1,1):
        box('rail',s*.42-.045,s*.42+.045,2.3,7.9,.72,.98,M['frame'],.01,coll=H)
        box('sub',s*.50-.03,s*.50+.03,2.7,7.7,.98,1.06,M['alu'],.01,coll=H)
        for k in (0,.30): wheel(H,s*(.86+k),6.2,.49,.27,M,s)
        cyl('hub',(s*1.24,6.2,.49),.14,.10,M['chrome'],'X',H)
        box('tbox',s*1.05-.22,s*1.05+.22,2.85,4.75,.50,1.0,K,.008,2,H); box('tlid',s*1.05-.20,s*1.05+.20,2.87,4.73,.998,1.004,M['gap'],0,coll=H)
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
        box('drail',x-.065,x+.065,y0-.02,y1-.75,1.0,1.245,M['alu'],.007,2,D)
        box('drail2',x-.065,x+.065,y1-.76,y1-.02,.95,1.13,M['alu'],.007,2,D); box('lip',x-.004,x+.004,y0+.02,y1-.80,1.243,1.247,M['gap'],0,coll=D)
        box('skirt',x+s*.05-.012,x+s*.05+.012,y0,y1-.3,.86,1.02,K,.005,coll=D)
        for y in np.linspace(y0+.5,y1-1.1,6):
            box('slot',x-.024,x+.024,y-.11,y+.11,1.22,1.249,M['gap'],0,coll=D)
        for y in np.linspace(y0+.25,y1-.9,5): box('mk',x+s*.075-.012,x+s*.075+.012,y-.045,y+.045,1.06,1.11,M['amber'],.004,2,D)
        for y in (3.5,5.1,6.7,8.0): cyl('key',(s*.86,y,1.163),.055,.006,M['dark'],'Z',D,bevel=0)
    for x in (-.39,.39): box('seam',x-.005,x+.005,y0,y1-.75,1.158,1.164,M['dark'],0,coll=D)
    box('tailedge',-1.16,1.16,y1-.03,y1+.02,.98,1.05,M['alu'],.01,coll=D)
    # winch at the front of the deck
    cyl('winch',(0,2.93,1.30),.085,.46,M['steel'],'X',D); 
    for s in (-1,1): box('wm',s*.27-.035,s*.27+.035,2.82,3.04,1.16,1.44,K,.02,coll=D)
    cyl('cable',(0,2.93,1.30),.095,.30,M['alu'],'X',D)
    box('fair',-.16,.16,3.1,3.16,1.2,1.36,M['steel'],.015,coll=D)
