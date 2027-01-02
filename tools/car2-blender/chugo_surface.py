# Chugo's body surface, shared by chugo_body.py (skin) and ../car-blender/build_car.py (details that sit on it).
# The game has the same formulas in src/08c-chugo-car.js (ccA .. ccGh): change both together.
# Every section is a polygon with corners at the same rows all along the car, rounded with small arcs, so the surface runs smoothly and only soft-edged lines stay:
#   sill (tucked under) -> lower edge of the door -> its fullest place -> hollow -> shoulder line (crisp, kicks up over the rear wheel) -> shoulder -> deck edge -> bonnet / boot lid
# On top of that: wheel arches whose edge flares out of the flank (ccFl), crisp wing crests and a raised middle on the bonnet (ccY), a glasshouse
# that stands further in than the body at the rear (ccGw), so the haunches stand out beside it.
import math
def cplin(p,x):
    if x<=p[0][0]: return p[0][1]
    for a,b in zip(p,p[1:]):
        if x<=b[0]: return a[1]+(b[1]-a[1])*(x-a[0])/((b[0]-a[0]) or 1)
    return p[-1][1]
def crmp(a,b,x): t=(x-a)/(b-a); t=0 if t<0 else 1 if t>1 else t; return t*t*(3-2*t)
def csoft(p,r):
    """straight lines through the points with a parabolic blend of up to +-r at the corners (at most half a segment)"""
    K=[]
    for a,b,c in zip(p,p[1:],p[2:]): K.append((b[0],min(r,(b[0]-a[0])*.5,(c[0]-b[0])*.5),(c[1]-b[1])/(c[0]-b[0])-(b[1]-a[1])/(b[0]-a[0])))
    x0,y0=p[0]; m=(p[1][1]-y0)/(p[1][0]-x0); x1=p[-1][0]
    def f(x):
        x=min(x1,max(x0,x)); y=y0+m*(x-x0)
        for k,q,d in K:
            t=x-k
            if t>=q: y+=d*t
            elif t>-q: y+=d*(t+q)*(t+q)/(4*q)
        return y
    return f
def cfil(p,R,N):
    """polygon with rounded inner corners: cut R[i] along both edges, N[i] segments"""
    o=[p[0]]
    for i in range(1,len(p)-1):
        a,b,c=p[i-1],p[i],p[i+1]; la=math.hypot(a[0]-b[0],a[1]-b[1]); lb=math.hypot(c[0]-b[0],c[1]-b[1]); r=min(R[i-1],la*.48,lb*.48)
        u=[b[q]+(a[q]-b[q])/la*r for q in (0,1)]; v=[b[q]+(c[q]-b[q])/lb*r for q in (0,1)]
        for k in range(N[i-1]+1): t=k/N[i-1]; o.append(tuple(u[q]*(1-t)**2+2*b[q]*t*(1-t)+v[q]*t*t for q in (0,1)))
    return o+[p[-1]]
