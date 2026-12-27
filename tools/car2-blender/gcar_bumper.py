# Front bumpers of the mass-production cars (V392): one body-coloured cover that wraps round the corners, with intake and corner ducts sunk
# into it, a shoulder along its upper edge, a carbon lip that follows it round the corner and a honeycomb deep in the intake.
# Everything is laid out flat - u: way along the bumper from the middle (= x on the flat front), y: height, o: how far it stands off the skin -
# and then put on the car by wrap(); endshape() bends it together with the rest of the nose.
class Wrap:
    def __init__(s,c):
        s.c=c; s.ze=max(c.zN+.014,c.zF-.26); s.uf=c.W-.24; s.T={}
        s.L=s.tab(.5)[-1][0]                                   # length of the bumper from the middle to its end on the wing
    def tab(s,y):
        y=round(y,4); r=s.T.get(y)
        if r is None:
            c=s.c; D=c.zF-s.ze; P=[(0,c.zF)]+[(c.X(c.zF-D*(k/40)**2,y),c.zF-D*(k/40)**2) for k in range(41)]; r=[(0,)+P[0]]
            for a,b in zip(P,P[1:]): r.append((r[-1][0]+math.hypot(b[0]-a[0],b[1]-a[1]),)+b)
            s.T[y]=r
        return r
    def at(s,u,y):
        r=s.tab(y)
        if u>s.uf: u=s.uf+(u-s.uf)*(r[-1][0]-s.uf)/(s.L-s.uf)
        u=min(max(u,0),r[-1][0])
        for a,b in zip(r,r[1:]):
            if u<=b[0]: t=(u-a[0])/((b[0]-a[0]) or 1); return (a[1]+(b[1]-a[1])*t,y,a[2]+(b[2]-a[2])*t)
        return (r[-1][1],y,r[-1][2])
    def N(s,u,y):
        e=.009
        return (0,0,1) if u<.02 else norm(cross(sub(s.at(min(u+e,s.L),y),s.at(u-e,y)),sub(s.at(u,y+e),s.at(u,y-e))))
    def __call__(s,u,y,o=0): return add(s.at(u,y),s.N(u,y),o)
