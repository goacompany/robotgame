# Front and rear ends of the mass-production cars: everything beyond the wheel arches is one skin, cut into real panels (bonnet edge, wing corner, boot
# lid, painted bumper cover, dark valance) by shut lines, with openings that have a rolled edge, walls and a floor. An end is laid out flat:
#   u: way round the car from the middle to the wheel arch (= x on the face), y: height, o: how far a point stands off the skin;
# End.P puts a point on the car, bent the way endshape() bends the rest. The skin comes from the Car's own section, so it follows when the body changes.
GDP=.0035                                                      # depth of a shut line, as in build_body
def smo(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def prof(*q,r=.25):                                            # soft profile over the height, for arrays
    f=soft(list(q),r); ys=np.linspace(q[0][0],q[-1][0],600); v=np.array([f(y) for y in ys]); return lambda y: np.interp(y,ys,v)
def unit(n): return n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-12)
def curve(q,z): v=q[:,2]; return sum(q[a]*np.prod([(z-v[b])/(v[a]-v[b]) for b in range(4) if b!=a]) for a in range(4))      # point at z on the curve through four points
class End:
    def __init__(s,c,sd,yt,yb,h=None,dz=0):
        """sd: 1 nose, -1 tail; yt: the face reaches at least up to here at the end; yb: height of the shut line between bumper and wing; h(u,y): relief of the bumper; dz: moves the joint of the panels (no line there any more) this far to the wheel, where the armour it becomes needs the room"""
        s.c=c; s.sd=sd; s.yb=yb; s.part,s.wing=('nose','fender') if sd>0 else ('tail','quarter'); s.zE,s.zP=(c.zF,c.zN) if sd>0 else (c.zR,c.zT); s.h=h or (lambda u,y: 0*u); s.bend=endbend(c); c.__dict__.setdefault('ends',{})[s.part]=s
        g=s.g=next(q for q in PIECES if q.key==c.key+'skin'); R=s.R=np.array(g.rows,dtype=float); z=R[0,:,2]; s.nr=len(R)
        s.ar=c.ar(sd*(c.wz+.1)); s.I=[]
        for i in sorted((i for i in range(len(z)) if z[i]*sd>c.wz),key=lambda i:-sd*z[i]):      # the columns from the end face to where the edge of the wheel arch has come up past the bumper
            s.I.append(i)
            if R[0,i,1]>yb+.012: break
        s.iR=[i for i in s.I if z[i]*sd<c.wz+s.ar+.0005]; s.iP=int(np.argmin(abs(z-s.zP))); s.S=s.I[:s.I.index(s.iP)+1]; s.zA=sd*(c.wz+s.ar+c.AM); s.zL=float(z[s.I[-1]]); iE=s.I[0]
        s.ju=next(j for j in range(s.nr) if R[j,iE,1]>=yt); s.jb=next(j for j in range(s.nr) if R[j,s.I[len(s.S)-1:],1].min()>=yb+.03)
        L=[j for j in range(s.nr-1) if (g.code[j][s.iP-3*sd] or '').endswith('|seal') and R[j,s.iP-3*sd,1]>c.Y2+.1]; s.jf=L[-1] if L else None      # the long shut line of the bonnet / boot lid
        # the skin as a smooth table over (u,y)
        t=Car(c.key,c.P); t.ARC=4; s.Y0=c.Y0; s.dy=.006; s.du=.004; ny=int((R[s.ju,s.S,1].max()-s.Y0)/s.dy)+6; D=abs(s.zE-s.zL); K=200; zk=[s.zE-sd*D*(k/K)**1.5 for k in range(K+1)]; C=[]
        for m in range(ny):
            x=np.array([0]+[max(0,t.X(q,s.Y0+m*s.dy)) for q in zk]); zz=np.array([s.zE]+zk); C.append((np.concatenate([[0],np.cumsum(np.hypot(np.diff(x),np.diff(zz)))]),x,zz))
        s.ye=R[s.ju,iE,1]; s.uf=R[s.ju,iE,0]+.001; s.L=C[int(.2/s.dy)][0][-1]; s.ug=np.arange(0,s.L+s.du,s.du); s.Tx=np.zeros((ny,len(s.ug))); s.Tz=s.Tx.copy()
        for m,(l,x,zz) in enumerate(C): u=np.where(s.ug>s.uf,s.uf+(s.ug-s.uf)*(l[-1]-s.uf)/(s.L-s.uf),s.ug); s.Tx[m]=np.interp(u,l,x); s.Tz[m]=np.interp(u,l,zz)
        s.xe=np.array([t.X(s.zE,s.Y0+m*s.dy) for m in range(ny)]); s.ya=s.Y0+np.arange(ny)*s.dy
        s.xg=float(R[s.jf,iE,0]) if s.jf else None; s.yg=float(R[s.jf,iE,1]) if s.jf else None      # where that shut line comes over the edge
        for j in range(s.jb,s.nr):                             # the ring round the car at the joint of the panels is no line of a real car: closed above the bumper
            if j!=s.jf and abs(R[j,s.iP+1,2]-s.zP)<.006: R[j,s.iP]=(R[j,s.iP-1]+R[j,s.iP+1])/2
            if dz: R[j,s.iP]=curve(R[j,[s.iP+2*sd,s.iP,s.iP-2*sd,s.iP-3*sd]],s.zP-sd*dz)
            for k in (1,-1):                                   # the narrow cells beside it are not needed there: half way to the next column, on the curve through the points round it
                q=R[j,[s.iP-2*k,s.iP,s.iP+2*k,s.iP+3*k]]; R[j,s.iP+k]=curve(q,(q[1,2]+q[2,2])/2)
        s.zP-=sd*dz; s.B=s.bend(R.reshape(-1,3)).reshape(R.shape)
    def flat(s,u,y):
        u=np.asarray(u,float); y=np.asarray(y,float); ny,nu=s.Tx.shape; a=abs(u)/s.du; b=(y-s.Y0)/s.dy; i=np.clip(np.floor(a).astype(int),0,nu-2); j=np.clip(np.floor(b).astype(int),0,ny-2); p=np.clip(a-i,0,1); q=b-j
        w=lambda t:(-.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3); A,B=w(p),w(q); x=0; z=0
        for n in range(4):
            for m in range(4): ii=i+m-1; k=A[m]*B[n]; jj=np.clip(j+n-1,0,ny-1); x=x+k*s.Tx[jj,np.clip(abs(ii),0,nu-1)]*np.where(ii<0,-1,1); z=z+k*s.Tz[jj,np.clip(abs(ii),0,nu-1)]
        fl=(abs(u)<np.interp(y,s.ya,s.xe)-.012)|((y>s.ye-.012)&(abs(u)<=s.uf)); return np.stack([np.where(fl,abs(u),x)*np.where(u<0,-1,1),y,np.where(fl,s.zE,z)],-1)      # fl: the flat middle
    def P(s,u,y,o=0,e=.005):
        u=np.asarray(u,float); y=np.asarray(y,float); n=unit(np.cross(s.flat(u+e,y)-s.flat(u-e,y),s.flat(u,y+e)-s.flat(u,y-e)))*s.sd; return s.bend(s.flat(u,y)+n*np.asarray(s.h(u,y)+o)[...,None])
    def N(s,u,y,o=0,eu=.003,ey=.0012):
        u=np.asarray(u,float); y=np.asarray(y,float); return unit(np.cross(s.P(u+eu,y,o)-s.P(u-eu,y,o),s.P(u,y+ey,o)-s.P(u,y-ey,o)))*s.sd
    def uz(s,z,y): u=s.ug[s.ug>.3]; return float(np.interp(-s.sd*z,-s.sd*s.flat(u,np.full(len(u),y))[:,2],u))      # where the line z = const runs
    def proj(s,d=0,m=None):
        """for the detail builders: P(a,b,off); d: floor of a pocket, m: stretches the layout round the corner"""
        m=m or (lambda a:a); f=lambda a,b,o=0: tuple(float(v) for v in s.P(m(a),b,o-d)); f.N=lambda a,b: tuple(float(v) for v in s.N(m(a),b)); return f
    def gn(s,j,i): B=s.B; a,b=B[max(0,j-1),i],B[min(s.nr-1,j+1),i]; return unit(np.cross(b-a,B[j,min(B.shape[1]-1,i+1)]-B[j,max(0,i-1)]))
    def bn(s,j,i):
        """normal on the border to the body: the one the game gives that point from the cells that stay, so that no seam shows"""
        n=np.zeros(3)
        for b,a in ((j-1,i-1),(j-1,i),(j,i-1),(j,i)):
            if b<0 or b<s.jb and min(s.I)<=a<max(s.I) or b>s.nr-2 or a<0 or a>s.B.shape[1]-2 or not s.g.code[b][a] or (a>=s.iP if s.sd>0 else a<s.iP): continue
            p,q,e,f=s.B[b,a],s.B[b,a+1],s.B[b+1,a+1],s.B[b+1,a]
            for t,hit in (((p,q,e),(b,a)!=(j-1,i)),((p,e,f),(b,a)!=(j,i-1))):
                if hit: n+=np.cross(t[1]-t[0],t[2]-t[0])
        g=s.gn(j,i); l=np.linalg.norm(n); return g if l<1e-12 or abs(n@g)<.5*l else n/l*np.sign(n@g)
    def cn(s,x,y): e=.002; f=lambda a,b: s.bend(np.array([a,b,s.zE])); return unit(np.cross(f(x+e,y)-f(x-e,y),f(x,y+e)-f(x,y-e)))*s.sd
