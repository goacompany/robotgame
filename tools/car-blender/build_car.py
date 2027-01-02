import os,sys,math
D=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D,'frame_kit.py')).read())
# Detail parts of Chugo's car, modelled in car space (x across, y up, z forward, ground y=0), both sides.
# The game adds them to the car before it is cut into the transforming panels, so every piece lands on its panel.
# Groups: front (lamp housings, projector lamps, 3D honeycomb grilles, splitter), rear (light bar, lamp clusters,
# diffuser, exhausts), side (mirrors, wing gills), hood (bonnet vent); wheel-local: wh (rim face, lip, hub, disc), wc (caliper).
exec(open(os.path.join(D,'../car2-blender/chugo_surface.py')).read())   # ccA, ccH, ccX, ccY
# ---------- mesh accumulators (fast: thousands of small pieces go into one bmesh) ----------
class Acc:
    def __init__(s): s.bm=bmesh.new()
    def quad_box(s,c,ax,ay,az):  # box from centre c and three half-axis vectors (game coords)
        V=[]
        for i in (-1,1):
            for j in (-1,1):
                for k in (-1,1):
                    p=(c[0]+i*ax[0]+j*ay[0]+k*az[0],c[1]+i*ax[1]+j*ay[1]+k*az[1],c[2]+i*ax[2]+j*ay[2]+k*az[2])
                    V.append(s.bm.verts.new(G(*p)))
        F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        for f in F: s.bm.faces.new([V[q] for q in f])
    def quad(s,c,ax,ay):  # single quad (double-sided material) from centre and two half-axis vectors
        V=[s.bm.verts.new(G(c[0]+i*ax[0]+j*ay[0],c[1]+i*ax[1]+j*ay[1],c[2]+i*ax[2]+j*ay[2])) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        s.bm.faces.new(V)
    def obj(s,name='acc',recalc=True):
        if recalc: bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces)
        return link(name,s.bm)
def lathe_x(prof,n=48,x0=0,cy=0,cz=0,closed=False):
    # surface of revolution about the game x axis through (cy,cz); prof = [(r, x)]
    bm=bmesh.new(); R=[]
    for r,x in prof:
        R.append([bm.verts.new(G(x0+x,cy+r*math.cos(2*math.pi*i/n),cz+r*math.sin(2*math.pi*i/n))) for i in range(n)])
    for a,b in zip(R,R[1:]):
        for i in range(n):
            j=(i+1)%n; bm.faces.new((a[i],a[j],b[j],b[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    o=link('lathe',bm); o.data.shade_smooth(); return o
def lathe_z(prof,n=40,cx=0,cy=0,z0=0):
    # surface of revolution about the game z axis through (cx,cy); prof = [(r, dz)]
    bm=bmesh.new(); R=[]
    for r,dz in prof:
        if r<1e-5: R.append([bm.verts.new(G(cx,cy,z0+dz))]*n); continue
        R.append([bm.verts.new(G(cx+r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n),z0+dz)) for i in range(n)])
    for a,b in zip(R,R[1:]):
        for i in range(n):
            j=(i+1)%n; vs=[a[i],a[j],b[j],b[i]]; u=[]
            for v in vs:
                if v not in u: u.append(v)
            if len(u)>=3: bm.faces.new(u)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    o=link('lathez',bm); o.data.shade_smooth(); return o
def cyl_z(r,z0,z1,cx,cy,n=24): return hl([(cx+r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n),z) for z in (z0,z1) for i in range(n)])
def cyl_x(r,x0,x1,cy,cz,n=24): return hl([(x,cy+r*math.cos(2*math.pi*i/n),cz+r*math.sin(2*math.pi*i/n)) for x in (x0,x1) for i in range(n)])
def hexgrid(acc,x0,x1,y0,y1,z0,z1,R=.02,t=.0016):
    # 3D honeycomb: every hex edge is a thin wall from z0 to z1; clipped to the rectangle, framed
    w=math.sqrt(3)*R; seen=set(); zc=(z0+z1)/2; hz=(z1-z0)/2
    j=0; cy=y0
    while cy<y1+R:
        cx=x0+(w/2 if j%2 else 0)
        while cx<x1+w:
            P=[(cx+R*math.cos(math.radians(30+60*k)),cy+R*math.sin(math.radians(30+60*k))) for k in range(6)]
            for k in range(6):
                a,b=P[k],P[(k+1)%6]
                key=tuple(sorted(((round(a[0],4),round(a[1],4)),(round(b[0],4),round(b[1],4)))))
                if key in seen: continue
                seen.add(key)
                # clip the edge to the rectangle
                ax,ay=a; bx,by=b
                def inside(px,py): return x0<=px<=x1 and y0<=py<=y1
                if not inside(ax,ay) and not inside(bx,by): continue
                for _ in range(20):
                    if inside(ax,ay) and inside(bx,by): break
                    if not inside(ax,ay): ax,ay=(ax*3+bx)/4,(ay*3+by)/4
                    if not inside(bx,by): bx,by=(bx*3+ax)/4,(by*3+ay)/4
                mx,my=(ax+bx)/2,(ay+by)/2; dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy)
                if L<1e-4: continue
                ux,uy=dx/L,dy/L
                acc.quad((mx,my,zc),(ux*L/2,uy*L/2,0),(0,0,hz))
                acc.quad((mx,my,z1),(ux*L/2,uy*L/2,0),(-uy*t,ux*t,0))  # front lip of the wall, so edge-on walls still read
            cx+=w
        cy+=1.5*R; j+=1
    for (a0,a1,b0,b1) in ((x0,x1,y0,y0),(x0,x1,y1,y1),(x0,x0,y0,y1),(x1,x1,y0,y1)):
        acc.quad(((a0+a1)/2,(b0+b1)/2,zc),((a1-a0)/2+t,(b1-b0)/2+t,0),(0,0,hz))

# ---------- covers: a painted shell laid out flat as (u, v, o) - o: height over the surface -, cut there, then put on the car by skin(u, v, o) ----------
def rnd_(P,r=.016,n=4):                                       # polygon with rounded corners
    o=[]
    for i,b in enumerate(P):
        a,c=P[i-1],P[(i+1)%len(P)]; la,lc=math.dist(a,b),math.dist(c,b); q=min(r,la*.45,lc*.45)
        for k in range(n+1): t=k/n; o.append(tuple((b[z]+(a[z]-b[z])/la*q)*(1-t)**2+2*b[z]*t*(1-t)+(b[z]+(c[z]-b[z])/lc*q)*t*t for z in (0,1)))
    return o
def flatprism(P,z0,z1,g=0):                                   # prism over a polygon of the layout, its outer end g wider
    cx=sum(p[0] for p in P)/len(P); cy=sum(p[1] for p in P)/len(P); hx_=max(abs(p[0]-cx) for p in P); hy_=max(abs(p[1]-cy) for p in P); bm=bmesh.new(); n=len(P)
    A=[bm.verts.new((x,y,z0)) for x,y in P]; B=[bm.verts.new((cx+(x-cx)*(1+g/hx_),cy+(y-cy)*(1+g/hy_),z1)) for x,y in P]; bm.faces.new(A[::-1]); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return link('fpr',bm)
