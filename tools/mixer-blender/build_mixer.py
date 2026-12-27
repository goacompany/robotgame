import os,sys,math
D=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D,'frame_kit.py')).read())
# Slabshot (concrete mixer) modelled in Blender.
# TRUCK: one group per transforming part ('t_<part>'), authored in truck space (x across, y up, z forward, ground y=0);
#   the export moves each group to its part's car-mode origin (CP). Right-side parts only where the left is a mirror.
# ROBOT: one group per bone ('r_<bone>'), bone-local coordinates, right side for limbs (mirrored in the game).
# Materials: paint (purple), white (drum), black, frame, gun, silver, chrome, glass, dark, light, amber, tail, plate, yellow, rubber, eye.
CP={'cab':(0,1.15,2.72),'lampR':(.82,.85,2.72),'wind':(0,2.2,2.72),'roof':(0,2.72,2.0),'backU':(0,2.2,1.26),'backL':(0,1.2,1.28),
    'chassis':(0,.85,-.6),'drumR':(0,2.15,-.95),'chute':(0,0,0),'aframe':(0,1.8,-2.95),'doorR':(1.01,1.925,2.02),'fenderR':(1.04,.874,2.0),
    'tankR':(.78,1.15,.42),'tankL':(-.78,1.15,.42),'covFR':(.9,1.1,-1.45),'covRR':(.9,1.1,-2.5),'lbarR':(.55,.85,-3.08),
    'cabSR':(.82,1.15,2.7945),'windSR':(.82,2.2,2.6812),'backLSR':(.85,1.2,1.36),'chxA':(.9,.55,-.45),'chxB':(-.9,.55,-.45),'backUSR':(.862,2.2,1.2),'doorFR':(1.01,1.925,2.02)}
def sym(pts): return pts+[(-x,y,z) for x,y,z in pts if abs(x)>1e-6]
def done(g,m,o,bev=.006,seg=1):
    # truck parts: rounded edges, smooth over folds of up to 40 degrees
    t=g[0] in 'tw'; finish(o,bev,min(seg,3) if t else seg)
    if t: o.data.set_sharp_from_angle(angle=math.radians(40))
    put(g,m,o); return o
def rnd(o,w,seg=4,ang=30):
    # rounded outer edges: applied before panel-line booleans so the seams stay crisp
    m=o.modifiers.new('rb','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(ang); m.use_clamp_overlap=True
    C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=m.name); return o
def cyl(ax,c,r,a,b,n=20,r2=None,rot=None):
    # prism / cone along axis ax from a to b; c = the two other coordinates in order (x,y,z minus ax)
    r2=r if r2 is None else r2; rot=math.pi/n if rot is None else rot; P=[]
    for t,rr in ((a,r),(b,r2)):
        for i in range(n):
            th=2*math.pi*i/n+rot; u,v=rr*math.cos(th),rr*math.sin(th)
            if ax=='x': P.append((t,c[0]+u,c[1]+v))
            elif ax=='y': P.append((c[0]+u,t,c[1]+v))
            else: P.append((c[0]+u,c[1]+v,t))
    return hl(P)
def bar(a,b,r,n=6,rot=0):
    a=Vector(a); b=Vector(b); d=b-a; R=Tm(*a)@(Vector((0,1,0)).rotation_difference(d.normalized()).to_matrix().to_4x4())
    return hl([(r*math.cos(i*2*math.pi/n+rot),y,r*math.sin(i*2*math.pi/n+rot)) for y in (0,d.length) for i in range(n)],R)
def mirror_x(o):
    for v in o.data.vertices: v.co.x=-v.co.x
    o.data.flip_normals(); return o