NMS=[]
class NM:
    """triangles with their own normals: taken over as they are (extra()); a plain Mesh stands in for them in Blender"""
    def __init__(s,key,label): s.key=key; s.label=label; s.p=[]; s.n=[]; s.t=[]; s.k=0; s.m=None; NMS.append(s)
    def add(s,p,n,t):
        p=np.asarray(p,float).reshape(-1,3).copy(); n=np.asarray(n,float).reshape(-1,3).copy(); t=np.asarray(t,int).reshape(-1,3); mid=abs(p[:,0])<2e-4; p[mid,0]=0; n[mid,0]=0; n=unit(n)
        cr=lambda: np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
        t=t[np.linalg.norm(cr(),axis=1)>1e-9]
        if not len(t): return
        b=(cr()*(n[t[:,0]]+n[t[:,1]]+n[t[:,2]])).sum(1)<0; t[b]=t[b][:,[0,2,1]]; s.p.append(p); s.n.append(n); s.t.append(t+s.k); s.k+=len(p)
    def done(s):
        if not s.p: NMS.remove(s); return
        p,n,t=np.concatenate(s.p),np.concatenate(s.n),np.concatenate(s.t); u=np.unique(t); r=np.zeros(len(p),int); r[u]=np.arange(len(u)); s.p,s.n,s.t=p[u],n[u],r[t]
        s.m=Mesh(s.key,s.label,smooth=True); s.m.bent=True; s.m.V=[tuple(q) for q in s.p.tolist()]; s.m.F=[list(q) for q in s.t.tolist()]
    def out(s,sc=4):
        k=np.concatenate([np.round(s.p*32767/sc),np.round(s.n*127)],1).astype(int); v,i=np.unique(k,axis=0,return_inverse=True); t=i.reshape(-1)[s.t]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; w=len(v)>=65536
        return {'k':'m','L':s.label,'s':sc,'p':b64(v[:,:3].astype(np.int16)),'n':b64(v[:,3:].astype(np.int8)),'i':b64(t.reshape(-1).astype(np.uint32 if w else np.uint16)),'w':4 if w else 2}