def plate2(x0,x1,y0,y1,z0,z1):                                # a plate in two halves (the nose is split down the middle)
    return [box(a,b,y0,y1,z0,z1) for a,b in ((x0,-.0004),(.0004,x1))]
def gridcut(o,U,V):                                           # lines of the layout's grid in a cutter as well: what it leaves follows the curved car and does not run straight across
    bm=bmesh.new(); bm.from_mesh(o.data); lo=[min(v.co[k] for v in bm.verts) for k in (0,1)]; hi=[max(v.co[k] for v in bm.verts) for k in (0,1)]
    for k,W in ((0,U),(1,V)):
        for w in W:
            if lo[k]+1e-4<w<hi[k]-1e-4: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(w,0,0) if k==0 else (0,w,0),plane_no=(1,0,0) if k==0 else (0,1,0),dist=1e-6)
    bm.to_mesh(o.data); bm.free(); return o
def inpoly(P,x,y):
    c=False
    for (ax,ay),(bx,by) in zip(P,P[1:]+P[:1]):
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax: c=not c
    return c
def slotrect(a,b,w):                                          # shut line from a to b, w wide
    d=math.dist(a,b); ux,uy=(b[0]-a[0])/d,(b[1]-a[1])/d; n=(-uy*w/2,ux*w/2); return [(a[0]+n[0],a[1]+n[1]),(a[0]-n[0],a[1]-n[1]),(b[0]-n[0],b[1]-n[1]),(b[0]+n[0],b[1]+n[1])]
def mapped(o,skin,angle=40):                                  # a part made in the layout -> on the car
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=bm.faces)
    for v in bm.verts: v.co=G(*skin(*v.co))
    bm.normal_update(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); C.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle)); return o
def slab(U,V,z0,z1,keep=None):                                # closed slab over the grid U x V between the heights z0 and z1
    bm=bmesh.new(); A=[[bm.verts.new((u,v,z1)) for u in U] for v in V]; B=[[bm.verts.new((u,v,z0)) for u in U] for v in V]; n,m=len(V),len(U)
    for j in range(n-1):
        for i in range(m-1): bm.faces.new((A[j][i],A[j][i+1],A[j+1][i+1],A[j+1][i])); bm.faces.new((B[j][i],B[j+1][i],B[j+1][i+1],B[j][i+1]))
    for i in range(m-1): bm.faces.new((A[0][i],B[0][i],B[0][i+1],A[0][i+1])); bm.faces.new((A[-1][i],A[-1][i+1],B[-1][i+1],B[-1][i]))
    for j in range(n-1): bm.faces.new((A[j][0],A[j+1][0],B[j+1][0],B[j][0])); bm.faces.new((A[j][-1],B[j][-1],B[j+1][-1],A[j+1][-1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return link('slab',bm)
def bevelled(o,w,seg=3,ang=40,rim=None):                      # rim(a, b): edges that stay as they are
    m_=o.modifiers.new('bv','BEVEL'); m_.width=w; m_.segments=seg; m_.use_clamp_overlap=True
    if rim:
        bm=bmesh.new(); bm.from_mesh(o.data); wl=bm.edges.layers.float.new('bevel_weight_edge')
        for e in bm.edges: e[wl]=1 if len(e.link_faces)==2 and e.calc_face_angle()>math.radians(ang) and not rim(*[v.co for v in e.verts]) else 0
        bm.to_mesh(o.data); bm.free(); m_.limit_method='WEIGHT'
    else: m_.limit_method='ANGLE'; m_.angle_limit=math.radians(ang)
    C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='bv'); return o
def cover(g,U,V,skin0,skin,openings,pockets,slots,depth=.05,bev=.0045,sw=.0066,sd=.0055,sgn=1,rings=()):
    """openings: polygons cut right through (their walls stay, depth deep). pockets: (polygon, depth, material of the floor). slots: shut lines ((u, v), (u, v)), rings: closed ones (outer, inner polygon).
    The shell carries the normals of its true shape, so the light runs on over the joint to the body."""
    u0,u1,v0,v1=U[0],U[-1],V[0],V[-1]; cov=slab([u0,u1],[v0,v1],-depth-.02,0)      # the openings are cut and bevelled in the plain sheet, the grid comes after: no grid line gets in the way of a bevel
    for P in openings: boolean(cov,flatprism(P,-depth-.04,.03,.010))
    for P,d,m in pockets: boolean(cov,flatprism(P,-d,.03,.006))
    bevelled(cov,bev,rim=lambda a,b:any(abs(a[k]-q)<1e-5 and abs(b[k]-q)<1e-5 for k,q in ((0,u0),(0,u1),(1,v0),(1,v1),(2,-depth-.02))))
    gridcut(cov,U,V); bm=bmesh.new(); bm.from_mesh(cov.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); bm.to_mesh(cov.data); bm.free()
    SR=[slotrect(a,b,sw) for a,b in slots]
    for R in SR: boolean(cov,gridcut(flatprism(R,-sd,.03),U,V))
    for P,Q in rings: c=flatprism(P,-sd,.03); boolean(c,flatprism(Q,-sd-.01,.04)); boolean(cov,gridcut(c,U,V))
    bm=bmesh.new(); bm.from_mesh(cov.data)
    out=lambda f:all(v.co.z<-depth-.019 for v in f.verts) or any(all(abs(v.co[k]-q)<1e-5 for v in f.verts) for k,q in ((0,u0),(0,u1),(1,v0),(1,v1)))
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if out(f)],context='FACES')
    bmesh.ops.triangulate(bm,faces=bm.faces)
    SP=[slotrect(a,b,sw+.0006) for a,b in slots]; mats=['paint','shut']+[m for _,_,m in pockets]; fl=bm.faces.layers.int.new('mt')
    for f in bm.faces:
        c=f.calc_center_median(); z=[v.co.z for v in f.verts]
        if max(z)-min(z)>1e-5 or min(z)<-1e-4:
            if min(z)>-sd-1e-4 and (any(inpoly(R,c.x,c.y) for R in SP) or any(inpoly(P,c.x,c.y) and not inpoly(Q,c.x,c.y) for P,Q in rings)): f[fl]=1
        for k,(P,d,m) in enumerate(pockets):
            if max(z)<-d+1e-4 and min(z)>-d-1e-4 and inpoly(P,c.x,c.y): f[fl]=2+k
    uvo=bm.verts.layers.float_vector.new('uvo')
    for v in bm.verts: v[uvo]=v.co; v.co=G(*skin(*v.co))
    if sgn<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.normal_update(); mt=[f[fl] for f in bm.faces]; bm.to_mesh(cov.data); bm.free()
    bpy.ops.object.select_all(action='DESELECT'); cov.select_set(True); C.view_layer.objects.active=cov; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
    def nrm_(u,v):
        e=.0015; a_,b_=max(u0,u-e),min(u1,u+e); c_,d_=max(v0,v-e),min(v1,v+e); p,q,r,t=(Vector(skin0(*k)) for k in ((b_,v),(a_,v),(u,d_),(u,c_))); n=(p-q).cross(r-t)*sgn; return n.normalized() if n.length>1e-10 else None
    me=cov.data; at_=me.attributes['uvo'].data; cn=[tuple(q.vector) for q in me.corner_normals]; AN={}
    for i,q in enumerate(at_):
        u,v,o=q.vector
        if o>-1e-5:
            n=nrm_(u,v)
            if n is not None: AN[i]=tuple(G(*n))
    fix=lambda l:AN.get(l.vertex_index) if l.vertex_index in AN and Vector(AN[l.vertex_index]).dot(Vector(cn[l.index]))>.7 else cn[l.index]
    N=[fix(l) for l in me.loops]; me.normals_split_custom_set(N); me.attributes.remove(me.attributes['uvo'])
    for k,m in enumerate(mats):                               # one object per material
        if k not in mt: continue
        o=cov.copy(); o.data=cov.data.copy(); S.collection.objects.link(o); nn=[tuple(q.vector) for q in o.data.corner_normals]; bm=bmesh.new(); bm.from_mesh(o.data); ln=bm.loops.layers.float_vector.new('ln')
        for f,t in zip(bm.faces,mt):
            for l in f.loops: l[ln]=nn[l.index]
        bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[f for f,t in zip(list(bm.faces),mt) if t!=k],context='FACES'); bm.to_mesh(o.data); bm.free()
        o.data.normals_split_custom_set([tuple(q.vector) for q in o.data.attributes['ln'].data]); o.data.attributes.remove(o.data.attributes['ln']); put(g,m,o)
    bpy.data.objects.remove(cov,do_unlink=True)

