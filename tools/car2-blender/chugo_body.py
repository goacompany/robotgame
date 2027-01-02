# Chugo's car body in Blender on the surface of chugo_surface.py: crisp body lines on smooth faces, pressed panel shut lines
# (V-grooves), round wheel arches whose flare is part of the flank, with a rolled edge and wells, and window openings with depth (rubber seal, glass inside it).
# The skin runs from the nose, where the front bumper lies over it, to CC_ZT behind the rear wheel arch; from there on ../car-blender/build_car.py
# makes the tail (boot lid, rear bumper), which starts on exactly the same points.
# Pieces: cb_* (region 'body') and cg_* (region 'gh'); the game cuts them into its transforming panels.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read()) if 'PIECES' not in dir() else None
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'chugo_surface.py')).read())
zF,zN=2.3,2.10; AR=CC_AR       # the bumper's cover begins at 2.095 (ZT in build_car.py); what is left of the skin under its edge is dark, as it is the bottom of the shut lines there
# ---------------- body skin ----------------
GW,GD=CC_GV,.004          # groove half-width and depth
ZL=[(.48,'side'),(-.52,'side'),(.66,'in'),(-1.82,'in')]   # vertical shut lines
ex=[2.07,2.0895,2.0952,zN]
ex+=[-1.722,CC_ZT+.005,CC_ZT+.02]               # close to the joint with the tail, so the light runs on over it
for ac in (1.45,-1.45): ex+=archcols(ac,AR)+[ac+s*AR*math.sin((2*k+1)*PI/36) for k in range(8) for s in (1,-1)]+[ac+s*(AR+CC_FD[0]*k) for k in (.08,.18,.30,.44,.60,.78,1) for s in (1,-1)]+[ac+s*AR*k for k in (.9945,.999) for s in (1,-1)]
for z0,_ in ZL: ex+=[z0-GW,z0,z0+GW]
ZS=[z for z in columns(CC_ZT,zN,.055,ex) if z<=zN]
cols=[[(x,y,z) for x,y in ccRow(z)] for z in ZS]; rows=[[c[j] for c in cols] for j in range(len(cols[0]))]
NR=len(rows); NZ=len(ZS); NV=CC_NFL; JF=CC_JF; JB=CC_JB
def hole(j,i):
    if j<NV: return False
    q=[rows[j][i],rows[j][i+1],rows[j+1][i],rows[j+1][i+1]]; z=(q[0][2]+q[1][2])/2
    if z<-1.722 or z>.6: return False
    return all(abs(p[0])<ccGw(z)-.022 for p in q)
def seam(z): return CC_YB-.006>ccLo(z) and (1.60<z or z<-1.60)       # where the bumpers' shut line runs, from the arch to the ends of the car
def zline(z):
    for z0,kind in ZL:
        if abs(z-z0)<1e-4: return kind
# groove: centre line pushed in along the surface normal
def gnorm(R,j,i):
    a=R[max(0,j-1)][i]; b=R[min(len(R)-1,j+1)][i]; c=R[j][max(0,i-1)]; d=R[j][min(len(R[0])-1,i+1)]
    n=norm(cross(sub(b,a),sub(d,c)))
    p=R[j][i]
    if dot(n,(p[0],p[1]-.55,0))<0: n=(-n[0],-n[1],-n[2])
    return n
moves={}
for i,z in enumerate(ZS):
    k=zline(z)
    if k:
        for j in range(NR):
            if (k=='side' and j<=JF-1) or (k=='in' and j>=JF):
                if not (j>=NV and hole(min(j,NR-2),min(i,NZ-2)) and hole(max(j-1,0),min(i,NZ-2))): moves[(j,i)]=1
    if .66<=z or z<=-1.82: moves[(JF,i)]=1
    if seam(z): moves[(JB,i)]=1
    if z>2.0952+1e-4:                                          # the end of the skin dips under the bumper's cover
        for j in range(NR): moves[(j,i)]=1
NRM={k:gnorm(rows,*k) for k in moves}
for (j,i),_ in moves.items():
    n=NRM[(j,i)]; rows[j][i]=add(rows[j][i],n,-GD)
body=Grid('cb_skin',rows,flip=True)
def covered(x,y,z):                                            # a point of the body that lies inside the greenhouse
    if not -1.78<z<.6: return False
    q=[ccGh(z,k*PI/80) for k in range(41)]; x=abs(x)
    return any(b[0]<=x<=a[0] and a[1]+(b[1]-a[1])*(a[0]-x)/max(a[0]-b[0],1e-9)>y+.006 for a,b in zip(q,q[1:]))
def lab(j,i,c):
    if hole(j,i): return None
    z=c[2]
    if z>2.0952: return 'body|trim'
    for z0,k in ZL:
        if z0-GW-1e-4<=z<=z0+GW+1e-4 and ((k=='side' and j<=JF-2) or (k=='in' and j>=JF)): return 'body|trim'
    if JF-1<=j<=JF and (z>=.66 or z<=-1.82): return 'body|trim'
    if JB-1<=j<=JB and seam(z): return 'body|trim'
    if j>=NV and all(covered(*rows[q][r]) for q in (j,j+1) for r in (i,i+1)): return 'body|trim'      # the edge that is left inside the windows: dark
    return 'body|paint'