# ---- outlines in (u,y): closed, or open on the centre line (first and last point at u=0) ----
def cen(o): return min(p[0] for p in o)<1e-6
def walk(q,st=.03):
    r=[]
    for a,b in zip(q,q[1:]): n=max(1,math.ceil(math.hypot(b[0]-a[0],b[1]-a[1])/st)); r+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n)]
    return r+[q[-1]]
def outl(o,st=.03):
    """anticlockwise, long edges divided; a centred outline starts and ends on the centre line"""
    o=[(float(a),float(b)) for a,b in o]; o=o if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(o,o[1:]+o[:1]))>0 else o[::-1]
    if not cen(o): return walk(o+o[:1],st)[:-1]
    k=next(i for i in range(len(o)) if o[i][0]<1e-6 and o[i-1][0]<1e-6); return walk(o[k:]+o[:k],st)
def shift(q,d,close=False):
    """a line moved d to its left (an anticlockwise outline: inwards)"""
    n=len(q); r=[]
    for i,p in enumerate(q):
        if not close and i in (0,n-1) and p[0]<1e-6 and q[0][0]<1e-6 and q[-1][0]<1e-6: r.append((0.,p[1]+(d if i==0 else -d))); continue      # centred outline
        a=q[i-1] if i or close else None; b=q[(i+1)%n] if i<n-1 or close else None; e=(p[0]-a[0],p[1]-a[1]) if a else (b[0]-p[0],b[1]-p[1]); f=(b[0]-p[0],b[1]-p[1]) if b else e
        l=math.hypot(*e) or 1; m=math.hypot(*f) or 1; x=-(e[1]/l+f[1]/m); y=e[0]/l+f[0]/m; k=2/max(x*x+y*y,1.2); r.append((max(0.,p[0]+x*d*k),p[1]+y*d*k))
    return r
