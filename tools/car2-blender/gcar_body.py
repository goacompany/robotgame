# Mass-production cars: a parametric car body in Blender (right half, car space), cut at build time into the game's
# transforming panels (every cell / piece is labelled 'part|material'). Each style (g1..g5) gives its own proportions,
# roof line, window graphic, lamps, grille, tail lamps and wheels (gcar_styles.py).
# Panels: nose (front fascia), hood, fender, door, window (door glass), cabin (windscreen + roof), rearWin (rear glass
# + C-pillar), quarter, trunk, tail (rear fascia), floorF / floorM / floorR (underbody; the cabin comes from tools/mech-blender/build_cabin.py).
def pchip(pts):
    pts=sorted(pts); xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; n=len(pts)
    h=[xs[i+1]-xs[i] for i in range(n-1)]; d=[(ys[i+1]-ys[i])/h[i] for i in range(n-1)]
    m=[0.0]*n; m[0]=d[0]; m[-1]=d[-1]
    for i in range(1,n-1):
        if d[i-1]*d[i]<=0: m[i]=0
        else:
            w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    def f(x):
        if x<=xs[0]: return ys[0]
        if x>=xs[-1]: return ys[-1]
        i=max(k for k in range(n-1) if xs[k]<=x)
        t=(x-xs[i])/h[i]; t2=t*t; t3=t2*t
        return (2*t3-3*t2+1)*ys[i]+(t3-2*t2+t)*h[i]*m[i]+(-2*t3+3*t2)*ys[i+1]+(t3-t2)*h[i]*m[i+1]
    return f
def plin(pts):
    """straight lines between the points: a profile with real corners"""
    pts=sorted(pts)
    def f(x):
        if x<=pts[0][0]: return pts[0][1]
        for p,q in zip(pts,pts[1:]):
            if x<=q[0]: return p[1]+(q[1]-p[1])*(x-p[0])/((q[0]-p[0]) or 1)
        return pts[-1][1]
    return f
def ramp(a,b,x): t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cspl(pts):
    """natural cubic spline through the points (curvature runs on without steps, so a highlight does not jump): for the lines along the car"""
    pts=sorted(pts); xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; n=len(pts); h=[xs[i+1]-xs[i] for i in range(n-1)]; M=[0.0]*n; c=[0.0]*n; d=[0.0]*n
    for i in range(1,n-1):
        l=2*(h[i-1]+h[i])-h[i-1]*c[i-1]; c[i]=h[i]/l; d[i]=(6*((ys[i+1]-ys[i])/h[i]-(ys[i]-ys[i-1])/h[i-1])-h[i-1]*d[i-1])/l
    for i in range(n-2,0,-1): M[i]=d[i]-c[i]*M[i+1]
    def f(x):
        x=min(xs[-1],max(xs[0],x)); i=max(k for k in range(n-1) if xs[k]<=x); a=(xs[i+1]-x)/h[i]; b=1-a
        return a*ys[i]+b*ys[i+1]+((a**3-a)*M[i]+(b**3-b)*M[i+1])*h[i]**2/6
    return f
