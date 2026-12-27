from kit import *

def paint(name,c,metal=.35): return mat('p_'+name,c,.30,metal,coat=1)

def sedan(name,color,M,metal=.35,kind='sedan'):
    """4.7 m car, middle at the origin, nose toward -y."""
    C=coll(name); P=paint(name,color,metal); G=M['glass']; D=M['dark']
    b=Body([(-2.34,.56,.60),(-2.31,.70,.66),(-2.2,.80,.74),(-1.95,.865,.80),(-1.5,.895,.87),(-1.0,.905,.93),(0,.912,.955),(1.0,.91,.97),(1.55,.895,.985),(2.0,.865,.975),(2.24,.80,.93),(2.33,.70,.86),(2.36,.56,.78)],.26,3.6,.035)
    if kind=='suv': b=Body([(-2.36,.60,.80),(-2.32,.76,.88),(-2.2,.86,.98),(-1.9,.91,1.05),(-1.3,.935,1.10),(0,.945,1.13),(1.4,.94,1.14),(2.1,.91,1.13),(2.32,.84,1.08),(2.38,.70,.98)],.32,4,.03)
    b.make('body',P,C)
    if kind=='suv': gl=[(-1.22,.80,1.10),(-.95,.79,1.30),(-.62,.765,1.55),(-.3,.75,1.70),(.3,.745,1.735),(1.5,.735,1.72),(1.95,.72,1.66),(2.18,.71,1.40),(2.3,.73,1.10)]; rf=(-.36,1.98); 
    else: gl=[(-1.08,.76,.93),(-.80,.745,1.11),(-.45,.70,1.31),(-.12,.665,1.415),(.3,.655,1.44),(.75,.655,1.42),(1.05,.67,1.33),(1.4,.71,1.14),(1.72,.75,.97)]; rf=(-.14,.86)
    g=Body(gl,.7,3.0,.03); g.make('glass',G,C)
    g.make('roof',P,C,y0=rf[0],y1=rf[1],grow=.012)
    # pillars
    for s in (-1,1):
        for ya,yb in ((gl[0][0],rf[0]+.02),(rf[1]-.02,gl[-1][0]-.02)):
            P0=[]
            for t in np.linspace(0,1,14):
                y=ya+(yb-ya)*t; w,z=g.at(y); P0.append((s*(w*.905),y,g.z(w*.905,y)))
            tube('pil',P0,.034,P,C)
        
        # mirrors, lamps, wheels
        ball('mir',(s*1.0,gl[0][0]+.30,b.at(-.8)[1]+.10),(.115,.085,.075),P,C,2.6)
        x0,x1=sorted((s*.40,s*.84)); patch('hl',b,x0,x1,-2.30,-2.02,M['lamp'],C,skew=s*.22)
        x0,x1=sorted((s*.46,s*.86)); patch('tl',b,x0,x1,2.14,2.335,M['red'],C,skew=-s*.12)
        for y in (-1.42,1.42): wheel(C,s*.83,y,.33 if kind!='suv' else .37,.22,M,s)
        b.seam('hs',[(s*.62,-2.12),(s*.70,-1.6),(s*.74,-1.08)],D,C,.006)
        b.seam('ts',[(s*.66,1.72),(s*.66,2.2)],D,C,.006)
        b.seam('crease',[(s*.30,-2.1),(s*.40,-1.1)],P,C,.012,-.004)
    b.seam('hf',[(-.62,-2.12),(.62,-2.12)],D,C,.006); b.seam('tr',[(-.66,2.2),(.66,2.2)],D,C,.006)
    ball('gr',(0,-2.33,.60),(.42,.03,.075),D,C,4)
    box('pl',-.16,.16,-2.375,-2.36,.40,.50,M['white'],.004,coll=C)
    if kind=='suv':
        for s in (-1,1): tube('rr',[(s*.60,y,g.z(.60,y)+.05) for y in np.linspace(-.2,1.9,12)],.022,M['steel'],C)
    for s in (-1,1): 
        y0=gl[0][0]; tube('wp',[(s*.08-.1,y0+.0,g.z(.1,y0)+.02),(s*.08+.42,y0+.10,g.z(.45,y0+.10)+.02)],.007,D,C)
    return C