CC_A=[(-2.28,.930),(-2.06,.957),(-1.80,.983),(-1.16,.983),(-.88,.918),(-.56,.876),(-.20,.870),(.35,.873),(.70,.888),(1.00,.926),(1.20,.944),(1.72,.944),(2.08,.904),(2.24,.837),(2.30,.745)]
CC_H=[(-2.28,.985),(-2.20,.988),(-1.86,.978),(-1.20,.985),(-.72,.946),(.60,.946),(1.10,.950),(1.70,.942),(2.12,.876),(2.22,.858),(2.30,.795)]
CC_R=[(-1.80,.965),(-.98,1.270),(-.62,1.296),(-.10,1.286),(.06,1.258),(.66,.912)]          # roof line
CC_S=[(-2.28,.084),(-1.22,.082),(-.54,.138),(.42,.130),(1.05,.088),(1.66,.08),(2.00,.120),(2.30,.130)]    # how far the shoulder line lies below the top edge
CC_CR=[(.52,0),(.90,.016),(1.45,.026),(2.05,.010),(2.24,0)]                                   # height of the wing crests along the car
CC_DH=[(.60,0),(.76,.018),(1.00,.025),(1.62,.025),(2.06,.005),(2.20,0)]; CC_DB=[(.60,.315),(2.10,.235)]    # raised middle of the bonnet: height, half width
CC_GW=[(-1.80,.712),(-1.20,.762),(-.62,.789),(.10,.798),(.62,.800)]                            # half width of the glasshouse at its foot
CC_SILL=.30; CC_AC=.42-.426*.05; CC_AR=.47*.95; CC_AH=.424      # half width and height of the round wheel arch over the axle
CC_FD=(.125,.046); CC_FF=((1.45,.024,.015),(-1.45,.022,.016))    # flare of the arches: how wide it runs out (to the sides, upwards); axle, height at the sides and over the wheel
CC_YB=.695                                                     # shut line of the bumpers on the flank
CC_RF=(.030,.070,.120,.011,.030,.04); CC_NF=(3,4,12,4,3,2)      # rounding of the section's corners, segments of each arc
_A,_H,_R=csoft(CC_A,.22),csoft(CC_H,.25),csoft(CC_R,.24); _C=csoft(CC_CR,.2); _W=csoft([(.38,0),(.46,0),(.615,1),(.735,0),(.80,0)],.018)
_Sh=csoft(CC_S,.20); _DH=csoft(CC_DH,.10); _DB=csoft(CC_DB+[(2.40,.235)],.1); _DW=csoft([(-.5,1),(0,1),(.055,0),(.9,0)],.012); _GW=csoft(CC_GW,.25)
def crnd(z,r=.032): d=2.3-z; return r-math.sqrt(max(0,r*r-(r-d)**2)) if d<r else 0      # rolled edge round the front face
def ccA(z): return _A(z)-crnd(z)
def ccH(z): return _H(z)-crnd(z)
def ccRL(z): return _R(z)
def ccGw(z): return _GW(z)
def ccPts(z):
    A,H=ccA(z),ccH(z); w=1-crmp(.62,1.02,abs(z))
    return [(A-.082,.30),(A-.030,.368),(A-.015,.455),(A-.012-.036*w,.632),(A,H-_Sh(z)),(A-.05-.024*crmp(1.62,2.0,z),H-.040),(A-.145,H-.014),(A-.27,H)]
_S={}
def ccSc(z):
    """rounded section: polyline from the sill to the edge of the bonnet"""
    z=round(z,6); r=_S.get(z)
    if r is None: p=ccPts(z); r=_S[z]=cfil(p,CC_RF[:5]+(max(.002,min(.04,(p[6][0]-.806*ccA(z))*.9)),),CC_NF)
    return r
def ccFl(z,y):
    """how far the flank stands out round a wheel arch: most at the edge of the arch, running out into the surface"""
    for ac,fs,ft in CC_FF:
        d=abs(z-ac)
        if d>=CC_AR+CC_FD[0]: continue
        h=max(0,y-CC_AC); b=math.hypot(d/(CC_AR+CC_FD[0]),h/(CC_AH+CC_FD[1]))
        if b>=1: return 0
        a=math.hypot(d/CC_AR,h/CC_AH)
        f=0 if a<=1 else (1-1/a)/(1/b-1/a); s=(h/CC_AH/a)**2 if a>0 else 1
        return (fs+(ft-fs)*s)*(1-f)**2
    return 0
def ccX(z,y):
    r=ccSc(z); f=ccFl(z,y)
    if y<=r[0][1]: return r[0][0]+f
    for a,b in zip(r,r[1:]):
        if y<=b[1]: return a[0]+(b[0]-a[0])*(y-a[1])/((b[1]-a[1]) or 1)+f
    return r[-1][0]*max(0,1-(y-r[-1][1])/.012)
def ccY(z,x):
    r=ccSc(z); x=abs(x); m=max(range(len(r)),key=lambda i:r[i][0]); y=r[m][1]
    if x<=r[-1][0]: y=r[-1][1]
    else:
        for a,b in zip(r[m:],r[m+1:]):
            if b[0]<=x<=a[0]: y=a[1]+(b[1]-a[1])*(x-a[0])/((b[0]-a[0]) or 1); break
    if z>.52: return y+_C(z)*_W(x)+_DH(z)*_DW(x-_DB(z))
    return y+.012*crmp(-1.50,-1.90,z)*max(0,1-(x/.72)**2)      # the boot lid is crowned