# ============================ FRONT ============================
ZF=2.326  # the lamp band stands proud of the nose cap (z 2.30), so no body paint shows inside the lamps and grille bays
if want('front'):
    g='front'
    # The bumper is a cover of its own, flush with the car: from the front face it rolls over into the bonnet and round the corner into the wings and meets both along their own
    # tangents; shut lines run from the wheel arch to the lamp band (bumper / wing) and over the nose (bonnet). Lamp band, intake and corner ducts are cut into it, behind them
    # the nose is hollow. Laid out flat as (u, v, o) - u: way from the middle, v: height, above VT the way over the edge to the bonnet, o: height over the skin.
    bow=lambda x:.026-.052*(x/.75)**2                         # how far the flat layout (plane ZF) is pushed forward
    XC,ZS_,ZT,LC,VT,VE=.745,2.095,2.095,.26,.752,.892           # start of the corner, where the bumper runs into wing and bonnet, lengths of corner and roll-over in the layout
    PR=[(.300,-.030),(.318,-.010),(.345,.005),(.430,.016),(.474,.023),(.492,.034),(.505,.039),(.530,.041),(.552,.039),(.566,.033),(.582,.024),(.600,.020),(VT,.006)]
    rake=lambda y:-.009-.092*(y-.665)                         # the lamp band leans back with the face of the bumper
    prof=lambda y:next((a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0]) for a,b in zip(PR,PR[1:]) if y<=b[0]+1e-9),PR[-1][1])
    bz=lambda a,b,c,d,t:tuple(a[q]*(1-t)**3+3*b[q]*t*(1-t)**2+3*c[q]*t*t*(1-t)+d[q]*t**3 for q in range(3))
    def side(z,k):                                            # point on the body's section at z: k 0 the flank at height VT, 1 the bonnet at x = XC
        P=[(ccX(z,VT),VT)]+[p for p in ccSc(z) if p[1]>VT+.002 and p[0]>.70*ccA(z)]; P=[p for p in P if p[0]>=min(XC,.86*ccA(z))]; P.append((min(XC,.86*ccA(z)),ccY(z,min(XC,.86*ccA(z))))); L=[0]
        for a,b in zip(P,P[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
        t=k*L[-1]
        for q in range(len(P)-1):
            if t<=L[q+1]+1e-9: f=(t-L[q])/((L[q+1]-L[q]) or 1); return (P[q][0]+(P[q+1][0]-P[q][0])*f,P[q][1]+(P[q+1][1]-P[q][1])*f,z)
    def front(t,y):                                           # t 0..1 flat front, 1..2 round the corner to the wing
        if t<=1: x=XC*t; return (x,y,ZF+bow(x)+prof(y))
        a=front(1,y); f=lambda z:(ccX(z,max(.302,y))+.0006,y,z); d=f(ZS_); sl=(f(ZS_+.002)[0]-f(ZS_-.002)[0])/.004; r=.115
        return bz(a,(a[0]+.085,y,a[2]-.012),(d[0]+sl*r,y,d[2]+r),d,t-1)
    def top(t):                                               # where the roll-over ends on the body, and the direction the body has there (forward)
        if t<=1:
            x=XC*t*.985; f=lambda z:(x,ccY(z,min(x,.86*ccA(z)))+.0006,z); return f(ZT),tuple((p-q)/.004 for p,q in zip(f(ZT+.002),f(ZT-.002)))
        k=1-(t-1); f=lambda z:side(z,k); z=ZT+(ZS_-ZT)*(t-1); g_=tuple((p-q)/.004 for p,q in zip(f(z+.002),f(z-.002))); p=f(z); return (p[0]+.0006*(1-k),p[1]+.0006*k,p[2]),g_
    def skin0(u,v):
        s=-1 if u<0 else 1; u=abs(u); t=u/XC if u<=XC else 1+min(1,(u-XC)/LC)
        if v<=VT: p=front(t,v)
        else:
            a=front(t,VT); a0=front(t,VT-.01); d,g_=top(t); L=math.dist(a,d); h=tuple((p-q)/.01 for p,q in zip(a,a0)); w=(v-VT)/(VE-VT)
            p=bz(a,tuple(a[q]+h[q]*L*.40 for q in range(3)),tuple(d[q]+g_[q]*L*.42 for q in range(3)),d,w) if L>1e-4 else a
        return (s*p[0],p[1],p[2])
    def skin(u,v,o=0):
        p=skin0(u,v)
        if abs(o)<1e-6: return p
        e=.006; a=skin0(u+e,v);b=skin0(u-e,v);c=skin0(u,min(v+e,VE));d=skin0(u,v-e); n=Vector([a[q]-b[q] for q in range(3)]).cross(Vector([c[q]-d[q] for q in range(3)])); n=n.normalized() if n.length>1e-9 else Vector((0,0,1))
        if o<0 and abs(u)<=XC: n=Vector((0,0,1))
        q=[p[k]+n[k]*o for k in range(3)]
        if o<0 and abs(u)<=XC:
            q[2]=max(q[2],2.2715)
            if v>VT: q[1]-=.085*((v-VT)/(VE-VT))**.6          # the back of the skin stays under the roll-over: level with its end it would stand out over the bonnet's front
        return tuple(q)
    U=[0]+sorted(set(round(p[0]/.985,5) for p in ccRow(ZT)[CC_JF:] if .01<p[0]<.70))+[XC]+[XC+LC*k/14 for k in range(1,15)]      # (the columns of the bonnet's own points: both run together where they meet)
    U=[-u for u in reversed(U[1:])]+U; V=[.300,.309,.318,.331,.345,.39,.430,.452,.474,.483,.492,.505,.517,.530,.541,.552,.559,.566,.574,.600,.67,.715,VT]+[VT+(VE-VT)*k/12 for k in range(1,13)]
    oct_=lambda x0,x1,y0,y1,c:[(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
    INT=[(-.47,.468),(.47,.468),(.522,.350),(-.522,.350)]; DUC=[(.556,.466),(.728,.480),(.712,.350),(.606,.350)]; INT=rnd_(INT,.02); DUC=rnd_(DUC,.02); BAND=rnd_([(-.738,.585),(.738,.585),(.738,.747),(-.738,.747)],.022)
    mir=lambda P:[(-x,y) for x,y in P[::-1]]; EU=XC+LC; US=.8*ccA(ZT)/.985; VB=.800
    MRK=rnd_([(XC+LC*.60,.590),(XC+LC*.93,.590),(XC+LC*.93,.620),(XC+LC*.60,.620)],.010)      # side marker lamps
    sl=[((-US-.003,VB),(US+.003,VB))]+[((s*US,.745),(s*US,VE+.01)) for s in (1,-1)]+[((s*.736,CC_YB),(s*(EU+.01),CC_YB)) for s in (1,-1)]
    cover(g,U,V,skin0,skin,[BAND,INT,DUC,mir(DUC)],[(MRK,.013,'black'),(mir(MRK),.013,'black')],sl,depth=.115,bev=.0055)
    for P in (MRK,mir(MRK)):
        cx,cy=sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P); put(g,'amber',mapped(bevelled(flatprism([(cx+(x-cx)*.93,cy+(y-cy)*.76) for x,y in P],-.014,-.0025),.002,2),skin))
    def bent(o):                                              # flat layout -> bowed
        bm=bmesh.new(); bm.from_mesh(o.data)
        xs=[v.co.x for v in bm.verts]
        if max(xs)-min(xs)>.15:
            for k in range(-7,8): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(k*.1,0,0),plane_no=(1,0,0),dist=1e-5)
        for v in bm.verts: v.co.y-=bow(v.co.x)+rake(v.co.z)
        bm.to_mesh(o.data); bm.free(); return o
    N0={k:len(v) for k,v in BUCKET.items()}
    # lamp band: black housing with four lamp pockets and a recessed grille bay
    hb=hl([(x,y,z) for x,y in rnd_([(-.7377,.5853),(.7377,.5853),(.7377,.7467),(-.7377,.7467)],.022) for z in (ZF-.035,ZF+.012)])
    for s in (1,-1):
        for x in (.5,.65): boolean(hb,cyl_z(.064,ZF-.02,ZF+.05,s*x,.665,24))
    boolean(hb,hl([(x,y,z) for x,y in oct_(-.372,.372,.603,.729,.014) for z in (ZF-.018,ZF+.05)]))
    finish(hb,.004,1); put(g,'black',hb); [put(g,'black',q) for q in plate2(-.752,.752,.572,.760,ZF-.045,ZF-.040)]      # closes the opening behind the housing
    # (the honeycombs of grille and intake are the same cell over and over: the game makes them itself, ccHex in src/08c-chugo-car.js)
    put(g,'black',box(-.37,.37,.605,.727,ZF-.020,ZF-.018))
    # four projector lamps: stepped chrome bezel, reflector bowl, projector lens, LED emitter, halo ring
    for s in (1,-1):
        for x in (.5,.65):
            cx=s*x
            put(g,'chrome',lathe_z([(.066,.0),(.066,.004),(.061,.009),(.055,.009),(.053,.004),(.05,-.004)],24,cx,.665,ZF+.008))
            put(g,'chrome',lathe_z([(.05,-.004),(.046,-.012),(.036,-.022),(.022,-.03),(0,-.031)],24,cx,.665,ZF+.012))
            put(g,'black',lathe_z([(.03,-.02),(.031,-.008),(.031,-.004),(.026,-.004)],32,cx,.665,ZF+.012))
            put(g,'lens',lathe_z([(.027,-.004),(.025,.004),(.019,.010),(.01,.0135),(0,.0145)],32,cx,.665,ZF+.012))
            put(g,'light',lathe_z([(.016,-.006),(0,-.006)],24,cx,.665,ZF+.012))
            put(g,'drl',lathe_z([(.0585,.0105),(.0555,.0105),(.0555,.012),(.0585,.012)],32,cx,.665,ZF+.008))
    # hex badge in the middle of the grille
    hx=lambda r,z:[(r*math.cos(math.pi/6+k*math.pi/3),.665+r*math.sin(math.pi/6+k*math.pi/3),z) for k in range(6)]
    bd=hl(hx(.036,ZF+.001)+hx(.036,ZF+.007)+hx(.031,ZF+.011)); put(g,'chrome',bd); put(g,'black',hl(hx(.024,ZF-.017)+hx(.028,ZF+.001))); put(g,'black',hl(hx(.025,ZF+.010)+hx(.024,ZF+.0125))); put(g,'chrome',hl(hx(.015,ZF+.011)+hx(.010,ZF+.018)))
    # LED strips under the outer lamps
    for s in (1,-1): put(g,'drl',cbox(s*.575-.13,s*.575+.13,.5945,.6035,ZF+.002,ZF+.015,.003))
    for k,v in BUCKET.items():
        for o in v[N0.get(k,0):]: bent(o)
    # lower intake: fine honeycomb deep inside, two aero blades across it, a thin gloss lip round the mouth
    def inp(P,x):                                             # y range of a convex polygon at x
        Y=[]
        for a_,b_ in zip(P,P[1:]+P[:1]):
            if a_[0]!=b_[0] and min(a_[0],b_[0])<=x<=max(a_[0],b_[0]): Y.append(a_[1]+(b_[1]-a_[1])*(x-a_[0])/(b_[0]-a_[0]))
        return (min(Y),max(Y)) if len(Y)>1 else (0,0)
    [put(g,'black',q) for q in plate2(-.530,.530,.342,.476,2.2705,2.2745)]
    def bar(prof,x0,x1,n,zf):                                 # beam along x: prof [(y, z)] round its section, z follows zf(x)
        R=[[(x0+(x1-x0)*i/n,y,z+zf(x0+(x1-x0)*i/n)) for y,z in prof] for i in range(n+1)]; bm=bmesh.new(); V=[[bm.verts.new(G(*p)) for p in r] for r in R]; m=len(prof)
        for a_,b_ in zip(V,V[1:]):
            for k in range(m): bm.faces.new((a_[k],a_[(k+1)%m],b_[(k+1)%m],b_[k]))
        bm.faces.new(V[0]); bm.faces.new(V[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return link('bar',bm)
    for yb in (.389,.428):
        w=.522-(yb-.366)*(.046/.089)+.004
        b=bar([(yb-.0045,ZF-.040),(yb+.0035,ZF-.040),(yb+.0055,ZF-.022),(yb+.0005,ZF-.010),(yb-.0055,ZF-.012)],-w,w,16,bow); put(g,'piano',b)
    # corner ducts: deep, with two upright vanes
    for s in (1,-1):
        P=[(s*x,y) for x,y in DUC]; put(g,'black',box(min(s*.552,s*.736),max(s*.552,s*.736),.342,.488,2.2705,2.2745))
        for xv in (.625,.672):
            y0,y1=inp(DUC,xv); v=hl([(s*(xv+dx+(y-.35)*.10),y,z+bow(xv)) for y in (y0-.004,y1+.004) for dx,z in ((-.003,ZF-.052),(.003,ZF-.052),(.0045,ZF-.022),(.0,ZF-.012))]); put(g,'piano',v)
    # chin splitter: a carbon blade that follows the bumper round the corner and runs out along the wing, tucked in under the valance
    def strip(rows,mat):
        bm=bmesh.new(); R=[[bm.verts.new(G(*p)) for p in r] for r in rows]; n=len(R)
        for a_,b_ in zip(R,R[1:]+R[:1]):
            for i in range(len(a_)-1): bm.faces.new((a_[i],a_[i+1],b_[i+1],b_[i]))
        bm.faces.new([r[0] for r in R]); bm.faces.new([r[-1] for r in R][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=link('strip',bm); C.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); put(g,mat,o)
    UL=[0,.15,.3,.45,.6,.7,XC]+[XC+LC*k/12 for k in range(1,12)]; UL=[-u for u in reversed(UL[1:])]+UL; k_=lambda u:max(0,(abs(u)-XC)/LC)
    def off_(u,o,y):                                          # o out of the skin, in plan
        p=skin(u,.302); a=skin(u+.004,.302); b=skin(u-.004,.302); t=Vector((a[0]-b[0],0,a[2]-b[2])).normalized(); return (p[0]-t.z*o,y+.010*k_(u)**2,p[2]+t.x*o)
    f_=lambda u:1-.9*k_(u)**2.2
    strip([[off_(u,o*(f_(u) if o>0 else 1),y) for u in UL] for o,y in ((-.03,.287),(.036,.287),(.043,.291),(.044,.296),(.036,.301),(-.008,.309),(-.03,.309))],'carbon')
    put(g,'carbon',hl([(x,y,z) for x in (-.70,.70) for (y,z) in ((.289,ZF-.17),(.299,ZF-.17),(.299,ZF-.05),(.289,ZF-.05))]))
    # dive planes: slim carbon blades that grow out of the corner
    for s in (1,-1):
        UD=[XC-.02+.17*k/9 for k in range(10)]; h=[math.sin(math.pi*k/9)**.8*.024 if 0<k<9 else 0 for k in range(10)]
        def dp(k,o,y):
            u=UD[k]; p=skin(u,y); a=skin(u+.004,y); b=skin(u-.004,y); t=Vector((a[0]-b[0],0,a[2]-b[2])).normalized(); return (s*(p[0]-t.z*o),y,p[2]+t.x*o)
        strip([[dp(k,o(k),.326+k*.0028+dy) for k in range(10)] for o,dy in ((lambda k:-.008,0),(lambda k:h[k]+.001,.0015),(lambda k:h[k]+.001,.0045),(lambda k:-.008,.006))],'carbon')

# ============================ REAR ============================
# One painted shell from the rear wheel arches (CC_ZT, where the body skin ends: the same points) round the corners: bumper cover with a shelf on top, on which the boot lid
# closes, lid with a sharp trailing edge and a hollow face. In the layout u runs from the middle round the corner to the arch, v from the lower edge up the face, over the lip and
# forwards along the lid; each line of the flank goes on into the line of the face that belongs to it (shoulder line -> lip of the boot lid).
if want('rear'):
    g='rear'; XC=.8*ccA(CC_ZT); LC=.46; ZB=-2.28; HZ=-2.268; row=ccRow(CC_ZT)[:CC_JF+1]; row2=ccRow(CC_ZT+.004)[:CC_JF+1]
    bow=lambda x:.045*(x/XC)**2; crown=lambda x:.012*max(0,1-(x/.72)**2)
    PR=[(-.020,.300),(.020,.350),(.040,.500),(.047,.600),(.037,.674),(-.012,.6915),(-.013,.6985),(-.027,.790),(-.012,.900),(.004,.966),(HZ*-1-2.28,ccH(HZ)),(-2.28-CC_ZT,ccH(CC_ZT))]   # (rearwards of ZB, height)
    RF=(.03,.05,.016,.012,.003,.003,.05,.04,.010,.010); NF=(3,3,4,5,1,1,6,4,4,4); pr=cfil(PR,RF,NF); vv=[0]
    for a_,b_ in zip(pr,pr[1:]): vv.append(vv[-1]+math.dist(a_,b_))
    ix=[1+sum(n+1 for n in NF[:k]) for k in range(len(NF))]; vc=lambda k:vv[ix[k-1]+NF[k-1]//2]      # v at corner k of the face
    VL,VE=vv[ix[9]+NF[9]],vv[-1]; oy=lambda v:(cplin(list(zip(vv,[p[0] for p in pr])),v),cplin(list(zip(vv,[p[1] for p in pr])),v))
    yv=sorted((p[1],v) for p,v in zip(pr,vv) if v<=vv[ix[9]]); VY=lambda y:cplin(yv,y)               # v of a height on the face
    sg=[0]
    for a_,b_ in zip(row,row[1:]): sg.append(sg[-1]+math.dist(a_,b_))
    sy=lambda y:cplin([(p[1],q) for p,q in zip(row,sg)],y); i4=CC_JB+1+7
    MP=[(0,0),(sy(.368),vc(1)),(sy(.500),vc(2)),(sy(.600),vc(3)),(sy(.668),vc(4)),(sy(CC_YB-.0035),vc(5)),(sy(CC_YB+.0035),vc(6)),(sy(.790),vc(7)),(sg[i4],vv[ix[8]]),(sg[i4+CC_NF[3]],VL),(sg[-1],VE)]
    M2=[(b_,a_) for a_,b_ in MP]; sd=lambda R,q:tuple(cplin(list(zip(sg,[p[k] for p in R])),q) for k in (0,1))
    def rear(x,v):
        if v<=VL: o,y=oy(v); return (x,y+crown(x)*crmp(.80,.95,y),ZB-o+bow(x))
        f=(v-VL)/(VE-VL); z=(ZB-oy(VL)[0]+bow(x))*(1-f)+CC_ZT*f; return (x,ccY(z,x)+(oy(VL)[1]-ccH(ZB-oy(VL)[0]))*(1-f)**4,z)
    KC={}
    def corner(v):
        k=round(v,6)
        if k not in KC:
            a_=rear(XC,v); e_=rear(XC-.01,v); ta=[(p-q)/.01 for p,q in zip(a_,e_)]; q=cplin(M2,v); d,d2=sd(row,q),sd(row2,q); gx,gy=(d[0]-d2[0])/.004,(d[1]-d2[1])/.004; dx,dz=max(0,d[0]-a_[0]),CC_ZT-a_[2]; k1,k2=.72,.62
            KC[k]=(a_,tuple(p+t*k1*dx for p,t in zip(a_,ta)),(d[0]+gx*k2*dz,d[1]+gy*k2*dz,CC_ZT-k2*dz),(d[0],d[1],CC_ZT))
        return KC[k]
    def skin0(u,v):
        s=-1 if u<0 else 1; u=abs(u); v=min(VE,max(0,v))
        if u<=XC: p=rear(u,v)
        else: a_,b_,c_,d_=corner(v); t=min(1,(u-XC)/LC); p=tuple(a_[q]*(1-t)**3+3*b_[q]*t*(1-t)**2+3*c_[q]*t*t*(1-t)+d_[q]*t**3 for q in range(3))
        return (s*p[0],p[1],p[2])
    def skin(u,v,o=0):
        p=skin0(u,v)
        if abs(o)<1e-6: return p
        e=.006; a_=skin0(u+e,v); b_=skin0(u-e,v); c_=skin0(u,v+e); d_=skin0(u,v-e); n=Vector([x-y for x,y in zip(c_,d_)]).cross(Vector([x-y for x,y in zip(a_,b_)])); n=n.normalized() if n.length>1e-9 else Vector((0,1,0))
        if o<-.008 and abs(u)<=XC and v<vv[ix[8]]: n=Vector((0,0,-1))      # walls of the openings go straight in
        return tuple(p[k]+n[k]*o for k in range(3))
    UC=[XC+LC*k/16 for k in range(1,17)]; U=sorted(set([round(p[0],5) for p in ccRow(CC_ZT)[CC_JF+2:]]))+[XC]+UC; U=[-u for u in reversed(U) if u>0]+U
    V=sorted(vv+[VL+(VE-VL)*k/7 for k in range(1,7)]+[cplin(MP,q) for q in sg]); V=[v for i,v in enumerate(V) if i==0 or v-V[i-1]>4e-4]; V[-1]=VE
    END=XC+LC; VS=(vc(5)+vc(6))/2; SP=.505
    LAMP=rnd_([(-.768,VY(.755)),(.768,VY(.755)),(.768,VY(.845)),(-.768,VY(.845))],.018)
    VAL=rnd_([(-.735,-.03),(.735,-.03),(.672,VY(.448)),(-.672,VY(.448))],.030); REF=rnd_([(.560,VY(.478)),(.735,VY(.478)),(.735,VY(.508)),(.560,VY(.508))],.010); MRK=rnd_([(XC+LC*.60,VY(.588)),(XC+LC*.80,VY(.588)),(XC+LC*.80,VY(.620)),(XC+LC*.60,VY(.620))],.010)
    ff=lambda d:rnd_([(-XC-LC*.68-d,VY(.738)+d),(-XC-LC*.68-d,VY(.850)-d),(-XC-LC*.93+d,VY(.850)-d),(-XC-LC*.93+d,VY(.738)+d)],.026-d,5); FF=[(ff(0),ff(.0052))]      # flush fuel flap behind the left rear wheel
    mir=lambda P:[(-x,y) for x,y in P[::-1]]; inset=lambda P,d:[(x-math.copysign(min(d,abs(x-cx)),x-cx),y-math.copysign(min(d,abs(y-cy)),y-cy)) for cx,cy in [(sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P))] for x,y in P]
    pk=[(Q,.013,'black') for P in (REF,MRK) for Q in (P,mir(P))]
    sl=[((-END-.01,VS),(END+.01,VS))]+[((s*XC,VY(.845)-.004),(s*XC,VE+.01)) for s in (1,-1)]+[((s*SP,VS),(s*SP,VY(.755)+.004)) for s in (1,-1)]
    cover(g,U,V,skin0,skin,[LAMP,VAL],pk,sl,depth=.026,sgn=-1,rings=FF)      # (what lies behind is kept flat: the pieces of the tail pass close by each other when he changes)
    for P in (REF,MRK):                                       # dark red reflectors in their pockets
        for Q in (P,mir(P)): put(g,'refl',mapped(bevelled(flatprism(inset(Q,.0035),-.014,-.0025),.002,2),skin))
    def bent(o,z0=0):                                         # parts made flat -> follow the bow of the tail
        bm=bmesh.new(); bm.from_mesh(o.data); xs=[v.co.x for v in bm.verts]
        if max(xs)-min(xs)>.15:
            for k in range(-7,8): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(k*.1,0,0),plane_no=(1,0,0),dist=1e-5)
        for v in bm.verts: v.co.y-=bow(v.co.x)
        bm.to_mesh(o.data); bm.free(); return o
    N0={k:len(v) for k,v in BUCKET.items()}
    # lamp band, set into the recess of the boot lid: black housing, light bar, chevron clusters under smoked lenses
    ZR=-2.222; lb=cbox(-.765,.765,.759,.841,ZR-.018,ZR+.004,.008)
    boolean(lb,cbox(-.5,.5,.787,.813,ZR-.05,ZR-.004,.004))
    for s in (1,-1): boolean(lb,cbox(s*.635-.125,s*.635+.125,.772,.828,ZR-.05,ZR-.006,.008))
    finish(lb,.004,1); put(g,'black',lb); [put(g,'black',q) for q in plate2(-.780,.780,.745,.855,ZR+.003,ZR+.006)]      # closes the recess behind the housing
    a=Acc()
    for k in range(41):
        x=-.49+k*.0245; a.quad((x,.8,ZR-.0055),(-.009,0,0),(0,.011,0))
    put(g,'tail',a.obj(recalc=False))
    put(g,'piano',box(-.5,.5,.787,.813,ZR-.005,ZR-.004))
    for s in (1,-1):
        a=Acc()
        for k in range(7):
            x=s*(.528+k*.0352)
            for e in (1,-1):
                a.quad((x+s*.006,.8+e*.0125,ZR-.0075),(-.006,-e*.004,0),(0,.0105,0))
        o=a.obj(recalc=False); put(g,'tail',o)
        put(g,'piano',box(s*.635-.125,s*.635+.125,.772,.828,ZR-.007,ZR-.006))
        ln=cbox(s*.635-.124,s*.635+.124,.773,.827,ZR-.022,ZR-.014,.006); put(g,'lens',ln)
    # quad exhausts: double-wall chrome tips, dark inner pipe with a baffle ring; they end just outside the cut-outs of the valance
    ZX=-2.198
    for s in (1,-1):
        for x in (.42,.54):
            cx=s*x
            put(g,'chrome',lathe_z([(.035,.034),(.042,.034),(.046,.0),(.046,-.11),(.043,-.123),(.037,-.123),(.035,-.115)],20,cx,.36,ZX))
            put(g,'black',lathe_z([(.035,-.115),(.029,-.09),(.029,.030),(0,.030)],16,cx,.36,ZX))
            put(g,'chrome',lathe_z([(.029,-.085),(.024,-.085),(.024,-.078),(.029,-.078)],16,cx,.36,ZX))
    for k,v in BUCKET.items():
        for o in v[N0.get(k,0):]: bent(o)
    # lower valance: a dark plate set back behind the painted cover, with two rounded cut-outs for the exhausts and the tunnel of the diffuser
    u_=[-.75+.05*k for k in range(31)]; v_=[0]+[v for v in V if 0<v<VY(.462)]+[VY(.462)]; vp=slab(u_,v_,-.045,-.013)
    EX=rnd_([(.354,VY(.306)),(.606,VY(.306)),(.606,VY(.414)),(.354,VY(.414))],.036,5); TU=rnd_([(-.318,-.03),(.318,-.03),(.296,VY(.428)),(-.296,VY(.428))],.022)
    for P in (EX,mir(EX),TU): boolean(vp,flatprism(P,-.07,.02,.004))
    put(g,'carbon',mapped(bevelled(vp,.0035,2),skin,45))
    ramp=[(-2.262,.432),(-2.222,.414),(-2.176,.358),(-2.148,.306)]                                     # roof of the tunnel: rises to the rear
    for (z0,y0),(z1,y1) in zip(ramp,ramp[1:]): put(g,'black',hl([(x,y+d,z) for x in (-.33,.33) for d in (0,.006) for y,z in ((y0,z0),(y1,z1))]))
    for s in (1,-1): put(g,'black',hl([(x,y,z) for x in (s*.322,s*.328) for z,y in ramp+[(-2.262,.292),(-2.148,.292)]]))
    for k in range(-2,3):
        x=k*.118; put(g,'carbon',hl([(x+e*w,y,z) for e in (-1,1) for y,z,w in ((.430,-2.268,.005),(.286,-2.312,.003),(.286,-2.170,.004),(.32,-2.160,.004))]))
    for s in (1,-1):                                          # floor and back of the chamber the exhausts come out of
        put(g,'black',hl([(s*x,y,z) for y in (.299,.305) for x,z in ((.328,-2.222),(.66,-2.196),(.66,-2.160),(.328,-2.160))])); put(g,'black',box(min(s*.328,s*.69),max(s*.328,s*.69),.298,.44,-2.168,-2.160))

# ============================ SIDES ============================
if want('side'):
    g='side'
    for s in (1,-1):
        # mirror: wedge-shaped housing with clipped corners on a blade stalk, glass facing back
        z=.4; y=ccH(z)+.03; x=ccX(z,ccH(z)-.06)-.03
        st=hl([(s*xx,yy,zz) for (xx,yy) in ((x-.03,y-.05),(x+.07,y+.005)) for zz in (z-.015,z+.03)]+[(s*(x-.03),y-.02,z+.04),(s*(x+.07),y+.015,z+.01)])
        finish(st,.004,1); put(g,'black',st)
        bm=bmesh.new(); R=[]
        for dx,sy,zf in ((.035,.034,.05),(.05,.044,.075),(.155,.040,.060),(.185,.024,.022)):
            R.append([bm.verts.new(G(s*(x+dx),y+.022+yy,z+zz)) for yy,zz in ((-sy,-.035),(-sy,zf*.5),(-sy*.45,zf),(sy*.35,zf*.92),(sy,zf*.35),(sy,-.035))])
        for A_,B_ in zip(R,R[1:]):
            for i in range(6): j=(i+1)%6; bm.faces.new((A_[i],A_[j],B_[j],B_[i]))
        bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        pod=link('pod',bm); finish(pod,.003,1); put(g,'paint',pod)
        gl=hl([(s*(x+xx),y+.022+yy,zz) for xx,yy in ((.045,-.035),(.17,-.024),(.17,.024),(.045,.035)) for zz in (z-.040,z-.034)]); put(g,'chrome',gl)
        # wing gills: a black insert following the skin, three angled louvres
        a=Acc(); zs=[.585+i*.02 for i in range(13)]
        bm=a.bm; L=[]
        for zz in zs:
            row=[]
            for k in range(7):
                yy=.585+.025*k; row.append(bm.verts.new(G(s*(ccX(zz,yy)+.0015),yy,zz)))
            L.append(row)
        for r0,r1 in zip(L,L[1:]):
            for k in range(6): bm.faces.new((r0[k],r1[k],r1[k+1],r0[k+1]))
        for k in range(3):
            zz=.635+k*.07; xs=ccX(zz,.66)
            a.quad_box((s*(xs+.004),.66,zz),(s*.004,0,-.012),(0,.058,0),(s*.007,0,.006))
        put(g,'black',a.obj())

# ============================ BONNET VENT ============================
if want('hood'):
    g='hood'
    a=Acc(); bm=a.bm
    # recessed black tray following the bonnet, chrome surround, five angled louvres
    zs=[1.1+i*.02 for i in range(20)]; R=[]
    for zz in zs: R.append([bm.verts.new(G(x,ccY(zz,0)+.0015,zz)) for x in (-.2,.2)])
    for r0,r1 in zip(R,R[1:]): bm.faces.new((r0[0],r0[1],r1[1],r1[0]))
    put(g,'black',a.obj())
    a=Acc()
    for k in range(6):
        zz=1.14+k*.06; yy=ccY(zz,0)+.008
        a.quad_box((0,yy,zz),(.18,0,0),(0,.003,.0),(0,.006,-.02))
    put(g,'piano',a.obj())
    a=Acc()
    for zz in (1.1,1.48):
        a.quad_box((0,ccY(zz,0)+.004,zz),(.205,0,0),(0,.004,0),(0,0,.005))
    put(g,'chrome',a.obj())
    a=Acc(); bm=a.bm
    for s in (1,-1):
        R2=[[bm.verts.new(G(x,ccY(zz,0)+.007,zz)) for x in (s*.2,s*.21)] for zz in zs]
        for r0,r1 in zip(R2,R2[1:]): bm.faces.new((r0[0],r0[1],r1[1],r1[0]))
    put(g,'chrome',a.obj())

# ============================ COWL AND WIPERS (they go with the windscreen: the game adds them under the region 'gh') ============================
if want('wip'):
    g='wip'; a=Acc(); bm=a.bm; zs=[.590,.604,.618,.632]; xs=[.0004]+[round(p[0],4) for p in ccRow(.62)[::-1] if .02<p[0]<.69]+[.705]      # (two halves: the windscreen is split down the middle as well)
    for s in (1,-1):
        R=[[bm.verts.new(G(s*x,ccY(z,x)+.0016,z)) for x in xs] for z in zs]
        for r0,r1 in zip(R,R[1:]):
            for k in range(len(xs)-1): bm.faces.new((r0[k],r1[k],r1[k+1],r0[k+1]) if s>0 else (r0[k],r0[k+1],r1[k+1],r1[k]))
    put(g,'seal',a.obj())
    def onglass(x,z,off):                                     # point over the windscreen at x, z
        lo,hi=CC_TR,math.pi/2
        for _ in range(40):
            m=(lo+hi)/2
            if ccGh(z,m)[0]>abs(x): lo=m
            else: hi=m
        p=ccGh(z,lo,off); return (x,p[1],p[2])
    def rod(P,w,h):                                           # flat rod along points: w across, h high
        for p,q in zip(P,P[1:]):
            d=(Vector(q)-Vector(p)).normalized(); n=Vector((0,.87,.5)); t=d.cross(n).normalized(); n=t.cross(d).normalized()
            put(g,'seal',hl([tuple(Vector(e)+t*i*w/2+n*j*h/2) for e in (p,q) for i in (-1,1) for j in (-1,1)]))
    for xp,x0,x1 in ((-.02,-.60,-.03),(.58,.016,.55)):        # pivot, blade from .. to
        zb=lambda x:.566-.030*((x-x0)/(x1-x0))
        rod([onglass(x0+(x1-x0)*k/6,zb(x0+(x1-x0)*k/6),.011) for k in range(7)],.007,.011)
        xm=x0+(x1-x0)*.52; p=(xp,ccY(.618,xp)+.012,.618); rod([p,onglass(xm+(xp-xm)*.45,.578,.024),onglass(xm,zb(xm),.020)],.012,.006); put(g,'seal',hl([(xp+r*math.cos(k*math.pi/4),ccY(.618,xp)+h,.618+r*math.sin(k*math.pi/4)) for k in range(8) for r,h in ((.012,0),(.008,.014))]))

# ============================ WHEEL (wheel-local: axle along x, face toward +x; scaled by the game) ============================
if want('wh'):
    g='wh'; FX=.074
    # 10 sculpted spokes: chamfered top, concave dish (hub stands proud), split by a centre groove near the lip
    for i in range(10):
        a0=(i+.5)*math.pi/5
        def P(r,dt,dx):
            a=a0+dt/r; return (FX+dx,r*math.cos(a),r*math.sin(a))
        pts=[]
        for r,wb,wt,xt in ((.1,.036,.026,.044),(.2,.024,.016,.022),(.286,.03,.02,.004)):
            for e in (-1,1):
                pts+= [P(r,e*wb,-.012),P(r,e*wt,xt)]
        sp=hl(pts); finish(sp,.003,1); put(g,'alloy',sp)
        gv=hl([P(r,e*.003,xt+.001) for r,xt in ((.17,.03),(.27,.008)) for e in (-1,1)]+[P(r,e*.003,xt-.006) for r,xt in ((.17,.03),(.27,.008)) for e in (-1,1)])
        put(g,'rec',gv)
    # hub boss, outer lip (polished), inner barrel step
    put(g,'alloy',lathe_x([(.0,.062),(.06,.062),(.075,.054),(.1,.046),(.108,.03),(.108,-.01)],32,FX))
    put(g,'chrome',lathe_x([(.28,-.012),(.286,.006),(.3,.012),(.307,.008),(.309,-.004),(.304,-.014),(.29,-.016)],48,FX))
    put(g,'alloy',lathe_x([(.29,-.016),(.288,-.03),(.27,-.034)],64,FX))
    # centre cap and five lug nuts
    put(g,'chrome',lathe_x([(.04,.062),(.04,.068),(.034,.076),(.02,.081),(0,.082)],32,FX))
    put(g,'black',lathe_x([(.012,.0821),(0,.0822)],16,FX))
    for k in range(5):
        a=k*2*math.pi/5+.3; cy,cz=.058*math.cos(a),.058*math.sin(a)
        n=hl([(FX+x,cy+.0095*math.cos(j*math.pi/3),cz+.0095*math.sin(j*math.pi/3)) for x in (.056,.07) for j in range(6)]); finish(n,.002,1); put(g,'chrome',n)
    # ventilated, cross-drilled brake disc and its hat
    dk=lathe_x([(.13,.011),(.24,.011),(.24,-.011),(.13,-.011),(.13,.011)],48,0)
    put(g,'disc',dk)
    a=Acc()
    for k in range(36):
        an=k*2*math.pi/36+.05; r=.16+(k%3)*.028
        for e in (-1,1): a.quad((e*.0118,r*math.cos(an),r*math.sin(an)),(0,.0042,0),(0,0,.0042))
    put(g,'black',a.obj())
    put(g,'disc',lathe_x([(.13,.03),(.06,.03),(.06,.05),(0,.05)],40,0))

if want('wc'):
    g='wc'
    # four-piston caliper hugging the disc edge (top rear), bridged over the rim of the disc
    bm=bmesh.new(); R=[]
    a0=math.atan2(-.1,.19); n=14
    for i in range(n+1):
        a=a0-.55+1.1*i/n; c,s_=math.cos(a),math.sin(a)
        ring=[(x,r) for (x,r) in ((-.05,.17),(-.05,.262),(-.036,.276),(.036,.276),(.05,.262),(.05,.17),(.03,.162),(-.03,.162))]
        R.append([bm.verts.new(G(x,r*c,r*s_)) for x,r in ring])
    for A,B in zip(R,R[1:]):
        for k in range(8):
            k1=(k+1)%8; bm.faces.new((A[k],A[k1],B[k1],B[k]))
    bm.faces.new(R[0]); bm.faces.new(list(reversed(R[-1])))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    cal=link('cal',bm); finish(cal,.006,1); put(g,'cal',cal)
    for e in (-1,1):
        a=a0+e*.3; c,s_=math.cos(a),math.sin(a)
        put(g,'black',hl([(x,r*c+dt*-s_,r*s_+dt*c) for x in (.05,.054) for r in (.19,.24) for dt in (-.018,.018)]))

PARTS={}
for (g,m_),objs in BUCKET.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    C.view_layer.objects.active=objs[0]; bpy.ops.object.join(); objs[0].name=g+'_'+m_; PARTS[g+'_'+m_]=m_
print('PARTS',PARTS)