from truck import wheel

def ram_front(C,P,M,two=None):
    """Heavy pickup nose and crew cab. Front axle at y=0, nose toward -y."""
    D=M['dark']
    b=Body([(-1.03,.72,1.12),(-.98,.86,1.20),(-.8,.93,1.25),(-.3,.97,1.285),(.3,.985,1.31),(.95,.99,1.33),(1.6,1.0,1.30),(3.2,1.0,1.30),(3.28,.98,1.28)],.55,4.4,.03)
    b.make('body',P,C)
    # raised hood centre
    loft('scoop',[shell(y,.42,1.1,b.z(.3,y)+.045*math.sin(math.pi*(y+.95)/1.8)**.4,5,20) for y in np.linspace(-.93,.80,16)],P,coll=C)
    gl=[(.78,.86,1.32),(1.0,.845,1.52),(1.25,.82,1.74),(1.5,.80,1.89),(1.9,.795,1.94),(2.8,.79,1.93),(3.05,.785,1.88),(3.2,.80,1.6),(3.26,.82,1.32)]
    g=Body(gl,.9,3.6,.025); g.make('glass',M['glass'],C); g.make('roof',P,C,y0=1.46,y1=3.1,grow=.012)
    for s in (-1,1):
        for ya,yb in ((.78,1.48),(3.06,3.26)):
            tube('pil',[(s*g.at(y)[0]*.93,y,g.z(g.at(y)[0]*.93,y)) for y in np.linspace(ya,yb,12)],.045,P,C)
        fl=Body([(-.62,.10,.95),(-.45,.15,1.06),(0,.17,1.12),(.45,.15,1.06),(.62,.10,.95)],.55,2.6,0)
        loft('flare',[shell(y,fl.at(y)[0],.55,fl.at(y)[1],2.6,16,x=s*.98) for y in np.linspace(-.62,.62,14)],two or P,coll=C)
        wheel(C,s*.98,0,.44,.27,M,s)
        ball('hl',(s*.75,-.97,1.03),(.17,.07,.10),M['lamp'],C,3); ball('tn',(s*.90,-.93,1.03),(.05,.07,.09),M['amber'],C,3)
        box('mh',s*1.27-.12,s*1.27+.12,.86,.95,1.40,1.72,M['black'],.035,coll=C); tube('ma',[(s*.95,1.0,1.42),(s*1.2,.92,1.5)],.022,M['black'],C)
        b.seam('hs',[(s*.74,-.9),(s*.80,.0),(s*.82,.85)],D,C,.007)
    loft('grl',[shell(y,.60,.72,1.18,5,24) for y in (-1.06,-1.0)],M['chrome'],coll=C); loft('grl2',[shell(y,.54,.76,1.14,5,24) for y in (-1.075,-1.05)],M['mesh'],coll=C)
    for z in (.88,1.02): box('gb',-.54,.54,-1.10,-1.06,z-.015,z+.015,M['chrome'],.008,coll=C)
    secs=[]
    for x in np.linspace(-1.02,1.02,19):
        a=abs(x)/1.02; y0=-1.26+.18*a**3; secs.append([(x,y0+.02,.42),(x,y0,.48),(x,y0,.66),(x,y0+.04,.72),(x,-.85,.72),(x,-.85,.42)])
    loft('bmp',secs,M['chrome'],coll=C)
    for x in (-.5,-.17,.17,.5): ball('clr',(x,1.52,1.975),(.045,.06,.03),M['amber'],C)
    return b,g