body.crease=32; body.label(lab)
# wheel arches: the edge of the flared flank is rolled in towards the wheel (the band stays on the car-mode panel), and the well behind it has the same outline
def wheelarch(nm,ac):
    AH,AC=CC_AH,CC_AC; oc=[(-AR,CC_SILL+.004)]+[(-AR*math.cos(k*PI/36),AC+AH*math.sin(k*PI/36)) for k in range(37)]+[(AR,CC_SILL+.004)]
    def out(d,z,y): k=(AR+d)/AR; return (z*k,AC+(y-AC)*k if y>AC else y)
    L=Mesh('cb_lip_'+nm,'body|lip',smooth=48); R=[]
    for z,y in oc:
        x0=ccX(ac+z,max(y,ccLo(ac+z))) if abs(z)<AR else ccX(ac+z*1.0005,y); r=[]
        for d,h in ((.010,.0004),(.008,.0035),(.001,.0045),(-.004,.001),(-.006,-.006),(-.006,-.055)):
            q=out(d,z,y); r.append((x0+h-(d*.5 if d>.005 else 0)*(CC_FF[0][1]/CC_FD[0]*4),q[1],ac+q[0]))
        R.append(r)
    L.grid([list(q) for q in zip(*R)],flip=True)
    wp=[out(-.006,z,y) for z,y in oc]; W=Mesh('cb_well_'+nm,'body|well',smooth=True); WX=ccA(ac)
    W.grid([[(ccX(ac+z,min(y,.8))-.040,y,ac+z) for z,y in wp],[(WX-.42,y,ac+z) for z,y in wp]]); W.f([(WX-.42,y,ac+z) for z,y in wp])
for nm,ac in (('F',1.45),('R',-1.45)): wheelarch(nm,ac)
# ---------------- greenhouse ----------------
WIN=[(.12,.62,.155*PI,.5*PI),(-1.7,-1.02,.155*PI,.5*PI),(-.48,.48,.012*PI,.14*PI),(-1.34,-.56,.012*PI,.13*PI)]
TH=sorted(set([round(q*PI,6) for q in (0,.05,.10,.155,.166,.1775,.189,.200,.25,.32,.41,.5)]+[round(v,6) for w in WIN for v in w[2:]]))
GZ=zs(-1.8,.62,.05,[v for w in WIN for v in w[:2]]+[q[0]+d for q in CC_R for d in (-.12,0,.12)]+[-1.72,-1.735,-1.745,-1.755,-1.765,.585,.595,.603,.61])
def ledge(z,th):                                               # behind the rear window the skin runs down into the body along a straight line
    p=ccGh(z,th)
    if z>=-1.7: return p
    q=ccGh(-1.7,th); t=min(1,(-1.7-z)/.06); return (p[0],ccY(z,p[0])+(q[1]-ccY(-1.7,q[0]))*(1-t)-.012*t,z)
def ghrows(off): return [[ledge(z,th) if off==0 else ccGh(z,th,off) for z in GZ] for th in TH]
def inwin(j,i):
    t=(TH[j]+TH[j+1])/2; z=(GZ[i]+GZ[i+1])/2
    return any(w[0]<z<w[1] and w[2]<t<w[3] for w in WIN)
P0=ghrows(0); P1=ghrows(-.022)
gp=Grid('cg_skin',P0,flip=True); gp.crease=32; gp.label(lambda j,i,c: None if inwin(j,i) else 'gh|paint')
gl=Grid('cg_liner',P1,flip=False); gl.label(lambda j,i,c: None if inwin(j,i) else 'gh|cab')
seal=Mesh('cg_seal','gh|seal',smooth=40)
NJ,NI=len(TH)-1,len(GZ)-1
for j in range(NJ):
    for i in range(NI):
        if not inwin(j,i): continue
        for dj,di,e in ((-1,0,((j,i),(j,i+1))),(1,0,((j+1,i),(j+1,i+1))),(0,-1,((j,i),(j+1,i))),(0,1,((j,i+1),(j+1,i+1)))):
            jj,ii=j+dj,i+di
            if 0<=jj<NJ and 0<=ii<NI and not inwin(jj,ii):
                (a,b)=e; seal.f([P0[a[0]][a[1]],P0[b[0]][b[1]],P1[b[0]][b[1]],P1[a[0]][a[1]]])
for k,w in enumerate(WIN):
    zz=[z for z in GZ if w[0]-1e-6<=z<=w[1]+1e-6]; tt=[t for t in TH if w[2]-1e-6<=t<=w[3]+1e-6]
    round_glass('cg_glass%d'%k,ccGh,w,'gh|glass','gh|piano',r=.03 if w[2]<.1 else .05)   # rounded glass in a black frit band