def ccLo(z):
    for ac in (1.45,-1.45):
        d=abs(z-ac)
        if d<=CC_AR+1e-6: return CC_AC+CC_AH*math.sqrt(max(0,1-(d/CC_AR)**2))
    return CC_SILL
CC_TE,CC_TR=.155*math.pi,.200*math.pi
def ccGh(z,th,off=0):
    """glasshouse: side glass leaning in, a rounded roof rail, a gently crowned roof; it stands on the shoulder of the body"""
    wf=ccGw(z); hb=ccY(z,wf)-.010; h=max(0,ccRL(z)-hb); q=min(1,h/.36); wr=wf+(.60-.09*crmp(-.4,-1.2,z)-wf)*q; c=.05*q
    if th<=CC_TE: t=th/CC_TE; return (wf+(wr-wf)*t+off,hb+(h-c)*t+off*.35*t,z)
    if th<=CC_TR: t=(th-CC_TE)/(CC_TR-CC_TE); m=wr+(wr-wf)/max(.05,h-c)*c*.8; b=2*t*(1-t); return (wr*(1-t)**2+m*b+(wr-c*1.15)*t*t+off*(1-t*.6),hb+h-c*(1-t)**2-.004*q*(b+t*t)+off*(.35+.65*t),z)
    u=1-(th-CC_TR)/(math.pi/2-CC_TR); u=0 if u<1e-4 else u; return ((wr-c*1.15+off*.4)*u,hb+h-.004*q+.018*q*(1-u*u)+off,z)
# ---- rows of the skin: the same lines all along the car (only the Blender tools need them) ----
CC_ZT=-1.905        # here, just behind the rear wheel arch, the skin ends and the rear cover (../car-blender/build_car.py) begins
CC_GV=.0035          # half width of a pressed shut line
def ccRow(z):
    """points (x, y) of the section at z from the sill to the middle line, squeezed between wheel arch and shoulder line where the arch is cut out"""
    s=ccSc(z); lo=ccLo(z); N=CC_NF; i2=1+N[0]+1+N[1]+1; i4=i2+N[2]+1; YB=CC_YB; G=CC_GV; A=ccA(z)
    y=[p[1] for p in s[:i2]]; a,b=y[-1],YB-G; y+=[a+(b-a)*k/6 for k in range(1,6)]+[b]; nb=len(y)      # up to the bumpers' shut line
    a,b=YB+G,s[i4][1]; y+=[YB,a]+[a+(b-a)*k/7 for k in range(1,7)]
    if lo>CC_SILL:
        t,yS=max(lo,YB-G),s[i4][1]
        y=[lo+(v-CC_SILL)/(YB-G-CC_SILL)*(t-lo) if j<nb else t+(v-YB+G)/(yS-YB+G)*(yS-t) if lo>YB-G else v for j,v in enumerate(y)]
    R=[(ccX(z,v),v) for v in y]; i5=i4+N[3]+1; i6=i5+N[4]+1
    mid=lambda p,q,t=.5:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
    R+=s[i4:i5]+[mid(s[i5-1],s[i5])]+s[i5:i6]+[mid(s[i6-1],s[i6],.33),mid(s[i6-1],s[i6],.67)]+s[i6:-1]
    d=_DB(z); X=[.804*A,.8*A,.796*A]+[min(.7955*A,v) for v in (.735,.675,.633,.615,.597,.53,.46,d+.067,d+.055,d+.043,d+.012,d,d-.012,.12,0)]
    return R+[(x,ccY(z,x)) for x in X]
CC_NFL=1+CC_NF[0]+1+CC_NF[1]+1+6+2+6+CC_NF[3]+1+1+CC_NF[4]+1+2+CC_NF[5]+1     # rows of the flank; row CC_JF is the shut line of bonnet and boot lid, CC_JB that of the bumpers
CC_JF=CC_NFL+1; CC_JB=1+CC_NF[0]+1+CC_NF[1]+1+6