def pickup(name,M):
    C=coll(name); P=paint('pk',(.60,.60,.58),.05); T=paint('pk2',(.10,.075,.055),.3)
    ram_front(C,P,M,T)
    x=1.0
    for s in (-1,1):
        box('bs',s*.93-.075,s*.93+.075,3.32,5.42,.62,1.33,P,.04,coll=C)
        box('cap',s*.93-.07,s*.93+.07,3.36,5.38,1.325,1.345,M['dark'],.01,coll=C)
        loft('df',[shell(y,.24*(1-abs((y-4.2)/.72)**6)**.3+.02,.55,1.10-.12*abs((y-4.2)/.72)**3,3,16,x=s*1.04) for y in np.linspace(3.5,4.9,16)],T,coll=C)
        wheel(C,s*1.06,4.2,.44,.34,M,s); ball('tl',(s*.93,5.42,1.05),(.06,.03,.16),M['red'],C,4)
    box('bf',-.86,.86,3.34,5.4,.80,.86,M['dark'],.01,coll=C)
    for q in np.linspace(-.72,.72,9): box('br',q-.03,q+.03,3.4,5.36,.86,.875,M['black'],.008,coll=C)
    box('bh',-.95,.95,3.32,3.40,.62,1.33,P,.03,coll=C); box('tg',-.88,.88,5.36,5.45,.66,1.33,P,.03,coll=C)
    box('rb',-1.0,1.0,5.5,5.68,.48,.62,M['chrome'],.03,coll=C)
    return C

def wrecker(name,M):
    C=coll(name); P=paint('wr',(.62,.635,.655),.05); K=M['black']
    ram_front(C,P,M)
    for s in (-1,1):
        box('wb',s*.95-.24,s*.95+.24,3.36,5.75,.60,1.16,P,.05,4,C)
        box('lid',s*.95-.20,s*.95+.20,3.45,5.62,1.155,1.17,M['alu'],.008,coll=C)
        loft('df',[shell(y,.26*(1-abs((y-4.35)/.75)**6)**.3+.02,.55,1.14-.10*abs((y-4.35)/.75)**3,3,16,x=s*1.08) for y in np.linspace(3.62,5.08,16)],P,coll=C)
        wheel(C,s*1.10,4.35,.45,.34,M,s); box('tl',s*1.0-.12,s*1.0+.12,5.75,5.78,.9,1.0,M['red'],.01,coll=C)
    box('bed',-.72,.72,3.36,5.72,.80,.92,M['plate'],.01,coll=C)
    box('hr',-1.08,1.08,3.34,3.44,1.1,2.02,K,.03,coll=C)
    tube('hp',[(-1.02,3.42,1.2),(-1.02,3.5,2.08),(1.02,3.5,2.08),(1.02,3.42,1.2)],.05,K,C)
    box('lbb',-.74,.74,3.36,3.62,2.10,2.15,M['dark'],.02,coll=C)
    for i,k in enumerate(['amber','amber','lamp','amber','amber','lamp','amber','amber']):
        q=-.72+i*.18; box('lb%d'%i,q+.006,q+.174,3.37,3.61,2.145,2.24,M[k],.025,coll=C)
    # boom and winches
    box('mast',-.30,.30,3.7,4.3,.92,1.30,K,.04,coll=C)
    for s in (-1,1): cyl('drum',(s*.2,4.0,1.40),.13,.30,M['steel'],'X',C)
    v=[(-.16,3.9,1.35),(.16,3.9,1.35),(.16,3.9,1.62),(-.16,3.9,1.62),(-.12,6.3,2.05),(.12,6.3,2.05),(.12,6.3,2.25),(-.12,6.3,2.25)]
    obj('boom',v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],K,bevel=.03,coll=C)
    for s in (-1,1): cyl('shv',(s*.16,6.28,2.18),.12,.06,M['red'],'X',C); tube('cb',[(s*.2,4.0,1.52),(s*.16,6.22,2.32),(s*.16,6.45,1.0)],.012,M['steel'],C)
    box('sting',-.08,.08,5.7,7.25,.36,.48,K,.02,coll=C); box('xbar',-.95,.95,7.15,7.30,.36,.46,K,.02,coll=C)
    for s in (-1,1): box('claw',s*.85-.11,s*.85+.11,7.25,7.8,.30,.38,M['alu'],.02,coll=C)
    return C