class Car:
    # The section of a real car body, from the sill up: sill with its own rounded edge, a soft line low on the doors (line 2, y2), a hollow door surface, the crisp
    # shoulder line (S) from headlamp to tail lamp, above it a surface that leans in, a round top edge, then bonnet / deck. Over the wheels the plan swells
    # (fF, fR) and the sheet metal runs out into the arch lip by itself (fla). The rows of the skin lie on these lines all along the car.
    Y0,Y1,Y2=.30,.42,.60; FX=.46   # FX: fold of the front and rear faces, as a part of the half width
    AM,AD=.022,.15                 # arch: width of the flat lip, how far out the metal starts to swell towards it
    NB,NS=9,16                     # rows: first row of the door surface (in the arches: the edge of the lip), first row of the shoulder line
    HT=(.17,.33,.49,.64,.77,.89)   # rows between them
    ARC=1                          # the roundings this many times finer (the ends take their own smooth copy of the section, gcar_bumper.py)
    def __init__(s,key,P):
        s.key=key; s.P=P; k=s.k=P['k']
        s.zF=P['zF']*k; s.zR=P['zR']*k; s.W=P['W']; s.sill=s.Y0; s.yc=P['yc']
        s.wz=1.45*k; s.AC=.42; s.AR=s.P.get('AR',.445); s.AT=s.AR*math.tan(PI/8); s.AH=.437      # AH: arch height over the axle; wheel arch: half an octagon round the tyre
        s.Hf=pchip([(z*k,h) for z,h in P['H']])
        s.bk=P.get('back',.2); s.zA=P['zA']*k; s.zC=(P['zC']-s.bk)*k; s.zB=-.6*k; s.zN=2.05*k; s.zT=-2.05*k; s.zD0=.62*k; s.zD1=-.72*k
        s.zM=P.get('bp',-.04)*k        # B-pillar / rear-door line
        s.zW=s.zA+P.get('cowl',.075)   # rear edge of the bonnet: the black cowl lies between it and the windscreen
        s.Lf=cspl([(z*k,h) for z,h in P['ln']])
        s.roof=[(z*k,h) for z,h in P['roof']]                            # corners of the roof line between the two glass bases
        s.RLf=soft([(s.zA,s.H(s.zA)-.03)]+s.roof+[(s.zC,s.H(s.zC)-.03)]); s.hm=max(h for _,h in s.roof)
        s.wt=P.get('wt',.66); s.SC={}; s.DC={}
    def rnd(s,z,r=.034): d=min(s.zF-z,z-s.zR); return r-math.sqrt(max(0,r*r-(r-d)**2)) if d<r else 0      # rolled edge round the front and rear face
    def A(s,z):
        P=s.P; a=s.W-P.get('waist',.012)*(1-ramp(s.wz-.95,s.wz-.40,abs(z)))
        c=P.get('chF',(.42,.045,.10,.15))     # front corners in plan: (start, cut there, start of the second face, cut at the end)
        a-=soft([(0,c[3]-.03),(c[2],c[1]),(c[0],0),(c[0]*1.7,0)])(s.zF-z)
        c=P.get('chR',(.34,.035,.09,.13)); return a-soft([(0,c[3]-.03),(c[2],c[1]),(c[0],0),(c[0]*1.7,0)])(z-s.zR)-s.rnd(z)
    def H(s,z):
        P=s.P; h=s.Hf(z)+P.get('duck',.03)*ramp(s.zR+.50,s.zR+.08,z)     # deck kicks up into a lip
        h-=soft([(0,P.get('chH',.07)-.028),(.10,.022),(.42,0),(.7,0)])(s.zF-z); return h-soft([(0,.022),(.09,0),(.2,0)])(z-s.zR)-s.rnd(z)
    def S(s,z): return min(s.Lf(z),s.H(z)-.03)                                    # height of the shoulder line
    def fw(s,z): return ramp(s.wz-.85,s.wz-.05,z)*ramp(s.zF-.06,s.wz+.10,z)      # the front wings crown over the wheel
    def dims(s,z):
        """the numbers of the section at z"""
        z=round(z,6); D=s.DC.get(z)
        if D is None:
            P=s.P; A=s.A(z); H=s.H(z); a=abs(z); w=1-ramp(s.wz-.84,s.wz-.28,a); q=1-ramp(s.wz-s.AR-.02,s.wz,a)     # w: doors, q: sill
            f=P.get('fF',.016)*ramp(s.wz-1.05,s.wz-.05,z)*ramp(s.zF-.22,s.wz+.10,z)+P.get('fR',.030)*ramp(-s.wz+1.0,-s.wz+.05,z)*ramp(s.zR+.03,-s.wz-.10,z)      # the wings swell in plan
            y2=s.Y1+P.get('l2',(.005,.050))[0]*w+(P.get('l2',(.005,.050))[1]-P.get('l2',(.005,.050))[0])*w*ramp(s.zD0,s.zD1,z); g=s.fw(z); S=s.S(z); c=P.get('wing',.026)
            T=(A-.054,H-.030+c*g); E=(A-.135,H-.012+c*.75*g); x2=A-.019+.004*w; L=(A+f,S); u=.008/math.hypot(T[0]-L[0],T[1]-L[1])
            yb,ya=y2+.035,S-.008; h=ya-yb; n=ramp(s.zN+.06,s.zN-.30,z); st=(L[0]-x2)/(ya-yb); m1=st+(P.get('und',.44)*(.55+.45*w)-st)*n; m0=st+(-P.get('low',.30)*w-.02-st)*n; x1=L[0]-.008*m1; x0=x2+.035*m0*.8      # n: towards the nose the flank goes flat under the bumper cover
            s.DC[z]=D=dict(A=A,H=H,w=w,q=q,S=S,y2=y2,T=T,E=E,L=L,x2=x2,yb=yb,ya=ya,h=h,x0=x0,x1=x1,m0=m0*h,m1=m1*h,g=g,u=u)
        return D
    def door(s,D,y):
        """the door surface between the two lines: gently hollow, drawn in hard right under the shoulder line"""
        t=clamp((y-D['yb'])/D['h'],0,1); t2=t*t; t3=t2*t; return (2*t3-3*t2+1)*D['x0']+(t3-2*t2+t)*D['m0']+(-2*t3+3*t2)*D['x1']+(t3-t2)*D['m1']
    def pts(s,z):
        """corner points (x,y) of the section, sill first"""
        D=s.dims(z); return [(D['A']-.078,s.Y0),(D['x2'],D['y2']),(s.door(D,s.Y2),s.Y2),D['L'],D['T'],D['E']]
    def sec(s,z):
        """rounded section without the arches: polyline from the sill to the edge of the bonnet / deck (Y goes on from there to the middle)"""
        z=round(z,6); r=s.SC.get(z)
        if r is None:
            D=s.dims(z); A,q=D['A'],D['q']; x2,y2=D['x2'],D['y2']; tk=lambda y: A-.078+(x2-A+.078)*(y-s.Y0)/(y2-s.Y0); mx=lambda y,x: (tk(y)+(x-tk(y))*q,y)
            r=[(tk(s.Y0),s.Y0),mx(.335,A-.046),mx(.374,A-.030),mx(.388,A-.036),mx(.392,A-.0365),mx(.396,A-.037)]      # sill: a round edge under the door's shut line (three rows)
            arc=lambda a,b,c,n: [tuple(a[i]*(1-t)**2+2*b[i]*t*(1-t)+c[i]*t*t for i in (0,1)) for t in [k/n/s.ARC for k in range(n*s.ARC+1)]]
            a=mx(.396,A-.037); r+=arc(lerp(a+(0,),(x2,y2,0),.35)[:2],(x2,y2),(D['x0'],D['yb']),3)
            r+=[(s.door(D,D['yb']+D['h']*t),D['yb']+D['h']*t) for t in s.HT]; L,T,E=D['L'],D['T'],D['E']; up=lambda t: (L[0]+(T[0]-L[0])*t+.012*t*(1-t),L[1]+(T[1]-L[1])*t)
            r+=arc((D['x1'],D['ya']),L,up(D['u']),3)+[up(.45)]; n=math.hypot(T[0]-L[0],T[1]-L[1]); k=min(.036,n*.45); r+=arc(up(1-k/n),T,lerp(T+(0,),E+(0,),.55)[:2],4)+[E]
            s.SC[z]=r
        return r
    def ar(s,z): return s.AR+(s.P.get('arO',0) if abs(z)>s.wz else 0)      # half width of the arch; arO: wider on the bumper side, where endshape pulls the corner in towards the tyre
    def fla(s,z,y):
        """how far the sheet metal stands out round a wheel: it runs out into a flat lip with a crisp edge"""
        for ac in (s.wz,-s.wz):
            a=abs(z-ac); R=s.ar(z)
            if a>=R+s.AD: continue
            d=max(0,(math.hypot(a/R,max(0,y-s.AC)/s.AH)-1)*R)
            if d>=s.AD: return 0
            v=(s.P.get('arc',.032)+s.P.get('arcE',0)*ramp(.05,s.AR,(z-ac)*(1 if ac>0 else -1)))*(1-.22*max(0,1-d/s.AM) if d<s.AM else ((s.AD-d)/(s.AD-s.AM))**2.5); D=s.dims(z); return v*(1-ramp(D['L'][1],D['T'][1]+.005,y))
        return 0
    def X(s,z,y):
        D=s.dims(z); r=s.sec(z); return (s.door(D,y) if D['yb']<=y<=D['ya'] else along(r,y,1) if y<=r[-1][1] else r[-1][0]*max(0,1-(y-r[-1][1])/.012))+s.fla(z,y)
    def xc(s,z):
        """the crease of the bonnet: converges towards the grille"""
        a,b=s.P.get('bon',(.57,.42,.018))[:2]; return a+(b-a)*clamp((z-s.zW)/(s.zF-s.zW),0,1)
    def bul(s,z,x):
        """the bonnet's raised middle between its two creases"""
        f=s.P.get('bonF',(.05,.50))      # where it runs out behind the front face
        h=s.P.get('bon',(.57,.42,.018))[2]*ramp(s.zW-.02,s.zW+.35,z)*ramp(s.zF-f[0],s.zF-f[1],z)
        if h<=0: return 0
        c=s.xc(z); return h*(clamp((c+.060-x)/.060,0,1) if x>=c else 1+.25*(1-(x/c)**2))
    def top(s,z,x): return (x,s.Y(z,x),z)
    def Y(s,z,x):
        x=abs(x); D=s.dims(z); E=D['E']
        if x>=E[0]: r=s.sec(z); return along(r[s.NS+3:],x,0)
        o=.8*D['A']; y=D['H']+.002+s.P.get('crown',.014)*(1-(x/E[0])**2)      # the plain bonnet / deck
        if x>o: t=(x-o)/(E[0]-o); y+=(E[1]-y)*t*t*(3-2*t)
        return y+s.bul(z,x)
    def lo(s,z):
        for ac in (s.wz,-s.wz):
            y=archlo(z,ac,s.AC,s.ar(z),s.AH)
            if y is not None: return y
        return s.sill
    def RL(s,z): return s.RLf(z)
    def foot(s,z):
        # greenhouse foot: just inboard of the shoulder chamfer, further inboard at the C-pillar
        P=s.P; xb=s.A(z)-P.get('gin',.125)-P.get('ginR',.05)*ramp(s.zB+.15,s.zC+.1,z); return xb,s.Y(z,xb)-.008
    TE,TR=.155*PI,.200*PI
    def gh(s,z,th,off=0):
        """glasshouse section: side glass leaning in, a rounded roof rail, a gently crowned roof; the rail runs from the foot's width up to the roof's"""
        wf,hb=s.foot(z); h=max(0,s.RL(z)-hb); q=clamp(h/max(.05,s.hm-hb),0,1); cr=s.P.get('rcrown',.018)*q
        wr=wf+(s.wt-s.P.get('tapR',.05)*ramp(s.zB+.2,s.zC,z)-wf)*q; c=.052*q
        if th<=s.TE: t=th/s.TE; return (wf+(wr-wf)*t+off,hb+(h-c)*t+off*.35*t,z)
        if th<=s.TR: t=(th-s.TE)/(s.TR-s.TE); m=wr+(wr-wf)/max(.05,h-c)*c*.8; b=2*t*(1-t); return (wr*(1-t)**2+m*b+(wr-c*1.15)*t*t+off*(1-t*.6),hb+h-c*(1-t)**2-.004*q*(b+t*t)+off*(.35+.65*t),z)      # rail: an arc
        u=1-(th-s.TR)/(PI/2-s.TR); u=0 if u<1e-4 else u; return ((wr-c*1.15+off*.4)*u,hb+h-.004*q+cr*(1-u*u)+off,z)
    # ---- surface projections for details ----
    def inside(s,x,y,z): return s.lo(z)-.005<=y and x<=s.X(z,y) and y<=s.Y(z,x)
    def front(s,x,y):
        if s.inside(x,y,s.zF): z=s.zF
        else:
            a,b=s.zF-.9,s.zF
            for _ in range(36):
                m=(a+b)/2
                if s.inside(x,y,m): a=m
                else: b=m
            z=a
        return (x,y,z)
    def rear(s,x,y):
        if s.inside(x,y,s.zR): z=s.zR
        else:
            a,b=s.zR+.9,s.zR
            for _ in range(36):
                m=(a+b)/2
                if s.inside(x,y,m): a=m
                else: b=m
            z=a
        return (x,y,z)
    def side(s,z,y): return (s.X(z,y),y,z)
    def nrm(s,F,a,b,out):
        e=.004; p=F(a,b); da=sub(F(a+e,b),F(a-e,b)); db=sub(F(a,b+e),F(a,b-e)); n=norm(cross(da,db))
        if dot(n,out)<0: n=(-n[0],-n[1],-n[2])
        return n