def away(u,y,q):
    """distance of the points (u,y) from the polyline q"""
    d=np.full(np.shape(u),9.)
    for a,b in zip(q,q[1:]): vx,vy=b[0]-a[0],b[1]-a[1]; t=np.clip(((u-a[0])*vx+(y-a[1])*vy)/(vx*vx+vy*vy+1e-12),0,1); d=np.minimum(d,np.hypot(u-a[0]-vx*t,y-a[1]-vy*t))
    return d
def inset(o,d):
    """the outline moved inwards; where a corner is rounded tighter than d the points would fold over: they meet in the corner instead"""
    c=cen(o); q=shift(o,d,not c); n=len(q)
    if d<=0: return q
    a=np.array(q); bad=away(a[:,0],a[:,1],o if c else o+o[:1])<d*.97
    if c: bad[0]=bad[-1]=False
    if not bad.any() or bad.all(): return q
    k=0 if c else int(np.argmin(bad)); ix=[(k+i)%n for i in range(n)]; i=0
    while i<n:
        if not bad[ix[i]]: i+=1; continue
        j=i
        while j<n and bad[ix[j]]: j+=1
        g=lambda m: q[ix[m%n]]; (x1,y1),(x2,y2),(x3,y3),(x4,y4)=g(i-2),g(i-1),g(j+1),g(j); D=(x2-x1)*(y4-y3)-(y2-y1)*(x4-x3); p=((x2+x4)/2,(y2+y4)/2)
        if abs(D)>1e-9:
            t=((x3-x1)*(y4-y3)-(y3-y1)*(x4-x3))/D; z=(x1+(x2-x1)*t,y1+(y2-y1)*t)
            if math.hypot(z[0]-p[0],z[1]-p[1])<d*3: p=z
        for m in range(i,j): q[ix[m]]=p
        i=j
    return q