def bike(name,M):
    C=coll(name); P=paint('bk',(.01,.15,.62),.4); W=paint('bkw',(.66,.68,.70),.3); K=M['black']; ST=mat('strap',(.22,.70,.02),.7)
    def tyre(y,r,w):
        bpy.ops.mesh.primitive_torus_add(location=(0,y,r),rotation=(0,math.pi/2,0),major_radius=r-w/2,minor_radius=w/2,major_segments=56,minor_segments=18)
        o=bpy.context.object; o.data.materials.append(M['rubber']); [setattr(p,'use_smooth',True) for p in o.data.polygons]
        for c in o.users_collection: c.objects.unlink(o)
        C.objects.link(o); cyl('h',(0,y,r),r*.62,w*.5,M['steel'],'X',C)
    tyre(-.86,.33,.17); tyre(.86,.34,.26)
    Body([(-.98,.05,.80),(-.92,.13,.88),(-.78,.24,1.0),(-.55,.31,1.08),(-.32,.30,1.04),(-.16,.24,.98)],.42,2.6,.02).make('fair',P,C,30,28)
    for s in (-1,1):
        loft('cheek',[shell(y,.045,.8,z,2.4,10,x=s*x) for y,x,z in ((-.88,.10,.93),(-.74,.20,1.03),(-.55,.255,1.09),(-.36,.25,1.06))],W,coll=C)
        ball('hl',(s*.10,-.90,.90),(.07,.05,.045),M['lamp'],C)
    Body([(-.80,.07,1.0),(-.62,.155,1.16),(-.44,.18,1.24)],.8,2.4,.02).make('scr',M['glass'],C,14,20)
    Body([(-.30,.14,1.0),(-.14,.215,1.10),(.12,.20,1.06),(.32,.11,.92)],.5,2.6,.03).make('tank',P,C,24,28)
    Body([(-.26,.055,1.02),(-.12,.07,1.13),(.12,.065,1.09),(.28,.05,.97)],.6,2.4,.02).make('str',W,C,14,16)
    cyl('cap',(0,-.10,1.155),.045,.02,M['steel'],'Z',C)
    Body([(.24,.12,.90),(.42,.175,.92),(.62,.15,.95),(.74,.11,1.0)],.6,3,.0).make('seat',M['dark'],C,16,18)
    Body([(.62,.14,.94),(.84,.13,1.04),(1.08,.07,1.10),(1.16,.03,1.10)],.78,2.6,0).make('tail',P,C,18,18); ball('tl',(0,1.15,1.08),(.06,.03,.03),M['red'],C)
    ball('eng',(0,.06,.45),(.30,.42,.28),K,C,3)
    for s in (-1,1):
        tube('bar',[(s*.13,-.46,1.10),(s*.24,-.40,1.06)],.022,M['steel'],C); tube('gr',[(s*.24,-.40,1.06),(s*.42,-.30,1.02)],.034,K,C)
        tube('lev',[(s*.26,-.46,1.06),(s*.41,-.40,1.03)],.010,M['steel'],C)
        tube('ma',[(s*.20,-.72,1.08),(s*.38,-.72,1.18)],.014,K,C); ball('mi',(s*.43,-.70,1.19),(.095,.045,.05),K,C)
        tube('fk',[(s*.12,-.52,1.0),(s*.12,-.86,.35)],.030,M['steel'],C); tube('swa',[(s*.13,.2,.42),(s*.15,.86,.34)],.04,M['steel'],C)
        box('peg',s*.34-.07,s*.34+.07,.30,.35,.42,.46,M['alu'],.01,coll=C)
        tube('strap',[(s*.36,-.34,1.03),(s*1.02,-1.35,.03)],.026,ST,C); tube('strap2',[(s*.14,.86,.66),(s*1.02,1.55,.03)],.026,ST,C)
    cyl('ex',(.24,.78,.64),.07,.56,M['steel'],'Y',C)
    return C