def proj(c,F,out):
    """surface map (a,b)->(point,normal) for a projection F of car c; out = rough outward direction"""
    def P(a,b,off=0):
        p=F(a,b); n=c.nrm(F,a,b,out); return add(p,n,off)
    P.N=lambda a,b: c.nrm(F,a,b,out); P.F=F; return P
# ---- detail builders (all in projection parameters (a,b): front/rear (x,y), side (z,y), top (z,x)) ----
def dens(P,o,close=True,lim=.0012,n=3):
    """outline with extra points wherever the surface under it is curved, so a part laid on it never sinks in"""
    r=[]
    def go(a,b,k):
        m=((a[0]+b[0])/2,(a[1]+b[1])/2); pm=P(*m); q=lerp(P(*a),P(*b),.5); d=sub(pm,q)
        if k and dot(d,d)>lim*lim: go(a,m,k-1); r.append(m); go(m,b,k-1)
    for i in range(len(o) if close else len(o)-1): r.append(o[i]); go(o[i],o[(i+1)%len(o)],n)
    return r if close else r+[o[-1]]
def rpatch(M,P,ctr,outline,off,nr=5,r0=0,r1=1,flip=False):
    """radial patch: rings from the centre out to the outline (star-shaped), lifted off the surface by off"""
    outline=dens(P,outline); rows=[]
    for k in range(nr+1):
        r=r0+(r1-r0)*k/nr
        rows.append([P(ctr[0]+(q[0]-ctr[0])*r,ctr[1]+(q[1]-ctr[1])*r,off) for q in outline+[outline[0]]])
    M.grid(rows,flip=flip)
    return rows
def wall(M,P,ctr,outline,o0,o1,r=1,flip=False):
    outline=dens(P,outline); n=len(outline); O=[outline[i%n] for i in range(n+1)]
    keep=[not (O[i][0]<.001 and O[i+1][0]<.001) for i in range(n)]   # no wall along the centre line (a fin on the mirror plane)
    if all(keep): runs=[list(range(n+1))]
    else:
        s=keep.index(False); runs=[]; cur=None
        for d in range(1,n+1):
            i=(s+d)%n
            if keep[i]:
                if cur is None: cur=[i]
                cur.append(i+1)
            elif cur: runs.append(cur); cur=None
        if cur: runs.append(cur)
    for run in runs:
        rows=[[P(ctr[0]+(O[i][0]-ctr[0])*r,ctr[1]+(O[i][1]-ctr[1])*r,o) for i in run] for o in (o0,o1)]
        M.grid(rows,flip=flip)
def ribbon(M,P,pts,w,off,flip=False):
    """flat band along a parameter polyline, w = half-width in parameter units"""
    pts=dens(P,pts,False); L=[];R=[]
    for i,p in enumerate(pts):
        a=pts[max(0,i-1)]; b=pts[min(len(pts)-1,i+1)]; t=(b[0]-a[0],b[1]-a[1]); l=math.hypot(*t) or 1; nx,ny=-t[1]/l,t[0]/l
        L.append(P(p[0]+nx*w,p[1]+ny*w,off)); R.append(P(p[0]-nx*w,p[1]-ny*w,off))
    M.grid([L,R],flip=flip)