def solid_rev(name,prof,a0,a1,n,t,M):
    # half (or partial) shell of revolution around the local z axis: prof [(z,r)], angles a0..a1 (x=r cos a, y=r sin a),
    # thickness t inward; closed solid. M maps local game coords -> part game coords.
    bm=bmesh.new(); O=[];I=[]
    for k in range(n+1):
        a=a0+(a1-a0)*k/n; ro=[];ri=[]
        for z,r in prof:
            for rr,L in ((r,ro),(r-t,ri)):
                p=M@Vector((rr*math.cos(a),rr*math.sin(a),z)); L.append(bm.verts.new(G(*p)))
        O.append(ro); I.append(ri)
    m=len(prof)
    for k in range(n):
        for j in range(m-1):
            bm.faces.new((O[k][j],O[k+1][j],O[k+1][j+1],O[k][j+1])); bm.faces.new((I[k][j],I[k][j+1],I[k+1][j+1],I[k+1][j]))
        bm.faces.new((O[k][0],I[k][0],I[k+1][0],O[k+1][0])); bm.faces.new((O[k][m-1],O[k+1][m-1],I[k+1][m-1],I[k][m-1]))
    for k in (0,n):
        for j in range(m-1): bm.faces.new((O[k][j],O[k][j+1],I[k][j+1],I[k][j]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    return link(name,bm)

def lathe(name,prof,n,M):
    # closed profile [(z,r)] revolved all the way round the local z axis; M maps local -> part game coords
    bm=bmesh.new(); R=[]
    for k in range(n):
        a=2*math.pi*k/n; R.append([bm.verts.new(G(*(M@Vector((r*math.cos(a),r*math.sin(a),z))))) for z,r in prof])
    m=len(prof)
    for k in range(n):
        A=R[k];B=R[(k+1)%n]
        for j in range(m):
            j1=(j+1)%m; bm.faces.new((A[j],B[j],B[j1],A[j1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    return link(name,bm)

# ---- clean outer skin of the truck (V392): rounded panels, one bumper bent round the corner of the cab ----
def rpoly(P,r=.03,n=4):
    # polygon with rounded corners: P [(a,b) or (a,b,r)]
    out=[]
    for i,p in enumerate(P):
        rr=p[2] if len(p)>2 else r; a=Vector(P[i-1][:2]); c=Vector(P[(i+1)%len(P)][:2]); b=Vector(p[:2])
        if rr<=0: out.append(tuple(b)); continue
        u=(a-b).normalized(); v=(c-b).normalized(); th=math.acos(max(-1,min(1,u.dot(v)))); d=min(rr/math.tan(th/2),(a-b).length*.49,(c-b).length*.49)
        p0=b+u*d; p1=b+v*d
        for k in range(n+1): t=k/n; q=p0*(1-t)**2+b*2*t*(1-t)+p1*t*t; out.append((q.x,q.y))
    return out
def prism(P,a,b,ax='z'):
    # 2D outline pushed from a to b along ax; outline coordinates: z (x,y), x (y,z), y (x,z)
    f={'z':lambda p,t:(p[0],p[1],t),'x':lambda p,t:(t,p[0],p[1]),'y':lambda p,t:(p[0],t,p[1])}[ax]; bm=bmesh.new()
    A=[bm.verts.new(G(*f(p,a))) for p in P]; B=[bm.verts.new(G(*f(p,b))) for p in P]; n=len(P)
    bm.faces.new(A); bm.faces.new(B[::-1])
    for i in range(n): bm.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return link('prism',bm)
def frame2(P,Q,a,b,ax='z'):
    # a frame between two outlines with the same number of points (P outside, Q inside)
    f={'z':lambda p,t:(p[0],p[1],t),'x':lambda p,t:(t,p[0],p[1])}[ax]; bm=bmesh.new(); n=len(P); assert n==len(Q)
    R=[[bm.verts.new(G(*f(p,t))) for p in L] for L,t in ((P,a),(P,b),(Q,b),(Q,a))]
    for A,B in zip(R,R[1:]+R[:1]):
        for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return link('frame2',bm)
def bevel(o,w,seg=3,ang=60):
    m=o.modifiers.new('bv','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(ang); C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=m.name); return o
def arc(prof,a0,a1,n,cy,cz):
    # closed section [(x,r)] swept round the axle (y cy, z cz); angle 0 = up, positive = forward
    bm=bmesh.new(); R=[]
    for k in range(n+1): a=a0+(a1-a0)*k/n; R.append([bm.verts.new(G(x,cy+r*math.cos(a),cz+r*math.sin(a))) for x,r in prof])
    m=len(prof); bm.faces.new(R[0]); bm.faces.new(R[-1][::-1])
    for A,B in zip(R,R[1:]):
        for j in range(m): bm.faces.new((A[j],B[j],B[(j+1)%m],A[(j+1)%m]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return link('arc',bm)
def cutx(o,x,keep):
    bm=bmesh.new(); bm.from_mesh(o.data); r=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=Vector((x,0,0)),plane_no=Vector((-keep,0,0)),clear_outer=True)
    ed=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
    if ed: bmesh.ops.holes_fill(bm,edges=ed,sides=0)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
# the bumper's plan: straight across the front, then a quarter ellipse to the cab's flank; laid out flat as u (way along it), y, o (out of the surface)
BU,BZ,BA,BB=.80,2.965,.285,.262
BL_=[(BU+BA*math.sin(t*math.pi/80),BZ-BB+BB*math.cos(t*math.pi/80)) for t in range(41)]; BLL=[BU]
for a_,b_ in zip(BL_,BL_[1:]): BLL.append(BLL[-1]+math.hypot(b_[0]-a_[0],b_[1]-a_[1]))
BE=BLL[-1]
def bplan(u):
    s=-1 if u<0 else 1; u=abs(u)
    if u<=BU: return s*u,BZ,0.,1.
    if u>=BE: return s*(BU+BA),BZ-BB-(u-BE),s*1.,0.
    for k in range(40):
        if u<=BLL[k+1]:
            t=(u-BLL[k])/(BLL[k+1]-BLL[k]); a,b=BL_[k],BL_[k+1]; T=(k+t)*math.pi/80; nx,nz=math.sin(T)/BA,math.cos(T)/BB; l=math.hypot(nx,nz)
            return s*(a[0]+(b[0]-a[0])*t),a[1]+(b[1]-a[1])*t,s*nx/l,nz/l
BYS=(.49,.51,.55,.64,1.04,1.07,1.09)
def bo(y):      # how far the surface falls back: rolled under at the bottom, laid back a little at the top
    P=((.40,-.075),(.47,-.030),(.49,-.017),(.51,-.008),(.55,-.001),(.64,0),(1.04,0),(1.07,-.003),(1.09,-.008),(1.105,-.014))
    for a,b in zip(P,P[1:]):
        if y<=b[0]: return a[1]+(b[1]-a[1])*max(0,y-a[0])/(b[0]-a[0])
    return P[-1][1]
def bwrap(o,fine=True):
    bm=bmesh.new(); bm.from_mesh(o.data); xs=[v.co.x for v in bm.verts]
    def bis(co,no): bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=co,plane_no=no)
    for k in range(0,41,4 if fine else 5):
        for s in (1,-1):
            if min(xs)<s*BLL[k]<max(xs): bis(Vector((s*BLL[k],0,0)),Vector((1,0,0)))
    if fine:
        for y in BYS: bis(Vector((0,0,y)),Vector((0,0,1)))
    for v in bm.verts:
        u,y,d=v.co.x,v.co.z,-v.co.y; x,z,nx,nz=bplan(u); d+=bo(y)*max(0,min(1,(d+.10)/.10)); v.co=G(x+nx*d,y,z+nz*d)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def bump_part(kind):
    # upper (painted, its ends rise and carry the headlamps) or lower (black) part of the bumper, still flat
    sy=lambda P:P+[(-p[0],)+tuple(p[1:]) for p in reversed(P)]
    if kind=='up': o=prism(rpoly(sy([(BE,.622,.004),(BE,1.105,.004),(.598,1.105,.03),(.574,.80,.03)]),.01),-.10,0)
    else: o=prism(rpoly(sy([(BE,.470,.004),(BE,.612,.004)]),.004),-.10,-.006)
    return o
# =====================================================================================================================
# TRUCK
# =====================================================================================================================
if want('truck'):
    NS=36   # segments per drum half (72 round)
    # ---------------- cab face -> chest: one smooth panel with the grille let into it ----------------
    g='t_cab'
    f=chopped('cf',(-1.06,1.06,.5225,1.70,2.62,2.9),symm([((1.06,1,2.78),(1,0,1.1)),((0,1.70,2.9),(0,1,1.6)),((1.06,1.7,2.8),(1,1,.4))]))
    rnd(f,.07,6)
    sy=lambda P:P+[(-p[0],)+tuple(p[1:]) for p in reversed(P)]
    GR=lambda e:rpoly(sy([(.535+e,.815-e),(.535+e,1.10+e*.4),(.69+e,1.215+e*.4),(.69+e,1.45+e)]),.035+e*.5,5)
    boolean(f,prism(GR(0),2.84,3.0))
    # outer strips (outside x .82) fold 180 deg on a vertical hinge into a pocket behind the cab face (robot mode):
    # the strip is a thin skin (front + corner), the centre keeps its face and gets the pocket, open at the side and back
    sk=f.copy(); sk.data=f.data.copy(); [c.objects.link(sk) for c in f.users_collection]
    boolean(sk,box(.8185,1.3,.3,2.0,2.76,3.1),'INTERSECT')
    boolean(sk,chopped('sc',(.7,1.026,.3,2.0,2.4,2.845),[((1.0365,1,2.754),(1,0,1.1))]))
    for s_ in (1,-1):
        boolean(f,box(min(s_*.82,s_*1.3),max(s_*.82,s_*1.3),.3,2.0,2.4,3.1))
        boolean(f,box(min(s_*.575,s_*.83),max(s_*.575,s_*.83),.4,1.85,2.5,2.83))
    done(g,'paint',f,0); done('t_cabSR','paint',sk,0)
    put(g,'dark',prism(GR(-.002),2.836,2.85))
    # cowl trim under the windscreen: closes the gap between the cab's face and the screen
    for g_,x0,x1 in (('t_cab',-.82,.82),('t_cabSR',.8185,.965)): done(g_,'black',box(x0,x1,1.697,1.713,2.796,2.846),.004,2)
    # grille: slim frame let into the opening, five broad blades
    put(g,'gun',bevel(frame2(GR(-.0015),GR(-.030),2.86,2.908),.007))
    wg=lambda y:.535-.028 if y<1.11 else .535-.028+(.155)*min(1,(y-1.11)/.11)
    for i in range(6):
        y=.875+i*.098; w=min(wg(y-.03),wg(y+.03))
        b=hl([(s_*w,y+dy,z) for s_ in (1,-1) for dy,z in ((-.036,2.852),(.030,2.852),(-.036,2.880),(-.026,2.896),(.004,2.896),(.030,2.866))]); done(g,'black',b,.006,3)
    # emblem: a hexagon on the panel over the grille
    hx=lambda r:[(r*math.sin(k*math.pi/3),1.545+r*math.cos(k*math.pi/3)) for k in range(6)]
    e1=prism(hx(.058),2.893,2.910); boolean(e1,prism(hx(.040),2.88,2.95)); done(g,'chrome',e1,.003,2); put(g,'dark',prism(hx(.041),2.893,2.902)); e2=prism(hx(.022),2.893,2.909); done(g,'chrome',e2,.003,2)
    # ---------------- bumper: one part bent round the cab's corners; its middle stays on the cab face, the ends with the headlamps are the knee lamps ----------------
    LP=rpoly([(.655,.862),(1.075,.862),(1.075,.985),(1.03,1.03),(.668,1.03)],.022,4)        # headlamp
    FG=rpoly([(.70,.515),(.90,.515),(.90,.577),(.70,.577)],.014,3); IN=rpoly([(-.46,.512),(.46,.512),(.46,.580),(-.46,.580)],.016,3)
    def bend(o,x0,x1):
        bwrap(o)
        if x0 is not None: cutx(o,x0,1)
        if x1 is not None: cutx(o,x1,-1)
        return o
    for g,x0,x1 in (('t_cab',-.56,.56),('t_lampR',.56,None)):
        u=bump_part('up'); l=bump_part('low')
        if x0>0: boolean(u,prism(LP,-.058,.1)); boolean(l,prism(FG,-.04,.1))
        else: boolean(l,prism(IN,-.05,.1))
        rnd(u,.012,3); rnd(l,.009,2)
        done(g,'paint',bend(u,x0,x1),0); done(g,'black',bend(l,x0,x1),0)
        put(g,'dark',bend(prism(rpoly([(-BE+.004,.60),(BE-.004,.60),(BE-.004,.635),(-BE+.004,.635)],.002),-.09,-.02),x0,x1))    # floor of the joint between the two
    g='t_cab'
    put(g,'dark',box(-.461,.461,.511,.581,2.90,2.921))
    for y in (.532,.560): done(g,'gun',box(-.4595,.4595,y-.005,y+.005,2.918,2.940),.002)
    g='t_lampR'
    ins=lambda P,e:[(p[0]+(e if p[0]<.86 else -e),p[1]+(e if p[1]<.94 else -e)) for p in P]
    put(g,'dark',bwrap(prism([(q[0],q[1]) for q in LP],-.070,-.050)))
    def lampbox(x0,x1,y0,y1,m1,m2):     # one light: bright rim, glowing face
        b=prism(rpoly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],.010,3),-.052,-.022); boolean(b,prism(rpoly([(x0+.009,y0+.009),(x1-.009,y0+.009),(x1-.009,y1-.009),(x0+.009,y1-.009)],.006,3),-.034,0)); done(g,m1,bwrap(b),0)
        put(g,m2,bwrap(prism(rpoly([(x0+.020,y0+.018),(x1-.020,y0+.018),(x1-.020,y1-.018),(x0+.020,y1-.018)],.006,2),-.036,-.031)))
    lampbox(.690,.795,.915,1.005,'chrome','light'); lampbox(.810,.915,.915,1.005,'chrome','light')
    put(g,'light',bwrap(prism(rpoly([(.675,.878),(1.055,.878),(1.055,.892),(.675,.892)],.003,2),-.052,-.020)))     # daytime light along the lower edge
    put(g,'amber',bwrap(prism(rpoly([(.945,.918),(1.050,.918),(1.050,.978),(1.022,1.004),(.945,1.004)],.006,2),-.052,-.036)))
    put(g,'glass',bwrap(prism([(q[0]*.998+.0017,q[1]*.996+.0038) for q in LP],-.014,-.010)))
    put(g,'dark',bwrap(prism(FG,-.05,-.035))); put(g,'light',bwrap(prism(rpoly([(.72,.536),(.88,.536),(.88,.556),(.72,.556)],.004,2),-.038,-.026)))
    # ---------------- windshield frame -> folds inside the cab: glass, rubber gasket, centre post, parked wipers ----------------
    g='t_wind'
    zf=lambda y:2.80-.1176*(y-1.70)
    fr=hl([(s_*x,y,zf(y)-d) for s_ in (1,-1) for y in (1.70,2.72) for x,d in ((1.0,0),(1.034,.009),(1.052,.026),(1.0575,.045),(1.0575,.060))])
    WS=lambda e:rpoly([(-.935+e,1.79+e),(.935-e,1.79+e),(.925-e,2.61-e),(-.925+e,2.61-e)],.07-e*.6,5)
    boolean(fr,prism(WS(0),2.4,3.0)); done(g,'paint',fr,.006,2)
    def tilt(o,d):      # a flat piece built at z 0 laid into the screen's plane
        for v in o.data.vertices: v.co.y=-(zf(v.co.z)-d-v.co.y)
        return o
    put(g,'glass',tilt(prism(WS(-.004),0,.012),.030))
    put(g,'dark',tilt(frame2(WS(.0008),WS(.026),0,.014),.014))
    gz=lambda y,o=0:zf(y)-.018+o
    for xp in (-.78,.08):
        z0=gz(1.835,.012); put(g,'black',cyl('z',(xp,1.835),.022,z0-.016,z0+.010,12))
        put(g,'black',bar((xp,1.835,z0+.004),(xp+.62,1.875,gz(1.875,.016)),.009,6))
        put(g,'black',hl([(xp+x,y,gz(y,o)) for x in (.10,.68) for y in (1.866,1.880) for o in (.004,.018)]))
    # ---------------- roof -> back plate: sun visor, marker lamps, hatch, beacons, air horns ----------------
    g='t_roof'
    rf=chopped('rf',(-1.06,1.06,2.67,2.8,1.22,2.78),symm([((0,2.8,2.78),(0,1,1.4)),((1.06,2.8,0),(1,1,0))])); done(g,'paint',rf,.05,5)
    vs=hl([(s_*x,y,z) for s_ in (1,-1) for x,y,z in ((1.0,2.688,2.72),(1.0,2.735,2.72),(.99,2.728,2.835),(.985,2.700,2.862),(.99,2.690,2.850))]); done(g,'black',vs,.010,3)      # sun visor
    for x in (-.62,0,.62): done(g,'amber',box(x-.055,x+.055,2.706,2.717,2.84,2.8635),.002)
    wd=hl([(x*k,y,z) for x in (1,-1) for k,y,z in ((.80,2.795,2.36),(.86,2.795,1.27),(.74,2.898,1.66),(.74,2.898,1.30))]); done(g,'paint',wd,.03,3)
    put(g,'dark',hl([(x*k,2.795+.1452*(2.36-z)+o,z) for x in (1,-1) for k,z in ((.52,2.26),(.50,1.78)) for o in (.0,.004)]))      # smoked panel in its slope
    for s in (1,-1): put(g,'amber',cbox(min(s*.42,s*.66),max(s*.42,s*.66),2.89,2.910,1.36,1.40,.004))
    # ---------------- cab back walls ----------------
    g='t_backU'
    w=box(-1.05,1.05,1.75,2.65,1.2,1.3); done(g,'paint',w,.035,4)
    put(g,'dark',box(-.34,.34,2.15,2.45,1.19,1.205)); put(g,'glass',box(-.32,.32,2.17,2.43,1.188,1.2))
    for x in (-.8,.8): put(g,'frame',box(x-.06,x+.06,1.8,2.6,1.185,1.2))
    g='t_backL'
    w=box(-1.05,1.05,.62,1.7,1.28,1.36); done(g,'paint',w,.03,4)
    for y in (.8,1.05,1.3,1.55): put(g,'frame',box(-.95,.95,y,y+.06,1.27,1.28))
    # ---------------- chassis: ladder frame + mixer subframe (cut into the legs in robot mode) ----------------
    g='t_chassis'
    for s in (1,-1):
        X=lambda a,b_:(min(s*a,s*b_),max(s*a,s*b_))
        done(g,'frame',box(*X(.4825,.62),.7225,.9775,-3.0975,1.8975),.008)
        for y in (.72,.95): put(g,'gun',box(*X(.48,.7),y,y+.03,-3.1,1.9))
        for z in [-2.9+k*.35 for k in range(14)]: put(g,'chrome',cyl('x',(.85,z),.014,*X(.62,.635),6))   # frame bolts
        # mixer subframe sill on top of the rail
        done(g,'gun',box(*X(.46,.6),.98,1.06,-2.38,.42),.006)
        # side toolbox hung off the rail under the drum (behind the thigh in robot mode)
        done(g,'gun',box(*X(.62,.885),.812,1.058,-.8,-.33),.012)
        done(g,'paint',cbox(*X(.880,.9),.826,1.044,-.788,-.342,.008),.004,2); done(g,'black',cbox(*X(.895,.908),.985,1.010,-.62,-.51,.004),.002)
        # floor: chequer-plate deck between the rails behind the cab (legs/forearms/waist back plates in robot mode)
        done(g,'gun',box(*X(.03,.48),.72,.745,-3.08,.53),.004)
        for k in range(72):
            z=-3.02+k*.0495; a=.25 if k%2 else -.25
            for x0 in (.07,.19,.31):
                cx=s*(x0+.04); put(g,'frame',hl([(cx+dx*math.cos(a)-dz*math.sin(a),y,z+dx*math.sin(a)+dz*math.cos(a)) for dx in (-.04,.04) for dz in (-.007,.007) for y in (.745,.751)]))
    for k in range(6): put(g,'gun',box(-.5,.5,.76,.92,-2.9+k*.95,-2.8+k*.95))
    for z in (-2.3,-1.85,-1.4,-.95,-.5,-.05,.36): done(g,'frame',box(-.46,.46,1.0,1.06,z-.04,z+.04),.004)
    # front pedestal + planetary gearbox that drives the drum
    pd=chopped('pd',(-.74,.74,1.06,2.32,1.28,1.6),symm([((.74,2.32,0),(1,.8,0))])); done(g,'paint',pd,.05,4)
    put(g,'gun',box(-.5,.5,1.5,2.1,1.22,1.28))
    gb=cyl('z',(0,2.3),.34,.95,1.3,24); done(g,'frame',gb,.012)
    for a in range(12):
        c,s_=math.cos(a*math.pi/6),math.sin(a*math.pi/6)
        put(g,'frame',hl([(c*r-s_*t,2.3+s_*r+c*t,z) for r in (.33,.37) for t in (-.018,.018) for z in (.98,1.27)]))
    put(g,'gun',cyl('z',(0,2.3),.24,.82,.95,20))
    for a in range(8): put(g,'chrome',cyl('z',(.27*math.cos(a*math.pi/4),2.3+.27*math.sin(a*math.pi/4)),.025,.93,.97,8))
    put(g,'gun',cyl('x',(2.05,1.12),.09,.3,.46,12)); put(g,'dark',bar((.38,2.05,1.14),(.42,1.70,1.16),.022)); put(g,'dark',bar((.42,1.712,1.158),(.44,1.32,1.275),.022))
    # battery box with two entry treads under the cab's back
    for s_ in (1,-1):
        X=lambda a,b_:(min(s_*a,s_*b_),max(s_*a,s_*b_))
        bx=box(*X(.64,.90),.43,.75,.60,1.36)
        for y in (.50,.645): boolean(bx,box(*X(.80,1.0),y,y+.075,.66,1.30))
        done(g,'black',bx,.012,3)
        for y in (.50,.645): done(g,'gun',box(*X(.802,.892),y-.002,y+.008,.664,1.296),.002)
    # ---------------- drum halves: smooth plain shell, weld seams, roller ring, mixing fins in the mouth ----------------
    for side in ('drumR',):
        g='t_'+side
        M=Tm(0,2.15,-.95)@Rm(.1,'X')
        prof0=[(-1.94,.5),(-1.8,.52),(-1.3,.75),(-.8,.97),(.8,.97),(1.075,.85),(1.35,.72),(1.47,.7)]
        def r0(z):
            for (z0,r0_),(z1,r1) in zip(prof0,prof0[1:]):
                if z0<=z<=z1: return r0_+(r1-r0_)*(z-z0)/(z1-z0)
            return prof0[-1][1]
        # dense profile with the cone/barrel kinks rounded off (a few smoothing passes, ends kept)
        zs=[-1.94,-1.9,-1.86]+[-1.82+k*.06 for k in range(55) if -1.82+k*.06<1.45]+[1.47]
        rs=[r0(z) for z in zs]
        for _ in range(5): rs=[rs[0]]+[(rs[i-1]+2*rs[i]+rs[i+1])/4 for i in range(1,len(rs)-1)]+[rs[-1]]
        rs=[min(r,.97) for r in rs]
        prof=list(zip(zs,rs))
        sh=solid_rev('drum',prof,-math.pi/2,math.pi/2,NS,.03,M); finish(sh,0,1); put(g,'white',sh)
        def rz(z):
            for (z0,r0),(z1,r1) in zip(prof,prof[1:]):
                if z0<=z<=z1: return r0+(r1-r0)*(z-z0)/(z1-z0)
            return prof[-1][1]
        def helix(st,z0,z1,turn,w,h0,h1,rad=False,step=.03):
            # ribbon along a=st+z*turn on the drum (rad=False: band lying on the surface, w along z, h0..h1 above it;
            # rad=True: blade standing inward from the inner wall, w thick, from radius-h0 down to radius-h1); clipped to x>=0
            bm=bmesh.new(); rows=[]; n=max(2,int((z1-z0)/step))
            for k in range(n+1):
                z=z0+(z1-z0)*k/n; a=st+z*turn; R=[]
                Q=((-w/2,h0),(w/2,h0),(w/2,h1),(-w/2,h1))
                for dz,dh in Q:
                    r=rz(z+dz)+dh if not rad else rz(z+dz)-.03-dh
                    R.append(bm.verts.new(G(*(M@Vector((r*math.cos(a),r*math.sin(a),z+dz))))))
                rows.append(R)
            for A,B in zip(rows,rows[1:]):
                for i in range(4): j=(i+1)%4; bm.faces.new((A[i],A[j],B[j],B[i]))
            bm.faces.new(rows[0]); bm.faces.new(list(reversed(rows[-1])))
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=Vector((.0015,0,0)),plane_no=Vector((1,0,0)),clear_inner=True)
            bmesh.ops.holes_fill(bm,edges=bm.edges,sides=0)
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            return link('hx',bm)
        for st in (0,math.pi):
            o=helix(st+1.0,-1.98,-1.62,4.0,.025,0,.16,rad=True,step=.02); put(g,'gun',o)   # mixing fins seen in the mouth
        # weld seams and the roller ring
        for z,r,w,t,m_ in ((-.8,.973,.018,.012,'silver'),(.8,.973,.018,.012,'silver')):
            put(g,m_,solid_rev('sm',[(z-w/2,r),(z+w/2,r)],-math.pi/2,math.pi/2,NS,r-rz(z)+.002,M))
        put(g,'gun',solid_rev('rg',[(-.6,1.005),(-.5,1.005)],-math.pi/2,math.pi/2,NS,.037,M))
        # front head with drive flange and bolt ring; rear neck ring; dark drum interior behind the mouth
        put(g,'paint',solid_rev('fh',[(1.47,.7),(1.52,.66),(1.5575,.4)],-math.pi/2,math.pi/2,NS,.04,M))
        put(g,'gun',solid_rev('fc',[(1.54,.41),(1.56,.41)],-math.pi/2,math.pi/2,NS,.4,M))
        for k in range(6):
            a=-math.pi/2+math.pi*(k+.5)/6; put(g,'chrome',hl([tuple(M@Vector((rr*math.cos(a+da),rr*math.sin(a+da),z))) for rr in (.5,.53) for da in (-.04,.04) for z in (1.5,1.53)]))
        put(g,'gun',solid_rev('rn',[(-1.98,.545),(-1.9,.545)],-math.pi/2,math.pi/2,NS,.065,M))
        put(g,'dark',solid_rev('in',[(-1.64,.6),(-1.62,.6)],-math.pi/2,math.pi/2,NS,.59,M))
    # ---------------- discharge chute + charge hopper = back cannon (authored in the part's own frame) ----------------
    g='t_chute'
    put(g,'paint',cyl('z',(0,0),.21,-.3,.86,24)); put(g,'gun',cyl('z',(0,0),.27,.82,.98,24)); put(g,'bore',cyl('z',(0,0),.15,.9,.99,16))
    put(g,'chrome',cyl('z',(0,0),.245,.97,.985,24))
    for z in (-.05,.3,.6): put(g,'frame',cyl('z',(0,0),.225,z-.03,z+.03,24))
    tr=hl([(x,y,z) for z in (-.1,.95) for x,y in ((-.27,-.06),(.27,-.06),(-.23,-.24),(.23,-.24))]); done(g,'gun',tr,.025,3)
    for z in (.1,.45,.8): put(g,'frame',box(-.25,.25,-.25,-.06,z-.02,z+.02))
    for s in (1,-1): done(g,'paint',cbox(min(s*.2,s*.23),max(s*.2,s*.23),-.17,.17,-.04,.94,.012),.006,2)      # side cheeks
    hp=cyl('y',(0,-.35),.46,.6,.12,32,.18); hi=cyl('y',(0,-.35),.41,.62,.15,32,.14); boolean(hp,hi); done(g,'paint',hp,.012,3)
    rm_=cyl('y',(0,-.35),.48,.58,.64,32); boolean(rm_,cyl('y',(0,-.35),.43,.5,.7,32)); done(g,'gun',rm_,.006)
    put(g,'dark',cyl('y',(0,-.35),.16,.1,.14,16))
    done(g,'gun',cbox(-.16,.16,-.16,.16,-.48,-.14,.02),.004)
    put(g,'frame',cyl('z',(0,0),.19,-.32,-.26,24))                       # swivel ring
    # ---------------- spare chute extensions hung under the drum (both sides) -> slide onto the shoulder cannon in robot mode ----------------
    for g,sx,r in (('t_chxA',1,.19),('t_chxB',-1,.165)):
        cx=sx*.9
        # hollow barrel: open bore at both ends, dark baffle deep inside so the muzzle reads as a hole
        tb=cyl('z',(cx,.55),r,-.7675,-.1325,24); boolean(tb,cyl('z',(cx,.55),r-.04,-.8,-.1,24)); done(g,'paint',tb,.008)
        for z0,z1 in ((-.77,-.72),(-.18,-.13)):
            rg=cyl('z',(cx,.55),r+.022,z0,z1,24); boolean(rg,cyl('z',(cx,.55),r-.02,z0-.03,z1+.03,24)); done(g,'gun',rg,.006)
        ln=cyl('z',(cx,.55),r-.04,-.765,-.135,24); boolean(ln,cyl('z',(cx,.55),r-.06,-.8,-.1,24)); put(g,'bore',ln)   # bore liner
        put(g,'bore',cyl('z',(cx,.55),r-.06,-.47,-.43,20))
        cr=cyl('z',(cx,.55),r+.008,-.3,-.28,24); boolean(cr,cyl('z',(cx,.55),r-.02,-.33,-.25,24)); put(g,'chrome',cr)
        for z in (-.62,-.26): put(g,'gun',box(cx-.035,cx+.035,.55+r-.02,.811,z-.03,z+.03))
    # ---------------- rear pedestal: box-section A-frame, crossmembers, ladder, work lamp ----------------
    g='t_aframe'
    for s in (1,-1):
        done(g,'paint',bar((s*.74,.88,-2.98),(s*.36,2.72,-2.98),.075,4,math.pi/4),.025,3)
        put(g,'gun',hl([(s*x,y,z) for x,y in ((.62,.88),(.86,.88),(.7,1.18)) for z in (-2.93,-3.03)]))     # foot gusset
        done(g,'gun',box(min(s*.2,s*.235),max(s*.2,s*.235),.9,2.5,-3.138,-3.103),.006,2)
        put(g,'gun',box(min(s*.22,s*.4),max(s*.22,s*.4),2.42,2.46,-3.12,-3.02))                           # ladder top hooks
    done(g,'paint',cbox(-.52,.52,2.25,2.36,-3.05,-2.91,.015),.02,3); done(g,'paint',cbox(-.72,.72,1.2,1.3,-3.05,-2.91,.015),.02,3)
    for k in range(6): put(g,'gun',cyl('x',(1.0+k*.27,-3.12),.022,-.2,.2,8))
    put(g,'gun',cbox(-.12,.12,2.36,2.42,-3.04,-2.94,.01)); put(g,'light',box(-.09,.09,2.37,2.41,-3.045,-3.04))
    # ---------------- door: one clean skin, its front edge along the windscreen; big window, one shut line, sunk handle, camera arm ----------------
    g='t_doorR'
    zd=lambda y:2.778 if y<1.70 else 2.778-.1176*(y-1.70)
    dr=prism([(1.2,1.26),(2.67,1.26),(2.67,zd(2.67)),(1.70,2.778),(1.2,2.778)],.96,1.06,'x'); rnd(dr,.030,4)
    DW=lambda e:rpoly([(1.945+e,1.56+e),(2.575-e,1.56+e),(2.575-e,2.570-e*1.1),(1.955+e,2.645-e*1.1),(1.845+e,2.655-e*1.1),(1.845+e,2.26+e*.6),(1.945+e,2.12+e*.6)],.045-e*.4,5)
    DL=lambda e:rpoly([(1.232+e,1.475+e),(2.628-e,1.475+e),(2.628-e,2.634-e),(1.72,2.735-e),(1.232+e,2.735-e)],.05-e,5)
    boolean(dr,prism(DW(0),.9,1.1,'x'))                                       # a real opening: the cab interior shows through the glass
    gv=prism(DL(0),1.05,1.1,'x'); boolean(gv,prism(DL(.007),1.0,1.2,'x')); boolean(dr,gv)            # the shut line
    HN=rpoly([(1.735,1.56),(1.795,1.56),(1.795,1.80),(1.735,1.80)],.024,4); boolean(dr,prism(HN,1.035,1.1,'x')); done(g,'paint',dr,0)
    put(g,'black',frame2(DL(.0005),DL(.0065),1.049,1.0515,'x'))
    put(g,'black',bevel(frame2(DW(.0008),DW(.018),1.036,1.056,'x'),.003,2))
    put(g,'glass',prism(DW(.004),1.040,1.045,'x'))
    put(g,'dark',prism([(q[0]*.9995+.0009,q[1]*.9995+.0008) for q in HN],1.030,1.0365,'x')); done(g,'black',cbox(1.044,1.0605,1.757,1.780,1.585,1.775,.006),.003,2)
    done(g,'black',prism(rpoly([(1.203,1.32),(1.226,1.32),(1.226,2.70),(1.203,2.70)],.006,2),1.04,1.0665,'x'),.003,2)              # sill trim over the wheel arch
    done(g,'black',cyl('y',(1.074,1.36),.010,1.44,2.40,12),.003); [done(g,'black',cbox(1.05,1.082,y,y+.030,1.346,1.374,.004),.003) for y in (1.435,2.375)]      # grab rail
    done(g,'black',cbox(1.052,1.085,2.37,2.47,2.44,2.54,.008),.006,2)                                      # foot of the rear-view camera arm
    done(g,'black',hl([(1.07,y,z) for y in (2.40,2.44) for z in (2.46,2.52)]+[(1.27,y,z) for y in (2.375,2.405) for z in (2.46,2.56)]),.008,2)
    done(g,'black',hl([(1.24,2.35,2.43),(1.24,2.42,2.43),(1.24,2.35,2.56),(1.24,2.41,2.56),(1.24,2.38,2.62),(1.40,2.36,2.43),(1.40,2.41,2.43),(1.40,2.365,2.53),(1.40,2.405,2.53),(1.40,2.385,2.57)]),.014,3)
    put(g,'glass',cyl('z',(1.32,2.385),.020,2.422,2.432,16)); put(g,'gun',cyl('z',(1.32,2.385),.026,2.425,2.434,16))
    # ---------------- cab fender with the front arch -> shoulder pad: painted like the cab, black lip round the arch, runs on into the bumper ----------------
    g='t_fenderR'
    fd=prism([(.5,1.26),(1.19,1.26),(1.19,2.699),(.5,2.699)],.95,1.084,'x'); done(g,'paint',box(.95,1.0605,1.110,1.198,2.66,2.777),.006,2); boolean(fd,cyl('x',(.5,1.95),.612,.9,1.2,48)); rnd(fd,.014,3); done(g,'paint',fd,0)
    A9=math.pi/2
    lp=arc([(1.0,.600),(1.088,.600),(1.104,.604),(1.1125,.615),(1.1125,.635),(1.106,.650),(1.094,.658),(1.076,.660),(1.0,.660)],-A9,A9,40,.5,1.95); done(g,'black',lp,0)
    done(g,'amber',cbox(1.075,1.0895,1.128,1.150,1.86,2.04,.004),.002)
    # ---------------- side tanks: water tank (right), fuel tank (left) -> thigh armour ----------------
    g='t_tankR'
    PT=[(-.08,.0),(-.079,.10),(-.070,.20),(-.050,.265),(-.018,.302),(.022,.318),(.06,.32),(.78,.32),(.818,.318),(.858,.302),(.890,.265),(.910,.20),(.919,.10),(.92,.0)]
    tk=lathe('tk',[(z,max(r,.004)) for z,r in PT],48,Tm(.78,1.15,0)); done(g,'paint',tk,0)
    for z in (.13,.71): done(g,'gun',lathe('st',[(z-.026,.317),(z+.026,.317),(z+.026,.326),(z-.026,.326)],48,Tm(.78,1.15,0)),.002)
    done(g,'gun',cyl('y',(.78,.42),.062,1.44,1.498,24),.008,3); done(g,'black',cyl('y',(.78,.42),.045,1.49,1.516,24),.006,2)
    g='t_tankL'
    ft=chopped('ft',(-1.06,-.5,.84,1.48,-.04,.88),[]); done(g,'silver',ft,.085,6)
    for z in (.13,.71):
        st=box(-1.066,-.494,.834,1.486,z-.026,z+.026); m_=st.modifiers.new('b','BEVEL'); m_.width=.09; m_.segments=6; m_.limit_method='WEIGHT'
        at=st.data.attributes.new('bevel_weight_edge','FLOAT','EDGE')
        for e in st.data.edges:
            a_,b_=[st.data.vertices[q].co for q in e.vertices]; at.data[e.index].value=1. if abs(a_.y-b_.y)>.04 else 0.
        C.view_layer.objects.active=st; bpy.ops.object.modifier_apply(modifier='b'); done(g,'gun',st,.002)
    done(g,'gun',cyl('y',(-.78,.35),.062,1.46,1.508,24),.008,3); done(g,'black',cyl('y',(-.78,.35),.045,1.50,1.526,24),.006,2)
    # ---------------- rear mudguards: rounded covers concentric with the tandem wheels ----------------
    for gn,cz,front in (('t_covFR',-1.45,True),('t_covRR',-2.5,False)):
        g=gn; aw=math.radians(52)
        done(g,'black',arc([(.64,.606),(1.128,.606),(1.138,.596),(1.150,.596),(1.158,.604),(1.158,.612),(1.150,.622),(1.136,.628),(.64,.628)],-aw if front else -math.radians(62),math.radians(58) if front else aw,24,.5,cz),0)
        if front: done(g,'amber',box(1.150,1.1605,1.099,1.111,cz-.06,cz+.06),0)
        else: put(g,'rubber',box(.68,1.12,.53,.800,cz-.560,cz-.542)); done(g,'gun',box(.67,1.13,.768,.808,cz-.567,cz-.534),.004)
    # ---------------- rear lamp bar -> heel ----------------
    g='t_lbarR'
    lb=chopped('lb',(.1,1.0,.7,1.0,-3.16,-3.02),[((1.0,1.0,-3.16),(1,0,-1))]); done(g,'black',lb,.04,4)
    done(g,'dark',cbox(.26,.94,.775,.945,-3.168,-3.15,.01),.004)
    put(g,'tail',box(.29,.91,.908,.926,-3.174,-3.16)); put(g,'tail',box(.29,.91,.794,.812,-3.174,-3.16))
    put(g,'tail',box(.62,.91,.850,.870,-3.174,-3.16))
    put(g,'amber',box(.44,.59,.850,.870,-3.174,-3.16)); put(g,'light',box(.29,.41,.850,.870,-3.174,-3.16))
    put(g,'chrome',box(.12,.98,.7,.73,-3.18,-3.15))

    # ---------------- truck wheel (wheel frame: axle along x, before the game's 1.2 scale): tyre with chevron lugs, steel disc ----------------
    g='w_truck'
    WM=Rm(math.pi/2,'Y')
    ty=lathe('ty',[(-.15,.27),(-.162,.32),(-.16,.38),(-.148,.41),(-.12,.418),(.12,.418),(.148,.41),(.16,.38),(.162,.32),(.15,.27),(.12,.262),(-.12,.262)],56,WM); finish(ty,0,1); put(g,'rubber',ty)
    for k in range(32):
        a=2*math.pi*k/32; sd=1 if k%2 else -1
        P=[]
        for da in (-.055,.055):
            for z in (sd*.015,sd*.155):
                for r in (.415,.44): P.append(tuple(WM@Vector((r*math.cos(a+da+z*.5),r*math.sin(a+da+z*.5),z))))
        put(g,'rubber',hl(P))
    put(g,'dark',lathe('sw',[(.161,.33),(.165,.33),(.165,.35),(.161,.35)],48,WM))
    rim=lathe('rm',[(-.13,.262),(-.13,.24),(-.06,.22),(-.05,.12),(.05,.12),(.06,.22),(.13,.24),(.13,.262)],40,WM); finish(rim,0,1); put(g,'silver',rim)
    put(g,'chrome',cyl('x',(0,0),.12,-.09,.09,24)); put(g,'gun',cyl('x',(0,0),.07,-.13,.13,16)); put(g,'chrome',cyl('x',(0,0),.045,-.15,.15,12))
    for k in range(10):
        a=2*math.pi*k/10; y,z=.095*math.cos(a),.095*math.sin(a)
        put(g,'gun',cyl('x',(y,z),.014,-.105,.105,6))
    for q in (1,-1):      # smooth aero cover over the disc, a bright ring round the hub
        cv=lathe('cv',[(q*z,r) for z,r in ((.122,.236),(.128,.226),(.108,.140),(.098,.132),(.06,.132),(.10,.236))],40,WM); finish(cv,0,1); cv.data.set_sharp_from_angle(angle=math.radians(40)); put(g,'gun',cv)
        put(g,'silver',lathe('cr',[(q*z,r) for z,r in ((.128,.232),(.131,.226),(.127,.219),(.122,.226))],40,WM))


# =====================================================================================================================
# ROBOT body (bone-local; limbs right side, mirrored in the game). Car parts ride on it per layout_m.py.
# =====================================================================================================================
def sph(r,cx=0,cy=0,cz=0,n=10):
    P=[(cx,cy+r,cz),(cx,cy-r,cz)]
    for i in range(1,n//2):
        t=math.pi*i/(n//2); rr=r*math.sin(t); y=r*math.cos(t)
        for k in range(n): a=2*math.pi*k/n; P.append((cx+rr*math.cos(a),cy+y,cz+rr*math.sin(a)))
    return hl(P)
WB,WT,NB,AK,AKS,CH=[float(v) for v in os.environ.get('JT','-.158,.312,-.003,.148,.1,1.589').split(',')]
if want('robot'):
    # ---------------- hips: pelvis block, crotch, codpiece, hip sockets ----------------
    g='r_hips'
    done(g,'gun',cbox(-.62,.62,.06,.2,-.28,.36,.03))
    for s in (1,-1):
        put(g,'gun',hl(octx(.09,min(s*.7,s*.74),max(s*.7,s*.74),-.12,0)))
        done(g,'gun',cbox(min(s*.22,s*.36),max(s*.22,s*.36),0,.19,.3,.4395,.01))           # belly lamp mount
        done(g,'frame',cbox(min(s*.27,s*.53),max(s*.27,s*.53),.0315,.08,-.15,.15,.015))     # hip socket cup over the ball
        put(g,'chrome',hl(octx(.065,min(s*.5915,s*.62),max(s*.5915,s*.62),-.16,0))); put(g,'gun',hl(octx(.09,min(s*.6,s*.612),max(s*.6,s*.612),-.16,0)))
    # the grey limb cores, elbow / knee drums and the abdomen are built in tools/mech-blender (m_waist, m_sh, m_el, m_th, m_kn)
    # ---------------- waist: belly plate ----------------
    g='r_waist'
    # ---------------- chest: built around the chassis front section (rails, crossmembers, guards, air tanks) ----------------
    g='r_chest'
    done(g,'frame',cbox(-.72,.72,-.12,.925,-.48,-.28,.03))         # back wall behind the rails (inside the way of the shoulder housings)
    done(g,'gun',cbox(-.46,.46,.02,.83,-.28,.28,.02))              # centre between rails and crossmembers
    done(g,'gun',cbox(-.46,.46,-.12,.02,-.02,.28,.02))
    # top deck over the frame with an opening round the neck, wide enough for the lowered head to nod and turn; the well in it is lined in tools/mech-blender (m_chest)
    done(g,'frame',cbox(-.32,.32,.905,1.0,-.48,-.37,.02))
    for s in (1,-1):
        done(g,'frame',cbox(min(s*.31,s*.88),max(s*.31,s*.88),.97,1.0,-.48,-.02,.02)); done(g,'frame',cbox(min(s*.31,s*.72),max(s*.31,s*.72),.905,.985,-.48,-.29,.02))
        done(g,'frame',cbox(min(s*.40,s*.88),max(s*.40,s*.88),.97,1.0,-.03,.28,.02))
    for s in (1,-1):
        X=lambda a,b_:(min(s*a,s*b_),max(s*a,s*b_))
        done(g,'gun',cbox(*X(.72,.88),.62,.95,-.28,.2995,.02))
        put(g,'gun',hl(octx(.17,*X(.8775,1.0),.74,0))); put(g,'frame',hl(octx(.2,*X(.875,.93),.74,0)))
        put(g,'chrome',hl(octx(.13,*X(.99,1.04),.74,0))); put(g,'gun',hl(octx(.185,*X(.96,.985),.74,0)))   # shoulder socket on the ball
        done(g,'gun',cyl('x',(.74,0),.26,*X(.885,.955),32),.01,2)                                         # heavy bolted collar
        for k in range(8):
            a=2*math.pi*k/8+.39; put(g,'chrome',cyl('x',(.74+.215*math.cos(a),.215*math.sin(a)),.024,*X(.95,.968),6))
        # trapezius armour rising round the sunk head
        # flush side cladding closing the cab-face stack against the chest sides
        # drum-wing mount: bracket on the back corner, behind the way of the raised shoulder housing, end shaped to the drum shell
        done(g,'frame',chopped('wa',(*X(.88,1.16),.84,1.04,-1.2,-.905),[((s*1.07,.86,-1.026),(-.3*s,-.06,-1))]),.008)
        put(g,'gun',hl(octx(.07,*X(1.12,1.185),.94,-.975))); put(g,'chrome',hl(octx(.035,*X(1.15,1.2),.94,-.975)))
    # chute turret on the right shoulder blade: post inside the way of the shoulder housing, turntable plate and ring on top
    done(g,'gun',cbox(.46,.775,.98,1.4,-.71,-.45,.02)); done(g,'gun',cbox(.5,.95,1.385,1.47,-.74,-.47,.02)); put(g,'frame',hl(octy(.15,1.45,CH,.82,-.6)))
    # ---------------- neck ----------------
    # m_neck (tools/mech-blender/build_mech.py)
    # ---------------- head: am_head / m_head (tools/mech-blender/build_heads.py)
    # ---------------- shoulder (sh): ball, pauldron top, long upper arm, elbow clevis, wheel axle ----------------
    g='r_sh'
    # heavy shoulder rotator: smooth ball with a chrome band, a big geared drum on the outer side, armoured face ring,
    # recessed hub with bolt circle round the wheel axle
    put(g,'gun',sph(.2,n=28)); put(g,'chrome',cyl('x',(0,0),.205,-.075,-.035,32))
    done(g,'frame',cyl('x',(0,0),.255,.0,.27,32),.012,2)
    for k in range(14):
        a=2*math.pi*k/14; ca,sa=math.cos(a),math.sin(a); t=lambda r,w: (r*ca-w*sa, r*sa+w*ca)
        done(g,'gun',hl([(x,*t(r,w)) for x in (.03,.24) for r in (.24,.3) for w in (-.028,.028)]),.006)
    done(g,'gun',cyl('x',(0,0),.275,.27,.305,32),.008,2)
    put(g,'chrome',cyl('x',(0,0),.2,.305,.318,32)); put(g,'dark',cyl('x',(0,0),.14,.318,.322,24))
    done(g,'gun',cyl('x',(0,0),.085,.322,.36,16),.006)
    for k in range(6):
        a=2*math.pi*k/6+.3; put(g,'chrome',cyl('x',(.235*math.cos(a),.235*math.sin(a)),.022,.305,.325,6))
    for s in (1,-1): done(g,'gun',cbox(min(s*.21,s*.25),max(s*.21,s*.25),-1.04,-.68,-.15,.15,.02))
    put(g,'gun',hl(octx(.06,.18,.4,.02,0))); put(g,'chrome',hl(octx(.035,.17,.41,.02,0)))
    # ---------------- forearm (el): elbow barrel, long gauntlet, wrist cuff, wheel axle ----------------
    g='r_el'
    done(g,'gun',cbox(-.26,.26,-1.05,-.99,-.28,.28,.015))
    put(g,'gun',hl(octx(.07,.3,.4155,-.5,0))); put(g,'chrome',hl(octx(.04,.29,.418,-.5,0)))
    # ---------------- thigh (th): hip ball, long thigh armour, knee clevis ----------------
    g='r_th'
    put(g,'gun',sph(.19))
    for s in (1,-1): done(g,'gun',cbox(min(s*.23,s*.3),max(s*.23,s*.3),-1.73,-1.4,-.16,.16,.02))
    # ---------------- knee + shin (kn): barrel, lamp mount, long flared shin, wheel axle ----------------
    g='r_kn'
    put(g,'gun',hl(octx(.07,.3,.4355,-.75,.2))); put(g,'chrome',hl(octx(.04,.29,.438,-.75,.2)))
    # ---------------- foot (ft): sole, armoured toe, low heel, ankle guards ----------------
    g='r_ft'
    done(g,'gun',chopped('ak',(-.24,.24,.045,.25,-.3,.26),[((0,AK,0),(0,1,AKS)),((0,.1,.26),(0,.5,1)),((0,.1,-.3),(0,.5,-1))]),.008)   # ankle housing
    for s in (1,-1): put(g,'chrome',hl(octx(.05,min(s*.24,s*.27),max(s*.24,s*.27),.09,0))); put(g,'gun',hl(octx(.035,min(s*.27,s*.28),max(s*.27,s*.28),.09,0)))

def split_bucket(src,dst,co,no):
    # move the part of every src object on the side n.(p-co)>0 into group dst (cut faces filled)
    Gco=Vector(G(*co)); Gno=Vector(G(*no))
    for (g_,m_),objs in list(BUCKET.items()):
        if g_!=src: continue
        keep=[]
        lap=.0008 if m_=='paint' and src in ('t_doorR','t_wind') else 0      # the two halves overlap by a hair, so no dark line shows between them
        for o in objs:
            ds=[Gno.dot(v.co-Gco) for v in o.data.vertices]
            if min(ds)>=-1e-6: put(dst,m_,o); continue
            if max(ds)<=1e-6: keep.append(o); continue
            o2=o.copy(); o2.data=o.data.copy(); [c.objects.link(o2) for c in o.users_collection]
            for ob,ci in ((o,False),(o2,True)):
                bm=bmesh.new(); bm.from_mesh(ob.data)
                bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Gco+Gno*(lap if ob is o else -lap),plane_no=Gno,clear_inner=ci,clear_outer=not ci)
                cap=bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary])['faces']
                bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
                # cut caps are flat with sharp rims so the panel shading doesn't bend at the split
                for fc in cap:
                    fc.smooth=False
                    for e in fc.edges: e.smooth=False
                bm.to_mesh(ob.data); bm.free()
            keep.append(o); put(dst,m_,o2)
        if keep: BUCKET[(g_,m_)]=keep
        else: del BUCKET[(g_,m_)]
if any(k[0]=='t_doorR' for k in BUCKET): split_bucket('t_doorR','t_doorFR',(0,0,2.02),(0,0,-1))
if any(k[0]=='t_wind' for k in BUCKET):
    # windscreen frame: outer strips (outside the cab-corner seam line) fold flat onto the frame's back face
    split_bucket('t_wind','t_windSR',(.82,0,0),(1,0,0)); split_bucket('t_wind','t_windX',(-.82,0,0),(-1,0,0))
    for k in [k for k in BUCKET if k[0]=='t_windX']:
        for o in BUCKET.pop(k): bpy.data.objects.remove(o,do_unlink=True)
if any(k[0]=='t_backL' for k in BUCKET):
    # cab back walls: lower wall's outer strips (below the drum-mount knuckles) fold forward along the chest sides,
    # upper wall's outer strips fold flat onto its back face
    split_bucket('t_backL','t_backLSR',(.85,0,0),(1,0,0)); split_bucket('t_backLSR','t_backL',(0,1.58,0),(0,1,0))
    split_bucket('t_backL','t_backLX',(-.85,0,0),(-1,0,0)); split_bucket('t_backLX','t_backL',(0,1.58,0),(0,1,0))
    split_bucket('t_backU','t_backUSR',(.862,0,0),(1,0,0)); split_bucket('t_backU','t_backUX',(-.862,0,0),(-1,0,0))
    for k in [k for k in BUCKET if k[0] in ('t_backLX','t_backUX')]:
        for o in BUCKET.pop(k): bpy.data.objects.remove(o,do_unlink=True)
# =====================================================================================================================
PARTS={}
for (g,m_),objs in BUCKET.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    C.view_layer.objects.active=objs[0]; bpy.ops.object.join(); objs[0].name=g+'_'+m_; PARTS[g+'_'+m_]=m_
print('PARTS',len(PARTS))