def digger(name,M):
    C=coll(name); W=paint('dw',(.56,.55,.50),.05); R=paint('dr',(.55,.015,.012),.05); K=M['black']; S=paint('ds',(.62,.62,.60),.05)
    for s in (-1,1):
        loft('trk',[shell(y,.19,.04,.56*(1-abs(y/1.02)**7)**.25+.05,5,18,x=s*.78) for y in np.linspace(-1.0,1.0,22)],M['rubber'],coll=C)
        for y in np.linspace(-.86,.86,17): box('cl',s*.78-.19,s*.78+.19,y-.03,y+.03,.55,.63,M['rubber'],.01,coll=C)
    box('ucar',-.62,.62,-.5,.5,.25,.5,K,.04,coll=C); cyl('turn',(0,0,.62),.48,.16,K,'Z',C)
    # house: red below, white above, rounded tail at the front of the truck
    def ring(z,g=0):
        p=[]
        for i in range(40):
            a=2*math.pi*i/40; x,y=math.cos(a),math.sin(a); e=2/3.6
            p.append((( .86+g)*math.copysign(abs(x)**e,x),(.92+g)*math.copysign(abs(y)**e,y)-.12,z))
        return p
    loft('hr',[ring(.70,-.04),ring(.74),ring(1.02),ring(1.04,-.01)],R,coll=C); loft('hw',[ring(1.03,-.02),ring(1.06),ring(1.34),ring(1.42,-.06)],W,coll=C)
    box('eng',-.62,.66,-.93,-.35,1.38,1.56,W,.10,5,C); 
    for q in np.linspace(-.4,.4,7): box('vent',q-.03,q+.03,-.86,-.60,1.555,1.57,K,.004,coll=C)
    box('seat',-.52,-.08,-.12,.32,1.42,1.62,K,.08,4,C); box('seatb',-.52,-.08,-.24,-.10,1.5,2.05,K,.06,4,C)
    for s in (-1,1):
        tube('post',[(-.30+s*.42,-.32,1.45),(-.30+s*.42,-.38,2.30)],.035,W,C)
        tube('lev',[(-.30+s*.30,.25,1.4),(-.30+s*.30,.32,1.85)],.018,K,C)
    box('canopy',-.80,.20,-.55,.62,2.28,2.36,W,.07,5,C)
    # boom: up and back over the deck, arm down, bucket curled
    def arm(n,p,q,w0,w1,h0,h1,m):
        p,q=Vector(p),Vector(q); d=(q-p).normalized(); u=d.cross(Vector((1,0,0))).normalized(); u=u if u.z>0 else -u
        v=[]; 
        for c,w,h in ((p,w0,h0),(q,w1,h1)):
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)): v.append(c+Vector((a*w,0,0))+u*(b*h))
        obj(n,v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,bevel=.02,coll=C)
    X=.22
    box('kp',X-.17,X+.17,.72,1.05,.72,1.15,R,.04,coll=C)
    arm('b1',(X,.92,1.0),(X,1.75,2.15),.11,.10,.16,.17,S); arm('b2',(X,1.72,2.12),(X,3.05,2.35),.10,.085,.17,.11,S)
    arm('a1',(X,2.88,2.52),(X,3.35,1.05),.085,.07,.13,.09,S)
    tube('r1',[(X,1.2,1.6),(X,2.1,2.45)],.05,M['chrome'],C); tube('r2',[(X,2.05,2.48),(X,2.9,2.66)],.045,M['chrome'],C); tube('hose',[(X-.06,1.2,1.5),(X-.08,1.9,2.36),(X-.07,2.9,2.6)],.02,K,C)
    secs=[]
    for x in np.linspace(X-.38,X+.38,9): secs.append([(x,3.05+.36*math.cos(a)+.12,.42+.34*math.sin(a)) for a in np.linspace(-2.4,1.0,12)]+[(x,3.10+.30*math.cos(a)+.12,.42+.28*math.sin(a)) for a in np.linspace(1.0,-2.4,12)])
    loft('bkt',secs,M['frame'],coll=C)
    # blade
    box('blade',-.9,.9,-1.55,-1.47,.05,.42,R,.03,coll=C); 
    for s in (-1,1): box('ba',s*.4-.05,s*.4+.05,-1.5,-.4,.22,.34,R,.02,coll=C)
    return C