def bar(M,P,a0,b0,a1,b1,w,d,off=0):
    """thin bar standing on the surface from (a0,b0) to (a1,b1), w wide (across, parameter units), d proud; follows the surface where it is curved"""
    q=dens(P,[(a0,b0),(a1,b1)],False,.002)
    if len(q)>2: return bars(M,P,q,w,d,off)
    p0=P(a0,b0,off); p1=P(a1,b1,off); n=P.N((a0+a1)/2,(b0+b1)/2); ax=sub(p1,p0); L=math.sqrt(dot(ax,ax)) or 1; u=(ax[0]/L,ax[1]/L,ax[2]/L)
    v=norm(cross(n,u)); c=add(lerp(p0,p1,.5),n,d/2)
    M.box(c,(u[0]*L/2,u[1]*L/2,u[2]*L/2),(v[0]*w/2,v[1]*w/2,v[2]*w/2),(n[0]*d/2,n[1]*d/2,n[2]*d/2))
def bars(M,P,q,w,d,off):
    """a bar along several points: one closed box section swept over the surface"""
    R=[]
    for i,p in enumerate(q):
        a=q[max(0,i-1)]; b=q[min(len(q)-1,i+1)]; c=P(p[0],p[1],off); n=P.N(*p); u=norm(sub(P(b[0],b[1],off),P(a[0],a[1],off))); v=norm(cross(n,u))
        R.append([add(add(c,v,x*w/2),n,h*d) for x,h in ((-1,0),(-1,1),(1,1),(1,0))])
    for A,B in zip(R,R[1:]):
        for i in range(4): j=(i+1)%4; M.f([A[i],B[i],B[j],A[j]])
    M.f(R[0]); M.f(R[-1][::-1])
def circle(c,r,n=20,ry=None,a0=0,a1=2*PI):
    ry=ry or r; return [(c[0]+r*math.cos(a0+(a1-a0)*i/n),c[1]+ry*math.sin(a0+(a1-a0)*i/n)) for i in range(n)]
def roundpoly(pts,rad=.02,seg=3):
    """rounded corners for a polygon outline"""
    out=[]; n=len(pts)
    for i in range(n):
        p=pts[i]; a=pts[i-1]; b=pts[(i+1)%n]
        if p[0]<.001: out.append(p); continue      # on the centre line: nothing to clip, the other half follows
        da=(a[0]-p[0],a[1]-p[1]); db=(b[0]-p[0],b[1]-p[1]); la=math.hypot(*da) or 1; lb=math.hypot(*db) or 1
        r=min(rad,la*.45,lb*.45); pa=(p[0]+da[0]/la*r,p[1]+da[1]/la*r); pb=(p[0]+db[0]/lb*r,p[1]+db[1]/lb*r)
        for k in range(seg+1):
            t=k/seg; q0=(pa[0]+(p[0]-pa[0])*t,pa[1]+(p[1]-pa[1])*t); q1=(p[0]+(pb[0]-p[0])*t,p[1]+(pb[1]-p[1])*t)
            out.append((q0[0]+(q1[0]-q0[0])*t,q0[1]+(q1[1]-q0[1])*t))
    return out
def inpoly(pt,poly):
    x,y=pt; c=False
    for i in range(len(poly)):
        a=poly[i]; b=poly[i-1]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: c=not c
    return c
def span(poly,x=None,y=None):
    """intersections of a vertical (x=) or horizontal (y=) line with the polygon -> (lo,hi)"""
    hits=[]
    for i in range(len(poly)):
        a=poly[i]; b=poly[i-1]
        if x is not None and (a[0]-x)*(b[0]-x)<0: t=(x-a[0])/(b[0]-a[0]); hits.append(a[1]+(b[1]-a[1])*t)
        if y is not None and (a[1]-y)*(b[1]-y)<0: t=(y-a[1])/(b[1]-a[1]); hits.append(a[0]+(b[0]-a[0])*t)
    return (min(hits),max(hits)) if len(hits)>=2 else None
def lamp(E,name,outline,elems,lens='lens',house='piano',deep=.036,m=None,split=None,glass=None):
    """lamp unit set into the body: a dark pocket with a rolled edge, lights standing on its floor, a lens level with the skin that goes round the corner with it (m: stretches the layout);
    split: the shut line of the lid runs through it; glass: the lens only begins here, at a bar. Returns the hole for the skin"""
    part=E.part; mm=m or (lambda a:a); o=outl([(mm(a),b) for a,b in outl(outline,.02)],.03); pocket(E,name,o,deep,.004,house,house,.006,.16); P=E.proj(deep,m); n0=len(PIECES)
    for e in elems:
        i=len(PIECES)
        if e[0]=='strip':   # light guide along a polyline
            _,pts,w=e[:3]; em=e[3] if len(e)>3 else 'drl'; fin(Mesh(name+'_s%d'%i,part+'|'+em,smooth=False),E,[(mm(p),r) for p,r in walk(pts,.04)],w*2,deep,deep-.014)
        elif e[0]=='cup':   # one light: a chrome reflector that narrows to a bright emitter
            _,o_,c,em=e[:4]; M=Mesh(name+'_c%d'%i,part+'|chrome',smooth=20); q=o_+[o_[0]]; M.grid([[P(c[0]+(p[0]-c[0])*k,c[1]+(p[1]-c[1])*k,h) for p in q] for k,h in ((1,0),(1,.022),(.66,.008))])
            M=Mesh(name+'_f%d'%i,part+'|'+em,smooth=False); rpatch(M,P,c,[(c[0]+(p[0]-c[0])*.66,c[1]+(p[1]-c[1])*.66) for p in o_],.008,nr=1)
        elif e[0]=='fill':    # a block of light
            _,o_,c,em=e[:4]; M=Mesh(name+'_f%d'%i,part+'|'+em,smooth=False); rpatch(M,P,c,o_,.014,nr=1); wall(M,P,c,o_,0,.014)
    if split: a=[q for q in (span(o,x=split) or ())]; fin(Mesh(name+'_sp',part+'|seal',smooth=False),E,[(split,a[0]),(split,(a[0]+a[1])/2),(split,a[1])],.007,.007,-.0004)
    for Q in PIECES[n0:]: Q.bent=True
    q=inset(o,.0045)
    if glass: a=span(o,x=glass); fin(Mesh(name+'_gb',part+'|'+house,smooth=False),E,[(glass,a[0]+.002),(glass,(a[0]+a[1])/2),(glass,a[1]-.002)],.008,deep,.001); PIECES[-1].bent=True; q=[(glass,a[0]+.0045)]+[p for p in q if p[0]>glass+.004]+[(glass,a[1]-.0045)]
    patch(E,name+'_l',part+'|'+lens,q,.0025,.06); return o