def within(u,y,o):
    c=np.zeros(np.shape(u),bool)
    for a,b in zip(o,o[1:]+o[:1]):
        if a[1]!=b[1]: c^=((a[1]>y)!=(b[1]>y))&(u<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return c
def cdt(pts,edges):
    from mathutils.geometry import delaunay_2d_cdt
    v,_,f,ov,_,_=delaunay_2d_cdt([Vector((float(p[0]),float(p[1]))) for p in pts],edges,[],0,1e-6); return np.array([(p.x,p.y) for p in v]),np.array([q for q in f if len(q)==3],int),ov
def bands(E,K,o,rings,fl=None,part=None):
    """walls round an opening. rings: (inset, depth, turn of the normal: -1 outwards, 0 off the skin, 1 into the opening; material up to this ring); fl(u,y): which material the rolled edge has there"""
    c=cen(o); R=[]; n=len(o); M={}
    for d,z,t,m in rings:
        q=np.array(inset(o,d)); a=np.array(inset(o,d+.002)); p=E.P(q[:,0],q[:,1],-z); w=unit(E.P(a[:,0],a[:,1],-z)-p); R.append((p,E.N(q[:,0],q[:,1],-z)*math.cos(t*PI/2)+w*math.sin(t*PI/2),m))
    for (p,a,m),(q,b,l0) in zip(R,R[1:]):
        for i in range(n-1 if c else n): j=(i+1)%n; l=fl((o[i][0]+o[j][0])/2,(o[i][1]+o[j][1])/2) if l0=='paint' and fl else l0; M.setdefault(l,[]).append(([p[i],p[j],q[j],q[i]],[a[i],a[j],b[j],b[i]]))
    for l,L in M.items():
        nm=NM(K+('cov' if l=='paint' else '_'+l),(part or E.part)+'|'+l)
        for p,a in L: nm.add(p,a,[(0,1,2),(0,2,3)])
        nm.done()
def patch(E,K,label,o,d=0,st=.05):
    """a sheet inside the outline o, d deep: floor of a pocket, lens"""
    o=outl(o,.035); u=[p[0] for p in o]; y=[p[1] for p in o]; n=len(o); ex=[]; a=min(u)+st*.5
    while a<max(u):
        ex+=[(a,b) for b in np.arange(min(y)+st*.5,max(y),st) if within(np.array([a]),np.array([b]),o)[0] and away(np.array([a]),np.array([b]),o+o[:1])[0]>st*.25]; a+=st if a<E.uf-.05 else st*.5
    v,f,_=cdt(o+ex,[(i,(i+1)%n) for i in range(n)]); c=v[f].mean(1); f=f[within(c[:,0],c[:,1],o)]; M=NM(K,label); M.add(E.P(v[:,0],v[:,1],-d),E.N(v[:,0],v[:,1],-d),f); M.done()
def pocket(E,K,o,deep,r=.006,wall='well',floor='well',lip=.012,draft=.10,fl=None):
    """an opening in the skin: rolled edge and a piece of wall in paint, dark wall, floor. Its outline goes to face() as a hole; returns the outline of the floor"""
    o=outl(o); q=inset(o,r+draft*(deep-r)); bands(E,K+'w',o,[(r*math.sin(t*PI/2),r*(1-math.cos(t*PI/2)),t,'paint') for t in (0,.34,.67,1)]+[(r+draft*(lip-r),lip,1,'paint')]*(lip>r)+[(r+draft*(deep-r),deep,1,wall)],fl)
    if floor: patch(E,K+'f',E.part+'|'+floor,q,deep)
    return q
def face(E,K,holes,lines,region=None,rows=(),creases=()):
    """the skin of the end: triangulated with every shut line (points, half width), opening and crease as an edge, and handed out to its panels"""
    s=E; R,B,g,I,S,sd,pan=s.R,s.B,s.g,s.I,s.S,s.sd,s.part; iE=I[0]; jf=s.jf
    # the top of the end, from the shoulder to the middle: the cells of the skin as they are
    Nr={(j,i):s.bn(j,i) if i==s.iP else s.gn(j,i) if i!=iE else s.cn(R[j,i,0],R[j,i,1]) for j in range(s.ju,s.nr) for i in S}; W=B.copy(); up=NM(K+'upcov',pan+'|paint'); ut=NM(K+'uptr',pan+'|seal')
    if jf:
        for i in S[:-1]: W[jf,i]-=Nr[jf,i]*GDP
    for j in range(s.ju,s.nr-1):
        for a,b in zip(S,S[1:]): (ut if jf and jf-1<=j<=jf else up).add([W[j,a],W[j,b],W[j+1,b],W[j+1,a]],[Nr[j,a],Nr[j,b],Nr[j+1,b],Nr[j+1,a]],[(0,1,2),(0,2,3)])
    up.done(); ut.done()
    # border of the face, with the points of the skin it meets
    V=[]; ov={}; ED=[]
    def lip(r):                                                # normal on the edge of the wheel arch: that of the lip beside it
        a=(r[2]*sd-s.c.wz)/s.ar**2; b=max(0,r[1]-s.c.AC)/s.c.AH**2; l=math.hypot(a,b)/.008; y=r[1]+b/l; return s.N(s.uz(r[2]+sd*a/l,y),y)
    def skin(j,i): r=R[j,i]; ov[len(V)]=(W[j,i],Nr[j,i]) if (j,i) in Nr else (B[j,i],s.bn(j,i) if j else lip(r)); V.append((r[0] if i==iE else s.uz(r[2],r[1]),r[1]))
    uc=s.uf; U=[float(v) for v in np.concatenate([np.arange(0,uc-.07,.055),np.linspace(uc-.05,uc+.20,12),np.linspace(uc+.24,s.L-.05,max(2,int((s.L-uc-.29)/(.05 if s.L-uc>.5 else .02))+2))])]; lb=s.uz(R[0,s.iR[0],2],s.Y0)
    # heights of the points inside, closer where the relief is steep
    yy=np.linspace(s.Y0,1.3,2400); vv=np.concatenate([[0],np.cumsum(np.hypot(np.diff(yy),np.diff(s.h(np.full(2400,.3),yy))))]); v_=lambda y: np.interp(y,yy,vv); y_=lambda v: np.interp(v,vv,yy); Y=sorted(set(rows)|{s.Y0}); YY=[]; y0_=R[-1,iE,1]
    for a,b in zip(Y,Y[1:]+[y0_]): n=max(1,math.ceil((v_(b)-v_(a))/.034)); YY+=[float(y_(v_(a)+(v_(b)-v_(a))*k/n)) for k in range(n)]
    def run(q):                                                # a line gets its points where the columns are
        r=[]
        for a,b in zip(q,q[1:]): r+=[a]+[(u,a[1]) for u in (U if b[0]>a[0] else U[::-1]) if min(a[0],b[0])+.006<u<max(a[0],b[0])-.006] if abs(a[1]-b[1])<1e-6 else walk([a,b])[:-1]
        return r+[q[-1]]
    V+=[(u,s.Y0) for u in U if u<lb-.01]
    for i in s.iR:
        skin(0,i)
        if i==s.iR[0]: V+=[(s.uz(sd*s.c.wz+(R[0,i,2]-sd*s.c.wz)*math.sqrt(1-(max(0,y-s.c.AC)/s.c.AH)**2),y),y) for y in LIPY]
    for j in range(1,s.jb+1):
        if R[j,I[-1],1]>V[-1][1]+2e-4: skin(j,I[-1])
    for i in I[len(S):-1][::-1]: skin(s.jb,i)
    for j in (range(s.jb,s.ju+1) if s.jb<=s.ju else range(s.jb,s.ju-1,-1)): skin(j,s.iP)
    for i in S[1:-1][::-1]: skin(s.ju,i)
    for j in range(s.ju,s.nr): skin(j,iE)
    V+=[(0.,y) for y in YY[::-1] if s.Y0+.001<y<y0_-.004]; nb=len(V); BP=V[:]; ED=[(i,(i+1)%nb) for i in range(nb)]
    def chain(q,close=False): k=len(V); n=len(q); V.extend(q); ED.extend((k+i,k+(i+1)%n) for i in range(n if close else n-1))
    HO=[outl(o) for o in holes]; G=[(run(q),w) for q,w in lines]
    for o in HO: chain(o,not cen(o))
    for q,w in G: chain(q); chain(shift(q,w)); chain(shift(q,-w))
    for q in creases: chain(walk(q))
    chain([(s.uz(s.zP,y),y) for y in np.linspace(s.Y0,R[s.jb,s.iP,1],14)][:-1])      # the joint of the two panels
    for y in rows: chain(run([(0.,y),(s.uz(s.zA,y),y)]))
    AM=s.c.AM; clear=lambda p,ol: min([9]+[float(away(np.array([p[0]]),np.array([p[1]]),o+o[:1])[0]) for o in ol])
    for dl in (AM-.004,AM+.004,AM+.016,AM+.038,AM+.068,AM+.102):      # round the wheel arch the rows follow its edge: both sides of the crisp edge of the lip, then the metal that swells towards it
        el=lambda t: ((s.ar+dl)*math.cos(max(0,t)),s.c.AC+s.c.AH*(1+dl/s.ar)*math.sin(t)) if t>0 else (s.ar+dl,s.c.AC+(s.c.AC-s.Y0)*t); pt=lambda t: (s.uz(sd*(s.c.wz+el(t)[0]),el(t)[1]),float(el(t)[1]))
        ok=lambda p: (p[1]<=s.Y0+1e-9 or within(np.array([p[0]]),np.array([p[1]]),BP)[0] and clear(p,[BP])>.004) and clear(p,HO)>.012 and p[0]>s.uf-.02; q=[]; t0=-1.
        for t in [-1.,-.67,-.33]+list(np.radians(np.arange(0.,89,5))):
            p=pt(t); k=ok(p)
            if q and not k:                                    # up to the border or the opening it runs into
                lo,hi=t0,t
                for _ in range(7): m=(lo+hi)/2; lo,hi=(m,hi) if ok(pt(m)) else (lo,m)
                if lo>t0+.003: q.append(pt(lo))
                if len(q)>1: chain(q)
                q=[]
            if k: q.append(p)
            t0=t
        if len(q)>1: chain(q)
    for j in range(s.jb+1,s.ju):                               # the shoulder: its rounding needs the rows of the skin, clear of openings and lines
        q=[]
        for p in [(s.uz(R[j,i,2],R[j,i,1]),float(R[j,i,1])) for i in S]+[None]:
            if p and min([9]+[float(away(np.array([p[0]]),np.array([p[1]]),o+o[:1])[0])-w for o,w in [(o,0) for o in HO]+G])>.012: q.append(p)
            else:
                if len(q)>1: chain(q)
                q=[]
    gu,gy=(q.ravel() for q in np.meshgrid(U+[s.L-.03],YY)); A=np.array(V); ed=np.array(ED); C2=lambda u,y: np.stack([u,v_(y)],-1); a=C2(*A[ed[:,0]].T); b=C2(*A[ed[:,1]].T); q=C2(gu,gy); dd=np.full(len(gu),9.)
    for x0,x1 in zip(a,b): w=x1-x0; t=np.clip((q-x0)@w/(w@w+1e-12),0,1); dd=np.minimum(dd,np.linalg.norm(q-x0-t[:,None]*w,axis=1))
    far=(np.hypot((abs(s.flat(gu,gy)[:,2])-s.c.wz)/s.ar,np.maximum(0,gy-s.c.AC)/s.c.AH)-1)*s.ar>AM+.115; k=far&within(gu,gy,BP)&(dd>np.where(gu<1e-6,.003,.008)); vt,f,org=cdt(np.concatenate([C2(*A.T),q[k]]),ED); u=vt[:,0].copy(); y=y_(vt[:,1])
    for i,l in enumerate(org):
        for m in l:
            if m<len(V): u[i],y[i]=V[m]; break
    cu,cy=u[f].mean(1),y[f].mean(1); ok=within(cu,cy,BP)
    for o in HO: ok&=~within(cu,cy,o)
    f,cu,cy=f[ok],cu[ok],cy[ok]; sink=np.zeros(len(u)); gr=np.zeros(len(f),bool)
    for q,w in G: sink=np.maximum(sink,GDP*np.clip(1-away(u,y,q)/w,0,1)); gr|=away(cu,cy,q)<w
    P=s.P(u,y,-sink); N=s.N(u,y)
    for i,l in enumerate(org):
        for m in l:
            if m in ov: P[i],N[i]=ov[m]; break
    wg=s.flat(cu,cy)[:,2]*sd<s.zP*sd-1e-5; mt=np.array(['seal' if a else region(b,d) if region else 'paint' for a,b,d in zip(gr,cu,cy)])
    for pn,w,k in ((pan,False,''),(s.wing,True,'w')):
        for m in sorted(set(mt)):
            t=f[(wg==w)&(mt==m)]
            if len(t): M=NM(K+k+('cov' if m=='paint' else m),pn+'|'+m); M.add(P,N,t); M.done()
    # the plain skin under it goes
    for i in range(min(I),max(I)):
        for j in range(s.nr-1):
            l=g.code[j][i]
            if (i>=s.iP if sd>0 else i<s.iP) or j<s.jb: g.code[j][i]=None
            elif l and i in (s.iP-1,s.iP) and l.endswith('|seal') and not (jf and jf-1<=j<=jf): g.code[j][i]=l.replace('|seal','|paint')
    for j in range(s.nr):
        for i in (s.iP-1,s.iP,s.iP+1): g.rows[j][i]=tuple(R[j,i].tolist())
    for q in PIECES:
        if q.key==c_key(s)+'cap_'+pan: q.code=[[None]*len(r) for r in q.code]
def c_key(s): return s.c.key
HEX=[]
def fin(M,E,q,w,d0,d1):
    """a bar w wide along the points q, from d0 to d1 deep: everything follows the skin"""
    M.bent=True; L,R=(np.array(shift(q,d)) for d in (w/2,-w/2)); S=[E.P(a[:,0],a[:,1],-d).tolist() for a,d in ((L,d0),(L,d1),(R,d1),(R,d0))]
    for i in range(len(q)-1):
        for k in range(4): a,b=S[k],S[(k+1)%4]; M.f([tuple(a[i]),tuple(a[i+1]),tuple(b[i+1]),tuple(b[i])])
    for i in (0,-1): M.f([tuple(a[i]) for a in S])
def hull(o):
    """both halves of a centred outline as one convex polygon without needless points (the game cuts the cells to it edge by edge)"""
    P=sorted({(round(a*q,5),round(b,5)) for a,b in o for q in (1,-1)}); r=[]
    for S in (P,P[::-1]):
        h=[]
        for p in S:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=1e-6: h.pop()
            h.append(p)
        r+=h[:-1]
    return r
def honey(E,K,o,o0,o1,R):                                       # a honeycomb the game makes itself, o0..o1 off the skin: it gets the bow of the face as a small table
    o=hull(o); x1=max(p[0] for p in o)+.01; y0=min(p[1] for p in o)-.01; y1=max(p[1] for p in o)+.01; nx,ny=12,9; u,y=np.meshgrid(np.linspace(0,x1,nx),np.linspace(y0,y1,ny)); HEX.append((K,E.part+'|rec',o,E.zE+o0,E.zE+o1,R,[x1,y0,y1,nx,ny],E.P(u,y)[...,2].ravel()-E.zE))
def extra(out):                                                # honeycombs, and the pieces with their own normals
    r5=lambda v:round(float(v),5)
    for k,l,P,z0,z1,R,b,T in HEX: out[k]={'k':'h','L':l,'P':[[r5(x),r5(y)] for x,y in P],'z':[r5(z0),r5(z1)],'R':R,'b':[r5(v) for v in b]+[[round(float(v),4) for v in T]]}
    for s in NMS: out[s.key]=s.out()