def fsolid(rows,back):                                         # closed slab: front sheet of points (u,y,o), flat back
    bm=bmesh.new(); A=[[bm.verts.new(p) for p in r] for r in rows]; B=[[bm.verts.new((p[0],p[1],back)) for p in r] for r in rows]; n,m=len(A),len(A[0])
    for j in range(n-1):
        for i in range(m-1): bm.faces.new((A[j][i],A[j][i+1],A[j+1][i+1],A[j+1][i])); bm.faces.new((B[j][i],B[j+1][i],B[j+1][i+1],B[j][i+1]))
    for i in range(m-1): bm.faces.new((A[0][i],B[0][i],B[0][i+1],A[0][i+1])); bm.faces.new((A[-1][i],A[-1][i+1],B[-1][i+1],B[-1][i]))
    for j in range(n-1): bm.faces.new((A[j][0],A[j+1][0],B[j+1][0],B[j][0])); bm.faces.new((A[j][-1],B[j][-1],B[j+1][-1],A[j+1][-1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('fs'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('fs',me); bpy.context.scene.collection.objects.link(o); return o
def fprism(P,o0,o1,g=.012):                                    # opening, a little wider at the front
    cx,cy=mid(P); hx=max(abs(p[0]-cx) for p in P); hy=max(abs(p[1]-cy) for p in P); bm=bmesh.new()
    A=[bm.verts.new((x,y,o0)) for x,y in P]; B=[bm.verts.new((x if x<=0 else cx+(x-cx)*(1+g/hx),cy+(y-cy)*(1+g/hy),o1)) for x,y in P]; n=len(P)
    bm.faces.new(A[::-1]); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('fp'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('fp',me); bpy.context.scene.collection.objects.link(o); return o
def modi(o,*ms):
    bpy.context.view_layer.objects.active=o
    for t,kw in ms:
        m=o.modifiers.new('m',t); [setattr(m,k,v) for k,v in kw.items()]; bpy.ops.object.modifier_apply(modifier=m.name)
def bumper(c,K,intake,duct,top=.612,off=.030,rise=.008,vanes=('v',2),blades=(.33,.67),hexR=.0165,lipd=.052,slats=0,fog=None):
    W_=Wrap(c); L=W_.L; hx=max(p[0] for p in intake)
    # ---- cover ----
    # the cover swells out of the skin and dies away into it again, above and on the wing: no edge, no step (user: bumper and car must be joined smoothly)
    sm=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(min(1,max(0,t))); y0_,y1_=top-.052,top+.012
    PR=[(y,off*sm((y-.312)/.05)) for y in (.312,.322,.332,.342,.352,.362)]+[(.42,off),(.49,off),(y0_,off)]+[(y0_+(y1_-y0_)*k/9,off*sm(1-k/9)-.0008*(k==9)) for k in range(1,10)]
    U=[-.02,0,.12,.24,.36,.45,.53,.61]; U=[u for u in U if u<W_.uf-.03]+[W_.uf+(L-W_.uf)*k/14 for k in range(15)]
    ed=lambda u:sm((L-u)/min(.15,L-W_.uf))-.03*(u>L-1e-6)
    ob=fsolid([[(u,y,o*ed(u)) for u in U] for y,o in PR],-.004)
    for P_ in (intake,duct): 
        cu=fprism([(p[0] if p[0]>.001 else -.05,p[1]) for p in P_],-.02,.09); modi(ob,('BOOLEAN',dict(object=cu,operation='DIFFERENCE',solver='EXACT'))); bpy.data.objects.remove(cu,do_unlink=True)
    modi(ob,('BEVEL',dict(width=.0045,segments=2,limit_method='ANGLE',angle_limit=math.radians(38),use_clamp_overlap=True)),('TRIANGULATE',{}))
    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(1,0,0),clear_inner=True)
    for k in range(1,60):                                       # long triangles follow the bend of the corner only when they are cut
        u=W_.uf+(L-W_.uf)*k/14 if k<14 else None
        if u: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=.0015,plane_co=(u,0,0),plane_no=(1,0,0))
    for y in (.37,.44): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=.0015,plane_co=(0,y,0),plane_no=(0,1,0))
    bmesh.ops.triangulate(bm,faces=bm.faces)
    M=Mesh(K+'cov','nose|paint',smooth=50)
    for f in bm.faces:
        q=[tuple(v.co) for v in f.verts]
        if max(p[2] for p in q)<-.003: continue                 # the back lies on the skin: not needed
        if max(p[0] for p in q)<1e-4: continue
        M.f([W_(p[0],p[1],p[2]) for p in q])
    bm.free(); bpy.data.objects.remove(ob,do_unlink=True)
    # ---- hollows: black floor, honeycomb or slats, blades ----
    B=lambda k,l,sm=30: Mesh(K+k,'nose|'+l,smooth=sm)
    ctr=(0,mid(intake)[1]); rpatch(B('ib','black',40),W_,ctr,intake,.003,nr=3); rpatch(B('db','black',40),W_,mid(duct),duct,.010,nr=4)
    ys=[p[1] for p in intake]; y0,y1=min(ys),max(ys)
    if slats:
        Ms=B('is','gun')
        for k in range(slats): y=y0+(y1-y0)*(k+.5)/slats; bars(Ms,W_,dens(W_,[(0,y),(span(intake,y=y)[1]+.004,y)],False),.010,.017,.003)
    else: HEX.append((K+'hex','nose|gun',c,[p for p in intake]+[(-x,y) for x,y in reversed(intake) if x>.001],.004,.017,hexR))
    Mb=B('bl','piano')
    for f in blades: y=y0+(y1-y0)*f; bars(Mb,W_,dens(W_,[(0,y),(span(intake,y=y)[1]+.005,y)],False),.009,.012,.017)
    kd,n=vanes; Mv=B('dv','piano'); xs=[p[0] for p in duct]; dy=[p[1] for p in duct]
    for k in range(n):
        f=(k+1)/(n+1)
        if kd=='v':
            x=min(xs)+(max(xs)-min(xs))*(.15+.7*f); s_=span(duct,x=x); q=[(x-.012,s_[0]-.004),(x+.012,s_[1]+.004)]
        else: y=min(dy)+(max(dy)-min(dy))*f; s_=span(duct,y=y); q=[(s_[0]-.004,y),(s_[1]+.004,y)]
        bars(Mv,W_,dens(W_,q,False),.007,.017,.010)
    if fog:                                                     # round lamp in the duct
        x,y,r=fog; ring=lambda M,r0,o0,r1,o1,n=18: M.grid([[W_(x+rr*math.cos(2*PI*i/n),y+rr*math.sin(2*PI*i/n),o) for i in range(n+1)] for rr,o in ((r0,o0),(r1,o1))])
        M=B('fr','gun',50); ring(M,r*1.22,.008,r*1.22,.024); ring(M,r*1.22,.024,r,.024); M=B('fc','chrome',50); ring(M,r,.024,r*.5,.012); M=B('fl','light',50); ring(M,r*.5,.012,0,.012); M=B('fg','lens',50); ring(M,r,.023,r*.6,.027); ring(M,r*.6,.027,0,.029)
    # ---- carbon lip: a blade that follows the cover round the corner and turns up a little at its end ----
    UL=[0,.2,.4,.55]+[W_.uf+(L-W_.uf)*k/9 for k in range(10)]; UL=sorted(u for u in UL if u<L-.02)+[L-.02]; e=lambda u:max(0,(u-W_.uf)/(L-W_.uf)); M=B('lip','carbon',28)
    q=lambda y,o,f=1: [W_(u,y+.014*e(u)**2,(o*(1-.55*e(u)**3) if f else o)) for u in UL]
    M.grid([q(.302,-.02,0),q(.300,lipd-.004),q(.304,lipd),q(.309,lipd-.001),q(.322,off-.012),q(.326,.0)])
    u=UL[-1]; M.f([W_(u,y+.014,o*.45 if o>0 else o) for y,o in ((.302,-.02),(.300,lipd-.004),(.304,lipd),(.309,lipd-.001),(.322,off-.012),(.326,0))])
HEX=[]
def fbend(c,x,y):                                              # what endshape() takes off the front face at (x,y): the game uses the same numbers
    P=c.P; xf=c.W*c.FX; return [P.get('pf',.17)/(c.W-xf),xf,.02/c.W,P.get('lf',.34),c.Y2,P.get('cf',.38),c.Y1]
def extra(out):                                                # pieces the game makes itself: honeycombs
    r5=lambda v:round(v,5)
    for k,l,c,P,o0,o1,R in HEX: out[k]={'k':'h','L':l,'P':[[r5(x),r5(y)] for x,y in P],'z':[r5(c.zF+o0),r5(c.zF+o1)],'R':R,'b':[r5(v) for v in fbend(c,0,0)]}