def grille(E,name,outline,kind,pitch=.05,frame='chrome',bars_='chrome',back='black',fw=.014,deep=.045):
    """grille set into the nose: a frame standing out of the skin, a dark well behind it, bars between"""
    part=E.part; o=outl(outline); q=inset(o,fw); n0=len(PIECES)
    bands(E,name+'fr',o,[(0,.004,-1,frame),(0,-.008,-1,frame),(.004,-.012,0,frame),(fw-.004,-.012,0,frame),(fw,-.008,1,frame),(fw,.008,1,frame),(fw,deep,1,back)]); patch(E,name+'bg',part+'|'+back,q,deep)
    M=Mesh(name+'_br',part+'|'+bars_,smooth=30); xs=[p[0] for p in q]; ys=[p[1] for p in q]
    if kind=='v':
        x=pitch/2
        while x<max(xs)-.01: sp=span(q,x=x); sp and fin(M,E,walk([(x,sp[0]-.003),(x,sp[1]+.003)],.07),.012,deep,.008); x+=pitch
    else:
        y=min(ys)+pitch/2
        while y<max(ys)-.005: sp=span(q,y=y); sp and fin(M,E,walk([(0,y),(max(sp)+.003,y)],.09),.011,deep,.008); y+=pitch
    for Q in PIECES[n0:]: Q.bent=True
    return o
def tube3(M,pts,r,seg=8): M.tube(pts,r,seg)
def mirror_pod(car,name,z0,col='paint'):
    """door mirror: a housing on a short foot at the front corner of the side window, the glass set into its rear face (car mode only, by the names _mir_*)"""
    P=car.P; z0=car.zA-.19*car.k; x0=car.A(z0)-.082; y0=car.Y(z0,x0); w,h=P.get('mir',(.215,.135)); xi=car.A(z0)-.048; yb=y0+.024; yc=yb+h/2; zc=z0-.012
    S=[(0,.66,.70),(.06,.84,.86),(.20,.97,.97),(.55,1,1),(.84,.95,.94),(.96,.82,.80),(1,.66,.62)]      # stations across: height, depth
    D=[(-1,-.42),(-.92,-.50),(0,-.52),(.92,-.50),(1,-.42),(.97,.05),(.72,.34),(.30,.48),(-.30,.48),(-.72,.34),(-.97,.05)]      # outline seen from the side (y,z): flat behind, round in front
    dp=.105; at=lambda u,y,z,kh,kd,f=1: (xi+w*u,yc+.5*h*kh*y*f+.010*u,zc-.026*u+dp*(z*kd if z>0 else z)*1.0)
    Mp=Mesh(name+'_pod','door|'+col,smooth=46); R=[[at(u,y,z,kh,kd) for y,z in D] for u,kh,kd in S]
    for A_,B_ in zip(R,R[1:]):
        for i in range(len(D)):
            if i in (1,2): continue                          # the rear face is open there: the glass
            j=(i+1)%len(D); Mp.f([A_[i],A_[j],B_[j],B_[i]])
    Mp.f(R[0][::-1]); Mp.f(R[-1])
    Mb=Mesh(name+'_base','door|black',smooth=40); q=[(y0-.014,.056,.062,.004),(y0+.008,.048,.052,.010),(yb+.002,.042,.044,.040),(yb+.030,.040,.040,.056)]; F=[]      # the foot: wide on the door, leaning out into the housing
    for y,lz,lz2,dx in q: F.append([(x0+dx+.034*cx,y,zc+(lz if cz>0 else lz2)*cz) for cx,cz in ((-1,-.7),(-.5,-1),(.5,-1),(1,-.7),(1,.5),(.4,1),(-.4,1),(-1,.5))])
    for A_,B_ in zip(F,F[1:]):
        for i in range(8): j=(i+1)%8; Mb.f([A_[i],A_[j],B_[j],B_[i]])
    rim=[[at(u,y,z,kh,kd) for (y,z),f in (((-.92,-.50),1),)] for u,kh,kd in S]
    Lo=[at(u,-.92,-.50,kh,kd) for u,kh,kd in S[1:-1]]; Hi=[at(u,.92,-.50,kh,kd) for u,kh,kd in S[1:-1]]; c_=lerp(Lo[2],Hi[2],.5)
    for a_,b_ in ((0,1),(5,6)):                              # the housing closes round the glass at both ends
        u0,u1=S[a_],S[b_]; Mp.f([at(u0[0],-.92,-.50,*u0[1:]),at(u1[0],-.92,-.50,*u1[1:]),at(u1[0],.92,-.50,*u1[1:]),at(u0[0],.92,-.50,*u0[1:])])
    ring=Lo+Hi[::-1]; I=[add(lerp(p,c_,.07),(0,0,1),.010) for p in ring]; n=len(ring)
    for i in range(n): j=(i+1)%n; Mb.f([ring[i],ring[j],I[j],I[i]])
    Mg=Mesh(name+'_gl','door|chrome',smooth=60); m=len(Lo); Mg.grid([I[:m],I[m:][::-1]])
def handle(car,name,z,y,part='door',mat='chrome',L=.20):
    """door handle: a grip standing off the door over a dark hollow, near the rear edge of its door, just under the shoulder line (the door is the one z lies in)"""
    z=(car.zM if z>car.zM else car.zD1)+.165*car.k; yy=lambda q: car.dims(q)['S']-.060; P=proj(car,lambda a,b: car.side(a,yy(a)+b),(1,0,0))
    M=Mesh(name+'r',part+'|black',smooth=False); rpatch(M,P,(z,0),circle((z-.005,-.002),L*.36,16,.030),.0022,nr=2)
    M=Mesh(name,part+'|paint',smooth=46); R=[]; h=.0125
    for u,o,k in ((-.5,-.004,.80),(-.49,.012,.92),(-.44,.024,1),(-.30,.030,1),(0,.032,1),(.30,.030,1),(.44,.024,1),(.49,.012,.92),(.5,-.004,.80)):
        t=.013; R.append([P(z+L*u,a*h*k,o+d) for a,d in ((-1,-t),(-1,-.005),(-.55,0),(.55,0),(1,-.005),(1,-t))])
    for A_,B_ in zip(R,R[1:]):
        for i in range(6): j=(i+1)%6; M.f([A_[i],A_[j],B_[j],B_[i]])
def flap(car,name):
    """fuel flap in the rear wing: a thin joint round a square lid"""
    z,y=car.P.get('flap',(-1.03,.812)); z*=car.k; h=.062; P=proj(car,car.side,(1,0,0)); o=[(a-9,b) for a,b in roundpoly([(z+9-h,y-h),(z+9+h,y-h),(z+9+h,y+h),(z+9-h,y+h)],.024)]; M=Mesh(name,'quarter|seal',smooth=False); q=dens(P,o+[o[0]],False)
    M.grid([[P(z+(a-z)*f,y+(b-y)*f,.0016) for a,b in q] for f in (1,1-.0065/h)])
def wiper(car,name):
    """wiper of one half of the windscreen, parked on its lower edge (car mode only, by its name)"""
    M=Mesh(name+'_mir_base','hood|seal',smooth=40); zA=car.zA
    def W(x,b,off=0):                                        # on the glass: x across, b = how far up from the cowl (along the car)
        z=zA-b; lo,hi=car.TR,PI/2
        for _ in range(30):
            m=(lo+hi)/2
            if car.gh(z,m)[0]>x: lo=m
            else: hi=m
        return car.gh(z,lo,off)
    W.N=lambda x,b: norm(cross(sub(W(x+.004,b),W(x-.004,b)),sub(W(x,b-.004),W(x,b+.004)))) if 1 else 0
    B=[(x,b) for x,b in ((.60,.052),(.48,.060),(.34,.070),(.20,.080),(.07,.088))]; bars(M,W,B,.010,.012,.000)
    c=(.56,car.Y(zA+.035,.56),zA+.035); M.lathe([(0,.022),(.014,.022),(.018,.014),(.019,-.006)],10,c,'y')
    a,b=(c[0],c[1]+.016,c[2]),W(.33,.072,.015); d=norm(sub(b,a)); n=norm(cross(d,(0,0,1))); n=n if n[1]>0 else (-n[0],-n[1],-n[2]); v=norm(cross(n,d)); q=[]
    for p,w in ((a,.011),(b,.006)): q.append([add(add(p,v,w*i),n,.005*j) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
    for i in range(4): j=(i+1)%4; M.f([q[0][i],q[0][j],q[1][j],q[1][i]])
    M.f(q[0][::-1]); M.f(q[1])
def build_body(c,windows,pillar='black',dlo=None,belt=None):
    """skin + greenhouse + floors + wells, labelled into the panels"""
    k=c.k; GW,GD=.004,.0035
    ZL=[(c.zN,'all'),(c.zT,'side'),(c.zD0,'side'),(c.zD1,'side'),(c.zM,'side'),(c.zW,'in'),(c.zC-.03,'in')]
    ex=[c.zF-q for q in (.003,.012,.024,.036,.07,.10,.14)]+[c.zR+q for q in (.003,.012,.024,.036,.06,.09,.13)]
    for ac in (c.wz,-c.wz): ex+=[ac+d*q for d in (1,-1) for R in [c.ar(ac+.1*d)] for q in [R*math.sin(k*PI/18) for k in range(1,9)]+[R+e for e in (0,c.AM,c.AM+.016,c.AM+.038,c.AM+.068,c.AM+.102)]]+[ac]
    for z0,_ in ZL: ex+=[z0-GW,z0,z0+GW]
    ex+=[c.zA,c.zC]
    ZS=columns(c.zR,c.zF,.075,ex)
    NB,NS,NV=c.NB,c.NS,len(c.sec(0)); FT=[.8035,.8,.7965]      # FT: the shut line of bonnet and boot lid
    def sec(z):
        """one column of the skin: the rows of the section; round a wheel they draw together between the arch and the shoulder line"""
        D=c.dims(z); lo=c.sill if any(abs(abs(z-ac)-c.ar(z))<1e-4 for ac in (c.wz,-c.wz)) else c.lo(z); yB=D['yb']; r=[]
        for ac in (c.wz,-c.wz):
            R=c.ar(z); m=R+c.AM; a=abs(z-ac)
            if a<m: yB=max(yB,c.AC+c.AH*m/R*math.sqrt(1-(a/m)**2))      # edge of the arch lip
        for j,(x,y) in enumerate(c.sec(z)):
            if j<NB: y=max(lo,min(y,yB-.004*(NB-j)))
            elif j<=NS: y=D['ya']-(D['ya']-y)*(D['ya']-yB)/D['h']
            r.append((c.X(z,y),y,z) if j<=NS or y>D['ya'] and j<NV-7 else (x+(c.fla(z,y) if j<NV-1 else 0),y,z))
        A=D['A']; xc=c.xc(z); e=.8*A
        for x in [A*f for f in FT]+[lerp((e,0,0),(xc+.06,0,0),.5)[0],xc+.066,xc+.050,xc+.010,xc+.002,xc-.012,xc*.62,xc*.3,0]: r.append((x,c.Y(z,x),z))
        return r
    # a groove needs three columns close together; in the rows it does not cross, the outer two go half way to their neighbours (else the shading would jump there)
    JF=NV+1; zc={z0:kd for z0,kd in ZL if kd!='all'}; SP={}
    for i,z in enumerate(ZS):
        for z0,kd in zc.items():
            if abs(abs(z-z0)-GW)<1e-4: SP[i]=(kd,(z0+ZS[i+(1 if z>z0 else -1)])/2)
    CC={}; cs=lambda z: CC.get(z) or CC.setdefault(z,sec(z))
    rows=[[cs(SP[i][1] if i in SP and (j<NV if SP[i][0]=='in' else j>=JF) else z)[j] for i,z in enumerate(ZS)] for j in range(len(cs(ZS[0])))]
    NR=len(rows); NZ=len(ZS); SL=4      # JF: shut line of bonnet / boot lid, SL: shut line between door and sill
    def hole(j,i):
        if j<NV: return False
        q=[rows[j][i],rows[j][i+1],rows[j+1][i],rows[j+1][i+1]]; z=(q[0][2]+q[1][2])/2
        if not (c.zC<z<c.zA): return False
        wb=c.foot(z)[0]-.025
        return all(abs(p[0])<wb for p in q)
    def gline(z,j):
        for z0,kd in ZL:
            if abs(z-z0)<1e-4:
                if kd=='all': return True
                if kd=='side': return (j>SL or z0==c.zT) and j<=JF-1
                if kd=='in': return j>=JF
        return False
    sill_rng=lambda z: c.zD1<=z<=c.wz-c.AR-c.AM
    hood_rng=lambda z: c.zW<=z<=c.zN
    trunk_rng=lambda z: z<=c.zC-.03
    mv=[]
    for i,z in enumerate(ZS):
        for j in range(NR):
            if gline(z,j) or (j==JF and (hood_rng(z) or trunk_rng(z) and i)) or (j==SL and sill_rng(z)): mv.append((j,i))
    def gn(j,i):
        a=rows[max(0,j-1)][i]; b=rows[min(NR-1,j+1)][i]; cc=rows[j][max(0,i-1)]; d=rows[j][min(NZ-1,i+1)]
        n=norm(cross(sub(b,a),sub(d,cc))); p=rows[j][i]
        return n if dot(n,(p[0],p[1]-.55,0))>0 else (-n[0],-n[1],-n[2])
    NN={q:gn(*q) for q in mv}
    for (j,i) in mv: rows[j][i]=add(rows[j][i],NN[(j,i)],-GD)
    def part_of(j,z,x):
        top=j>=NV and abs(x)<c.A(z)*.8
        if z>c.zN: return 'nose'
        if z<c.zT: return 'tail'
        if top and z>=c.zA: return 'hood'
        if top and z<=c.zC: return 'trunk'
        if z>=c.zD0: return 'fender'
        if z>=c.zD1: return 'door'
        return 'quarter'
    def lab(j,i,cn):
        if hole(j,i): return None
        z=cn[2]; pt=part_of(j,z,cn[0])
        for z0,kd in ZL:
            if z0-GW-1e-4<=z<=z0+GW+1e-4 and ((kd=='all') or (kd=='side' and (j>=SL or z0==c.zT) and j<=JF-2) or (kd=='in' and j>=JF-1)):
                return pt+'|seal'
        if JF-1<=j<=JF and (hood_rng(z) or trunk_rng(z)): return pt+'|seal'
        if SL-1<=j<=SL and sill_rng(z): return pt+'|seal'
        if j>JF and c.zA-.02<z<c.zW: return pt+'|well'      # cowl
        return pt+'|paint'
    # the panel a groove cell belongs to: split exactly on the groove centre
    g=Grid(c.key+'skin',rows,flip=True)
    def lab2(j,i,cn):
        l=lab(j,i,cn)
        if l and l.endswith('|seal'):
            z=cn[2]
            for z0,_ in ZL:
                if abs(z-z0)<GW+1e-4: return part_of(j,z0+(GW/2 if z>z0 else -GW/2),cn[0])+'|seal'
        return l
    g.crease=32; g.label(lab2)
    # caps
    for z,pt in ((c.zF,'nose'),(c.zR,'tail')):
        # end face as a real surface (rows = the section's own heights, so it meets the skin exactly); endshape() later
        # bends it into a sculpted bumper face
        s=sec(z); xl=[0,.12,.24,.36,c.W*c.FX,.55,.66,.76,.9]; g_=Grid(c.key+'cap_'+pt,[[(min(u,q[0]) if u<.9 else q[0],q[1],z) for u in xl] for q in s],flip=z<0)
        g_.crease=32; g_.label(lambda j,i,cn,pt=pt: pt+'|paint')
    # arch lips and wells
    for ac,pt in ((c.wz,'fender'),(-c.wz,'quarter')):
        arch_edge(c,pt,ac,[z for z in ZS if abs(z-ac)<=c.ar(z)+1e-4])
    # floors (under tray)
    for z0,z1,pt in ((c.zD0,c.zF-.15,'floorF'),(c.zD1,c.zD0,'floorM'),(c.zR+.15,c.zD1,'floorR')):
        M=Mesh(c.key+pt,pt+'|well',smooth=False); x1=c.A(0)-.16
        M.f([(0,.29,z0),(0,.29,z1),(x1,.29,z1),(x1,.29,z0)])
    # ---- greenhouse ----
    WIN=windows
    DC=(.2035*PI,.2070*PI,.2110*PI,.2145*PI); TW=[w for w in WIN if w[3]>.16*PI]; DZ=(min(w[1] for w in TW)-1e-4,max(w[0] for w in TW)+1e-4)      # drip channels: along the roof from glass to glass
    SW=[w for w in WIN if w[3]<=.16*PI]; SZ=(min(w[0] for w in SW),max(w[1] for w in SW))      # side windows: everything between them is gloss black
    TH=sorted(set([round(v,6) for v in (0,.05*PI,.10*PI,.155*PI,.166*PI,.1775*PI,.189*PI,.200*PI,.25*PI,.32*PI,.41*PI,.5*PI)+DC]+[round(v,6) for w in WIN for v in w[2:4]]))
    GZ=zs(c.zC,c.zA,.07,[v for w in WIN for v in w[:2]]+[c.zB,c.zB-.0001]+[q[0]+d for q in c.roof for d in (-.12,0,.12)])
    thE=.155*PI
    def inwin(j,i):
        t=(TH[j]+TH[j+1])/2; z=(GZ[i]+GZ[i+1])/2
        return any(w[0]<z<w[1] and w[2]<t<w[3] for w in WIN)
    def gpart(z,t):
        if z<c.zB: return 'rearWin'
        return 'window' if t<thE-1e-6 else 'cabin'
    P0=[[c.gh(z,t,-.007 if DC[0]+1e-5<t<DC[3]-1e-5 and DZ[0]<z<DZ[1] else 0) for z in GZ] for t in TH]; P1=[[c.gh(z,t,-.022) for z in GZ] for t in TH]
    def glab(j,i,cn):
        if inwin(j,i): return None
        t=(TH[j]+TH[j+1])/2; z=(GZ[i]+GZ[i+1])/2; pt=gpart(z,t)
        if t<thE and SZ[0]<z<SZ[1]: return pt+'|black'
        if DC[0]<t<DC[3] and DZ[0]<z<DZ[1]: return pt+'|seal'
        return pt+'|paint'
    g_=Grid(c.key+'gh',P0,flip=True); g_.crease=32; g_.label(glab)
    gl_=Grid(c.key+'liner',P1,flip=False); gl_.ref=(c.key+'gh',-.022); gl_.label(lambda j,i,cn: None if inwin(j,i) else gpart((GZ[i]+GZ[i+1])/2,(TH[j]+TH[j+1])/2)+'|cab')
    NJ,NI=len(TH)-1,len(GZ)-1; seals={}
    for j in range(NJ):
        for i in range(NI):
            if not inwin(j,i): continue
            for dj,di,e in ((-1,0,((j,i),(j,i+1))),(1,0,((j+1,i),(j+1,i+1))),(0,-1,((j,i),(j+1,i))),(0,1,((j,i+1),(j+1,i+1)))):
                jj,ii=j+dj,i+di
                if 0<=jj<NJ and 0<=ii<NI and not inwin(jj,ii):
                    (a_,b_)=e; pt=gpart((GZ[a_[1]]+GZ[b_[1]])/2,(TH[a_[0]]+TH[b_[0]])/2)
                    M=seals.get(pt) or seals.setdefault(pt,Mesh(c.key+'seal_'+pt,pt+'|seal',smooth=40))
                    M.f([P0[a_[0]][a_[1]],P0[b_[0]][b_[1]],P1[b_[0]][b_[1]],P1[a_[0]][a_[1]]])
    for q,w in enumerate(WIN):   # glass with rounded corners inside a black frit band
        pt=gpart((w[0]+w[1])/2,(w[2]+min(w[3],PI/2))/2)
        round_glass(c.key+'glass%d'%q,c.gh,w,pt+'|glass',pt+'|piano',r=.03 if w[2]<.1 else .05,off=-.004)
    # trim round the side windows: one strip that runs all the way round them (split where the rear window panel begins), standing a little proud
    def Pg(z,t,off=0): return c.gh(z,t,off)
    Pg.N=lambda z,t: norm(sub(c.gh(z,t,.01),c.gh(z,t,0)))
    za,zb=SZ[0]-.004,SZ[1]+.004; t0,t1=.006*PI,.1525*PI; r=.035; rt=lambda z: r/max(.05,c.RL(z)-c.foot(z)[1])*t1
    for lo_,hi_,pt in ((c.zB,zb,'window'),(za,c.zB,'rearWin')):
        if hi_-lo_<.1: continue
        M=Mesh(c.key+'dlo_'+pt,pt+'|'+(dlo or 'piano'),smooth=40); e,zc_=(hi_,lo_) if pt=='window' else (lo_,hi_); g_=-1 if pt=='window' else 1; n=max(3,int((hi_-lo_)/.07)); q=min(rt(e+g_*r),t1*.45)
        run=[(zc_+(e+g_*r-zc_)*k/n,t0) for k in range(n)]; cor=[(e+g_*r*(1-math.sin(a_)),t0+q*(1-math.cos(a_))) for a_ in (0,PI/6,PI/3,PI/2)]; cor2=[(e+g_*r*(1-math.cos(a_)),t1-q*(1-math.sin(a_))) for a_ in (0,PI/6,PI/3,PI/2)]
        bars(M,Pg,run+cor+cor2+[(zc_+(e+g_*r-zc_)*k/n,t1) for k in range(n-1,-1,-1)],.016,.007,-.001)
    flap(c,c.key+'flap'); wiper(c,c.key+'wip')
    return dict(ZS=ZS,thE=thE)
LIPY=(.345,.39,.43,.47)      # heights of the points on the upright part of the arch edge at the bumper: lip and bumper share them, both are bent there
def lipz(c,ac,Z,y): z=Z[-1] if ac>0 else Z[0]; return ac+(z-ac)*math.sqrt(1-(max(0,y-c.AC)/c.AH)**2),y
def arch_edge(c,pt,ac,Z):
    """the sheet metal of the wing turns in round the wheel (starts exactly on the edge of the skin), and the dark well behind it. Z: the skin's columns in the arch"""
    AC=c.AC; ins=lambda d,z,y: ((z-ac)*(c.ar(z)+d)/c.ar(z),AC+(y-AC)*(c.ar(z)+d)/c.ar(z) if y>AC else y)
    P=[(Z[0],c.sill)]+[(z,c.lo(z)) for z in Z[1:-1]]+[(Z[-1],c.sill)]; R=[]; up=[lipz(c,ac,Z,y) for y in LIPY]; P=P[:-1]+up[::-1]+P[-1:] if ac>0 else P[:1]+up+P[1:]
    for z,y in P:
        x=c.X(z,y); r=[(x,y,z)]
        for d,h in ((-.0025,-.004),(-.0025,-.050)): q=ins(d,z,y); r.append((x+h,q[1],ac+q[0]))
        R.append(r)
    L=Mesh(c.key+'lip_'+pt,pt+'|paint',smooth=48); L.grid([list(q) for q in zip(*R)],flip=True)
    W=Mesh(c.key+'well_'+pt,pt+'|well',smooth=True); wp=[ins(-.007,z,y) for z,y in P]; WX=c.A(ac); xo=[r[0][0]-.04 for r in R]
    W.grid([[(x,y,ac+z) for x,(z,y) in zip(xo,wp)],[(WX-.42,y,ac+z) for z,y in wp]]); W.f([(WX-.42,y,ac+z) for z,y in wp])
def rocker(c,mat='black'):
    # dark lower edge of the sill between the arches, standing out a little (split on the door shut lines)
    for z0,z1,pt in ((c.zD0+.002,c.wz-c.AR-.03,'fender'),(c.zD1+.002,c.zD0-.002,'door'),(-c.wz+c.AR+.03,c.zD1-.002,'quarter')):
        if z1<=z0: continue
        M=Mesh(c.key+'rock_'+pt,pt+'|'+mat,smooth=20); Z=zs(z0,z1,.12)
        prof=((.290,-.03),(.290,.010),(.296,.016),(.330,.014),(.338,.000)); rows=[[(c.X(z,max(y,.3))+d,y,z) for z in Z] for y,d in prof]; M.grid(rows,flip=True)
        for z in (z0,z1): M.f([(c.X(z,max(y,.3))+d,y,z) for y,d in prof])
def endbend(c):
    """how the ends of the car are bent: the last LZ of it is drawn back with the height (lean) and bowed in plan, more and more towards the corner.
    pf / pr: how far the corner lies behind the middle; cf / cr: tuck of the chin; lf: rake of the face above the bumper. Takes an array of points"""
    P=c.P; LZ=P.get('LZ',.6); ep=P.get('ep',2); W=c.W; top=c.Y(c.zR,0); q=lambda *a: soft([(0,a[0][1]-(a[1][1]-a[0][1])*a[0][0]/(a[1][0]-a[0][0]))]+list(a),.05); yy=np.linspace(.2,1.6,1400); tb=lambda f: np.array([f(v) for v in yy])
    lf=P.get('lf',1); F=tb(q((.30,.12*P.get('cf',.38)),(.42,0),(.60,0),(.68,.022*lf),(.78,.062*lf),(.90,.128*lf),(1.3,.36*lf)))
    k=lambda t: .60+(top-.60)*t; B=tb(q((.30,.12*P.get('cr',.75)),(.42,0),(.60,0),(k(.24),.020),(k(.50),.040),(k(.72),.046),(k(.88),.036),(k(1),.026),(1.6,.026)))      # the boot lid: hollow under its lip
    def f(p):
        p=np.asarray(p,float); x,y,z=abs(p[...,0])/W,p[...,1],p[...,2]; t=np.clip((z-(c.zF-LZ))/LZ,0,None)**ep; r=np.clip((c.zR+LZ-z)/LZ,0,None)**ep; o=p.copy()
        o[...,2]=z-(P.get('pf',.17)*x**2.3+np.interp(y,yy,F))*t+(P.get('pr',.13)*x**2.3+np.interp(y,yy,B))*r; return o
    return f
def endshape(c):
    """bends every piece of the car (the ends themselves are made bent: gcar_bumper.py)"""
    f=endbend(c)
    for Q in PIECES:
        if not Q.key.startswith(c.key) or getattr(Q,'bent',0): continue
        if Q.kind=='grid': Q.rows=[[tuple(v) for v in r] for r in f(Q.rows).tolist()]
        elif Q.V: Q.V=[tuple(v) for v in f(Q.V).tolist()]
def bumper_lip(c,P,part,K,w,y0=.305,y1=.335,d=.035,mat='black'):
    """the underside of a bumper: a dark sheet from the lower edge of the cover in to the floor"""
    E=c.ends[part]; ue=E.uz(float(E.R[0,E.iR[0],2]),E.Y0)-.012; u=np.append(np.arange(0,ue-.02,.06),ue); a=E.P(u,np.full(len(u),E.Y0)); b=a.copy(); b[:,0]*=.94; b[:,1]=.292; b[:,2]=np.where(b[:,2]*E.sd>(abs(E.zE)-.16),(abs(E.zE)-.16)*E.sd,b[:,2])
    M=Mesh(K+'un',part+'|'+mat,smooth=False); M.grid([[tuple(q) for q in r.tolist()] for r in (a,b)],flip=part=='tail'); PIECES[-1].bent=True
