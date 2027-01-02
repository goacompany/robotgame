# the five mass-production cars (original designs): proportions, glass, lamps, grille, tail lamps, wheels
U=PI
def scaledwin(c,W):
    # side glass (t0<.1): with the boxy greenhouse section the glass must start right at the belt and run up to the roof rail
    bk=c.bk; out=[]
    for a,b,t0,t1 in W:
        if a<0 and t0>=.1: a-=bk; b-=bk*min(1,max(0,(-.6-b)/.6))   # rear glass follows the longer roof
        elif a<-.6 and t0<.1: a-=bk*.6                            # rear quarter glass runs further into the sail
        out.append((a*c.k,b*c.k,(.001 if t0<.1 else t0)*U,(.15 if t0<.1 else t1)*U))
    return out
STY={
 'g1':dict(name='large luxury sedan',k=1.1,zF=2.36,zR=-2.36,W=.99,yc=.78,n=4.8,rfA=.1,rrA=.09,rfH=.12,rrH=.08,flF=.02,flR=.03,
    H=[(-2.36,1.0),(-1.9,1.05),(-1.1,1.06),(.6,1.04),(1.6,1.01),(2.36,.98)],crown=.02,bon=(.52,.41,.028),bonF=(.20,.56),wing=.020,fF=.012,fR=.024,und=.42,
    ln=[(-2.36,.860),(-1.9,.905),(-1.45,.925),(-.6,.931),(.4,.930),(1.45,.922),(1.95,.880),(2.36,.800)],l2=(.0,.030),
    zA=.68,zC=-1.16,roof=[(.10,1.475),(-.42,1.50),(-.90,1.47)],bp=-.06,
    win=[(.08,.66,.165,.5),(-1.14,-.86,.165,.5),(-.01,.52,.018,.14),(-.58/1.1,-.11,.018,.14),(-.98,-.66,.025,.125)],pill=[(-.11,-.01)],
    dlo='gun',belt=None,handle='chrome',rocker='black',wheel=dict(kind='multi',n=20,rr=.32,w=.018,face='chrome',lip='chrome',cal='gun')),
 'g2':dict(name='kei hatchback',back=0,duck=0,k=.9,AR=.465,LZ=.5,ep=3,pf=.12,pr=.10,cf=.25,cr=.45,zF=2.15,zR=-2.12,W=.93,yc=.8,n=3.8,rfA=.2,rrA=.1,rfH=.3,rrH=.1,flF=.02,flR=.02,
    H=[(-2.12,1.12),(-1.7,1.14),(.4,1.12),(1.2,1.0),(2.15,.9)],crown=.02,bon=(.52,.41,.025),wing=.020,fF=.030,fR=.034,arc=.034,arcE=.024,arO=.024,und=.40,
    ln=[(-2.12,.930),(-1.7,.958),(-1.45,.965),(-.7,.955),(.2,.935),(.9,.920),(1.45,.912),(1.9,.830),(2.15,.760)],l2=(.01,.045),
    zA=.78,zC=-1.86,roof=[(.33,1.50),(-.35,1.545),(-1.40,1.52)],bp=-.1,
    win=[(.3,.76,.165,.5),(-1.84,-1.5,.165,.5),(-.05,.6,.018,.14),(-.58/.9,-.15,.018,.14),(-1.4,-.7,.02,.13)],pill=[(-.15,-.05)],
    dlo=None,belt=None,handle='black',rocker='black',wheel=dict(kind='dish',n=8,rr=.27,w=.055,face='alloy',lip='alloy',cal='gun')),
 'g3':dict(name='mid-size sports sedan',k=1.0,zF=2.38,zR=-2.38,W=.97,yc=.74,n=4.2,rfA=.16,rrA=.14,rfH=.2,rrH=.1,flF=.03,flR=.045,
    H=[(-2.38,.99),(-1.9,1.03),(-1.2,1.04),(.6,1.0),(1.6,.95),(2.38,.9)],crown=.015,bon=(.57,.42,.029),
    ln=[(-2.38,.835),(-1.9,.895),(-1.45,.925),(-.8,.897),(0,.872),(.7,.880),(1.45,.915),(1.95,.855),(2.38,.755)],
    zA=.66,zC=-1.5,roof=[(.04,1.40),(-.36,1.425),(-.80,1.385)],bp=-.04,
    win=[(.02,.64,.175,.5),(-1.48,-.72,.175,.5),(.01,.46,.018,.14),(-.58,-.09,.018,.14),(-1.25,-.66,.03,.12)],pill=[(-.09,.01)],
    dlo='piano',belt=None,handle='paint',rocker='black',wheel=dict(kind='twin',n=5,rr=.31,w=.022,face='gun',lip='alloy',cal='cal')),
 'g4':dict(name='compact sedan',k=.96,zF=2.38,zR=-2.36,W=.95,yc=.76,n=4.2,rfA=.15,rrA=.12,rfH=.18,rrH=.1,flF=.025,flR=.03,
    H=[(-2.36,1.0),(-1.6,1.04),(.6,1.02),(1.8,.96),(2.38,.9)],crown=.015,bon=(.55,.42,.028),arO=.012,fF=.022,
    ln=[(-2.36,.860),(-1.9,.912),(-1.45,.935),(-.8,.915),(0,.887),(.7,.884),(1.45,.912),(1.95,.845),(2.38,.745)],
    zA=.64,zC=-1.3,roof=[(.02,1.445),(-.40,1.47),(-.86,1.435)],bp=-.04,
    win=[(.0,.62,.165,.5),(-1.28,-.84,.165,.5),(.0,.5,.018,.14),(-.60,-.08,.018,.14),(-.90,-.70,.03,.12)],pill=[(-.08,.0)],
    dlo=None,belt=None,handle='paint',rocker='black',wheel=dict(kind='spoke',n=6,rr=.29,w=.03,face='alloy',lip='alloy',cal='gun')),
 'g5':dict(name='large grand sedan',k=1.05,zF=2.38,zR=-2.36,W=.99,yc=.75,n=4.4,rfA=.13,rrA=.12,rfH=.16,rrH=.1,flF=.03,flR=.04,
    H=[(-2.36,.98),(-1.8,1.03),(-.6,1.03),(.6,1.01),(1.8,.96),(2.38,.92)],crown=.015,bon=(.58,.42,.028),fR=.028,
    ln=[(-2.36,.840),(-1.9,.890),(-1.45,.918),(-.7,.907),(.1,.893),(.8,.896),(1.45,.915),(1.95,.868),(2.38,.775)],l2=(.0,.040),
    zA=.7,zC=-1.42,roof=[(.02,1.42),(-.42,1.445),(-.88,1.405)],bp=-.05,
    win=[(.0,.68,.165,.5),(-1.4,-.84,.165,.5),(.0,.54,.018,.14),(-.58/1.05,-.1,.018,.14),(-1.2,-.66,.025,.125)],pill=[(-.1,.0)],
    dlo='gun',belt=None,handle='chrome',rocker='black',wheel=dict(kind='turbine',n=10,rr=.32,w=.02,face='alloy',lip='chrome',cal='gun')),
}
# The faces are laid out on the flats between the body's folds: middle 0..OX, corner OX..FW(c); bumper .43..0.59, upper face .61 up.
def IX(c): return c.W*c.FX+.014
def OXc(c): return c.W*c.FX-.012
def FW(c): return c.W-.165
def pl(*q,r=.014): return roundpoly(list(q),r)
def mid(q): return (sum(p[0] for p in q)/len(q),sum(p[1] for p in q)/len(q))
def badge(P,part,K,y,r=.03,off=.02,mat='chrome'):
    # a small upright shield, flat with a folded middle
    M=Mesh(K+'bd',part+'|'+mat,smooth=15); o=[(0,y-r),(r*.55,y-r*.45),(r*.75,y+r*.55),(r*.4,y+r),(0,y+r*.8)]; M.f([P(q[0],q[1],off) for q in o]); wall(M,P,(0,y),o,0,off)
def px(x0,x1,y,h,n,em='light',g=.35):
    """a row of n light pixels"""
    d=(x1-x0)/n; return [('cup',[(x0+d*i,y-h),(x0+d*(i+1-g),y-h),(x0+d*(i+1-g),y+h),(x0+d*i,y+h)],(x0+d*(i+.5-g/2),y),em) for i in range(n)]
def pix(cx,cy,s,em='drl'): return ('cup' if em=='light' else 'fill',[(cx-s,cy-s),(cx+s,cy-s),(cx+s,cy+s),(cx-s,cy+s)],(cx,cy),em)
# ---- ends of the cars (gcar_bumper.py): corners in plan, how far they lie back (pf, pr), rake of the nose (lf), tuck of the chin (cf, cr) ----
ENDS={k:dict(chF=(.42,.050,.11,.180),chR=(.38,.045,.10,.170),pf=.19,pr=.17) for k in STY}; ENDS['g2'].update(pf=.13,pr=.12)
for k in STY: STY[k].update(ENDS[k])
def wrapm(x0,w,uw): return lambda a: a if a<x0 else x0+(a-x0)*(uw-x0)/(w-x0)      # stretches a lamp, drawn flat up to w, round the corner to uw
def line(*q,g=.004): return (list(q),g)
def cover(c,sd,*q):
    """relief of a bumper cover: profile over the height; on the way to the wheel arch it dies away into the wing"""
    f=prof(*q); u0=c.A((c.zF if sd>0 else -c.zR)*sd); m=[]
    def h(u,y):
        if not m: E=c.ends['nose' if sd>0 else 'tail']; uA=E.uz(E.zA,.5); b=uA-min(.06,.1*(uA-u0)); m.extend((min(u0+.06,b-.17),b))      # from the corner to just before the edge of the arch
        return f(y)*(1-smo((np.asarray(u)-m[0])/(m[1]-m[0])))
    return h
def under(E): return lambda y: E.uz(E.sd*(E.c.wz+E.ar*math.sqrt(1-(max(0,y-E.c.AC)/E.c.AH)**2)-.006),y)      # a line runs out to the edge of the wheel arch
def badgeE(E,K,y,r,off=.008,d=0): n0=len(PIECES); badge(E.proj(d),E.part,K,y,r,off); [setattr(Q,'bent',True) for Q in PIECES[n0:]]
def slot(E,K,x1,y,h=.010,em='drl',lens='lens',m=None,x0=0,w=.0045): o=[(x0,y-h),(x1,y-h),(x1,y+h),(x0,y+h)]; return lamp(E,K,pl(*o,r=.005),[('strip',[(x0+(.012 if x0 else 0),y),(x1-.012,y)],w,em)],lens=lens,deep=.016,m=m)      # slim light line sunk into the body
def reflector(E,K,x0,x1,y,h=.011):
    o=outl(pl((x0,y-h),(x1,y-h),(x1,y+h),(x0-.014,y+h),r=.006)); patch(E,K,E.part+'|refl',pocket(E,K,o,.012,.004,'black',None,.006),.008); return o
def pipe(E,K,u,y,r):
    """exhaust end: a round pipe in a cut-out of the valance"""
    o=outl(circle((u,y),r*1.24,24),9); pocket(E,K+'c',o,.085,.005,'black','well',.010,.0,fl=lambda a,b:'black'); n0=len(PIECES)
    for nm,l,q in (('o','chrome',((1,-.084),(1,.006),(.975,.012),(.92,.012),(.89,.006),(.87,-.010))),('i','rec',((.87,-.010),(.86,-.083)))):
        M=Mesh(K+nm,E.part+'|'+l,smooth=50); M.grid([[tuple(E.P(u+r*k*math.cos(2*PI*i/24),y+r*k*math.sin(2*PI*i/24),d).tolist()) for i in range(25)] for k,d in q])
    for Q in PIECES[n0:]: Q.bent=True
    return o
def vent(E,K,D,kind,pitch,deep=.070):
    """diffuser / lower opening of the rear bumper: a deep well with fins in it"""
    D=outl(D); pocket(E,K,D,deep,.006,'well','well',fl=lambda u,y:'black'); M=Mesh(K+'v',E.part+'|'+('black' if kind=='v' else 'rec'),smooth=20); xs=max(p[0] for p in D); ys=[p[1] for p in D]
    if kind=='v':
        for k in range(int(xs/pitch+.5)): x=pitch*(k+.5); q=span(D,x=x); fin(M,E,walk([(x,q[0]+.002),(x,q[1]-.002)],.05),.008,deep,.006)
    else:
        n=int((max(ys)-min(ys))/pitch)
        for k in range(n): y=min(ys)+(max(ys)-min(ys))*(k+.5)/n; fin(M,E,walk([(0,y),(max(span(D,y=y))-.002,y)],.07),.010,.026,.010)
    return D
def intake(E,K,I,D,vanes=2,blades=(.33,.67),hexR=.0165,slats=0,deep=.060,fog=None,kind='v'):
    """lower intake with a honeycomb (or slats) deep in it, and the ducts at the corners with vanes or a fog lamp"""
    I=outl(I); D=outl(D); qi=pocket(E,K+'in',I,deep,.008,lip=.016); qd=pocket(E,K+'du',D,.045,.008,lip=.016); n0=len(PIECES); ys=[p[1] for p in qi]; y0,y1=min(ys),max(ys)
    if slats:
        M=Mesh(K+'is',E.part+'|gun',smooth=30)
        for k in range(slats): y=y0+(y1-y0)*(k+.5)/slats; fin(M,E,walk([(0,y),(max(span(qi,y=y))+.005,y)],.09),.010,.050,.020)
    else: honey(E,K+'hex',qi,-.048,-.026,hexR)
    M=Mesh(K+'bl',E.part+'|piano',smooth=30)
    for f in blades: y=y0+(y1-y0)*f; fin(M,E,walk([(0,y),(max(span(I,y=y))-.005,y)],.09),.010,.028,.014)
    M=Mesh(K+'dv',E.part+'|piano',smooth=30); xs=[p[0] for p in qd]; dy=[p[1] for p in qd]
    for k in range(vanes):
        f=(k+1)/(vanes+1)
        if kind=='v': x=min(xs)+(max(xs)-min(xs))*(.15+.7*f); q=span(qd,x=x); fin(M,E,walk([(x-.010,q[0]-.002),(x+.010,q[1]+.002)],.05),.007,.045,.012)
        else: y=min(dy)+(max(dy)-min(dy))*f; q=span(qd,y=y); fin(M,E,walk([(q[0]-.003,y),(q[1]+.003,y)],.05),.007,.045,.012)
    if fog:                                                    # round lamp in the duct
        x,y,r=fog; P=E.proj(); ring=lambda l,*q: Mesh(K+'f'+l,E.part+'|'+l,smooth=50).grid([[P(x+r*k*math.cos(2*PI*i/20),y+r*k*math.sin(2*PI*i/20),-d) for i in range(21)] for k,d in q])
        ring('gun',(1.22,.045),(1.22,.018),(1.18,.014),(1.04,.014),(1,.018)); ring('chrome',(1,.018),(.5,.034)); ring('light',(.5,.034),(0,.034)); ring('lens',(1,.018),(.6,.013),(0,.011))
    for Q in PIECES[n0:]: Q.bent=True
    return [I,D]
def chin(E,K,d=.045):
    """blade along the lower edge of the front bumper: level, follows it round the corner and runs out before the wheel"""
    e1=E.uz(E.zA+E.sd*.045,.315); U=[0,.15,.3,.45,E.uf-.13]+[u for u in (E.uf-.06+.025*k for k in range(60)) if u<e1-.012]+[e1]; u=np.array(U); y=np.full(len(u),.315); b=E.P(u,y); n=E.N(u,y); n[:,1]=0; n=unit(n); e=1-smo((u-E.uf+.10)/(e1-E.uf+.07))*.95
    R=[]
    for h,o in ((.302,-.03),(.299,d-.004),(.303,d),(.308,d-.001),(.317,.010),(.324,-.004)): q=b+n*(o*e if o>0 else 0*e+o)[:,None]; q[:,1]=h; q[0,0]=0; R.append([tuple(v) for v in q.tolist()])
    M=Mesh(K+'lip',E.part+'|carbon',smooth=28); M.grid(R); PIECES[-1].bent=True; M=Mesh(K+'lipe',E.part+'|carbon',smooth=False); M.f([r[-1] for r in R]); M.bent=True
def nose(E,K,H,yl,yw,yd,lx,rows,d=.045):
    """front skin. yl: front edge of the bonnet, yd: how far down its side line goes on to the lamp, yw/lx: line between bumper and wing, from the lamp at lx to the wheel arch"""
    face(E,K,H,[line((0,yl),(E.xg,yl)),line((E.xg,E.yg),(E.xg,yd)),line((lx,yw),(under(E)(yw),yw))],lambda u,y: 'black' if y<.352 else 'paint',(.352,)+rows); chin(E,K,d)
def stern(E,K,H,yb,yv,rows=(),lid=None):
    """rear skin. yb: upper edge of the bumper, yv(u): upper edge of the black valance; the side line of the boot lid comes down to the bumper"""
    x=lid or E.xg; face(E,K,H,[line((0,yb+.004),(under(E)(yb+.004),yb+.004)),line((E.xg,E.yg),(x,E.yg-.05),(x,yb+.004)) if lid else line((E.xg,E.yg),(E.xg,yb+.004))],lambda u,y: 'black' if y<yv(u) else 'paint',(yb-.045,yb-.014,yb-.010,yb-.006,yb-.003,yb)+rows,[[(u,float(yv(u))) for u in np.concatenate([np.arange(0,.42,.06),np.arange(.42,.95,.014),np.arange(.95,E.L+.03,.04)])]])
def rear_cover(c,yb,yc,o=.034): return cover(c,-1,(.30,.004),(.44,.012),(yc-.025,o-.012),(yc,o),(yb-.045,o),(yb-.014,o-.003),(yb-.006,o-.009),(yb,.0),(1.4,.0))      # shelf under the boot lid, a soft crease at yc, drawn in below it
def front_cover(c,top,o=.031): return cover(c,1,(.30,.008),(.352,.014),(.375,o-.003),(.47,o),(top-.031,o),(top-.004,o*.72),(top+.014,.0),(1.4,.0))      # shoulder along the upper edge
def frows(top): return (.375,top-.031,top-.016,top-.004,top+.005,top+.014)
def front_g1(c,P,K):   # upright slatted grille, slim three-eye lamps, wide lower intake
    a,b,w=OXc(c),IX(c),FW(c); E=End(c,1,.845,.745,front_cover(c,.604)); uw=E.uf+.13; m=wrapm(.60,w,uw)
    H=[grille(E,K+'gr',pl((0,.625),(a-.03,.625),(a,.655),(a,.775),(a-.03,.800),(0,.800)),'v',.042,frame='gun',bars_='gun',back='well',fw=.014),
       lamp(E,K+'hl',pl((b,.715),(w,.725),(w,.772),(b,.772)),px(b+.03,w-.03,.745,.013,5)+[('strip',[(b+.012,.763),(w-.010,.763),(w-.010,.735)],.004)],m=m),slot(E,K+'ll',w-.01,.826,m=m)]
    H+=intake(E,K,pl((0,.392),(a-.03,.392),(a,.425),(a-.015,.560),(0,.560)),pl((b+.045,.405),(w-.05,.405),(w-.045,.552),(b+.095,.552)),vanes=3,kind='h')
    nose(E,K,H,.856,.745,.76,uw-.02,frows(.604)); badgeE(E,K,.71,.034,.022,.010)
def rear_g1(c,P,K):
    a,b,w=OXc(c),IX(c),FW(c); yb=.700; E=End(c,-1,.890,yb,rear_cover(c,yb,.585)); uw=E.uf+.14; m=wrapm(.60,w,uw)
    H=[lamp(E,K+'tl',pl((b,.765),(w,.765),(w+.01,.80),(w,.845),(b,.845)),[('strip',[(b+.01,.832),(w-.012,.832),(w-.004,.80),(w-.012,.777),(b+.01,.777)],.0055,'tail'),('strip',[(b+.02,.805),(w-.07,.805)],.005,'tail'),('strip',[(w-.055,.805),(w-.03,.805)],.007,'light')],lens='smoke',m=m,split=E.xg),
       slot(E,K+'cb',b-.014,.805,.015,'tail','smoke'),vent(E,K+'df',pl((0,.425),(a,.425),(a,.495),(0,.495)),'v',.09),reflector(E,K+'rx',b+.10,w-.01,.470)]
    stern(E,K,H,yb,prof((0,.515),(a+.03,.515),(a+.13,.385),(1.6,.385),r=.03),(.44,.560,.573,.585)); badgeE(E,K,.88,.022)
def front_g2(c,P,K):   # closed electric face: one black visor with square lights
    a,b,w=OXc(c),IX(c),FW(c); E=End(c,1,.775,.700,front_cover(c,.618,.029)); uw=E.uz(E.zP,.70)-.012; m=wrapm(.60,w,uw)
    H=[lamp(E,K+'hl',pl((0,.66),(w,.66),(w,.73),(w-.03,.76),(0,.76)),[pix(b+.07,.71,.026,'light'),pix(b+.145,.71,.026,'light'),('strip',[(b+.20,.735),(w-.02,.735)],.006),('strip',[(b+.20,.685),(w-.02,.685)],.006,'amber'),('strip',[(.055,.71),(a,.71)],.0045)],m=m,deep=.030,glass=a+.015)]
    H+=intake(E,K,pl((0,.395),(a-.07,.395),(a,.45),(a,.565),(0,.565),r=.03),pl((b+.035,.425),(w-.045,.425),(w-.045,.55),(b+.035,.55),r=.028),vanes=2,blades=(.62,),hexR=.019)
    nose(E,K,H,.778,.700,.75,uw-.02,frows(.618)); badgeE(E,K,.71,.026,.026,.026)
def rear_g2(c,P,K):
    a,b,w=OXc(c),IX(c),FW(c); yb=.645; E=End(c,-1,.950,yb,rear_cover(c,yb,.565,.032)); uw=E.uz(E.zP,.80)-.012; m=wrapm(.70,w,uw)
    H=[lamp(E,K+'tl',pl((w-.155,.70),(w,.70),(w+.005,.80),(w,.93),(w-.155,.93)),[pix(w-.115,.90,.020,'tail'),pix(w-.055,.90,.020,'tail'),pix(w-.115,.845,.020,'tail'),pix(w-.055,.845,.020,'tail'),pix(w-.115,.79,.020,'light'),pix(w-.055,.79,.020,'tail'),('strip',[(w-.135,.735),(w-.03,.735)],.006,'tail')],lens='smoke',m=m),
       slot(E,K+'ll',w-.168,.79,.011,'tail','smoke'),vent(E,K+'bp',pl((0,.425),(a,.425),(a,.505),(0,.505)),'h',.04),reflector(E,K+'rx',b+.10,w-.03,.480)]
    stern(E,K,H,yb,prof((0,.525),(a+.03,.525),(a+.13,.385),(1.6,.385),r=.03),(.44,.540,.553,.565),lid=w-.178); badgeE(E,K,.86,.022)
def front_g3(c,P,K):   # low sports face: big hexagon intake, thin blade lamps, cut side vents
    a,b,w=OXc(c),IX(c),FW(c); E=End(c,1,.765,.700,front_cover(c,.616,.033)); uw=E.uf+.15; m=wrapm(.60,w,uw)
    H=[lamp(E,K+'hl',pl((b,.635),(w-.02,.665),(w,.70),(w,.745),(b+.10,.70),(b,.675)),
         px(b+.125,w-.045,.690,.011,4)+[('strip',[(b+.012,.647),(w-.03,.677),(w-.012,.703),(w-.012,.73)],.0055),('strip',[(b+.02,.665),(b+.10,.686)],.004,'amber')],m=m),
       lamp(E,K+'sl',pl((0,.632),(a-.02,.632),(a-.05,.660),(0,.660)),[('strip',[(0,.645),(a-.045,.645)],.004)],deep=.016)]
    H+=intake(E,K,pl((0,.378),(a-.10,.378),(a+.02,.47),(a-.04,.578),(0,.578)),pl((b+.05,.395),(w-.045,.395),(w-.045,.57),(w-.095,.57)),vanes=2,blades=(.30,),hexR=.0175)
    nose(E,K,H,.768,.700,.69,uw-.03,frows(.616),.048); badgeE(E,K,.712,.024,.010)
def rear_g3(c,P,K):
    a,b,w=OXc(c),IX(c),FW(c); yb=.665; E=End(c,-1,.845,yb,rear_cover(c,yb,.560)); uw=E.uf+.17; m=wrapm(.60,w,uw)
    H=[lamp(E,K+'tl',pl((b,.755),(w-.05,.715),(w,.72),(w+.005,.80),(w-.03,.825),(b,.81)),
         [('strip',[(b+.012,.785),(w-.05,.80),(w-.015,.785),(w-.02,.737),(w-.06,.735)],.0065,'tail'),('strip',[(b+.02,.77),(b+.14,.762)],.005,'light')],lens='smoke',m=m,split=E.xg),
       slot(E,K+'ls',b-.014,.783,.017,'tail','smoke'),vent(E,K+'df',pl((0,.425),(a,.425),(a,.525),(0,.525)),'v',.08)]
    H+=[pipe(E,K+'e%d'%k,x,.472,.043) for k,x in enumerate((b+.085,b+.205))]+[reflector(E,K+'rx',E.uf+.02,E.uf+.12,.463)]
    stern(E,K,H,yb,prof((0,.548),(.72,.548),(.84,.385),(1.5,.385),r=.03),(.44,.535,.548,.560)); badgeE(E,K,.86,.022)
def front_g4(c,P,K):   # compact: six-sided barred grille joined to the lamps, L-shaped light
    a,b,w=OXc(c),IX(c),FW(c); E=End(c,1,.785,.700,front_cover(c,.598)); uw=E.uf+.13; m=wrapm(.58,w,uw)
    H=[grille(E,K+'gr',pl((0,.622),(a-.08,.622),(a,.67),(a,.745),(0,.745)),'h',.031,frame='gun',bars_='gun',back='well',fw=.010),
       lamp(E,K+'hl',pl((b,.67),(w-.06,.655),(w,.68),(w,.745),(b,.745)),px(b+.03,w-.075,.705,.013,4)+[('strip',[(b+.012,.733),(w-.014,.733),(w-.014,.69),(w-.065,.669)],.0055)],m=m),slot(E,K+'ll',w-.01,.772,.009,m=m)]
    H+=intake(E,K,pl((0,.395),(a-.015,.395),(a-.05,.55),(0,.55)),pl((b+.03,.405),(w-.05,.405),(w-.07,.54),(b+.03,.54)),vanes=0,blades=(.5,),fog=(b+.115,.4725,.043))
    nose(E,K,H,.798,.700,.73,uw-.02,frows(.598)); badgeE(E,K,.683,.028,.022,.010)
def rear_g4(c,P,K):
    a,b,w=OXc(c),IX(c),FW(c); yb=.655; E=End(c,-1,.875,yb,rear_cover(c,yb,.560),dz=.010); uw=E.uf+.14; m=wrapm(.58,w,uw)
    H=[lamp(E,K+'tl',pl((b+.02,.72),(w,.70),(w+.005,.78),(w,.83),(b+.05,.83)),[('strip',[(b+.06,.817),(w-.014,.817),(w-.014,.717),(b+.045,.733)],.0065,'tail'),('strip',[(b+.08,.775),(w-.13,.775)],.006,'light'),('strip',[(w-.11,.775),(w-.04,.775)],.006,'tail')],lens='smoke',m=m,split=E.xg),
       slot(E,K+'ll',b+.022,.775,.011,'tail','smoke'),vent(E,K+'df',pl((0,.425),(a,.425),(a,.505),(0,.505)),'v',.10),reflector(E,K+'rx',b+.10,w-.01,.465)]
    stern(E,K,H,yb,prof((0,.525),(a+.03,.525),(a+.13,.385),(1.5,.385),r=.03),(.44,.535,.548,.560)); badgeE(E,K,.86,.022)
def front_g5(c,P,K):   # grand: grille over two storeys, four-eye lamps
    a,b,w=OXc(c),IX(c),FW(c); E=End(c,1,.815,.735,front_cover(c,.598)); uw=E.uf+.13; m=wrapm(.60,w,uw)
    H=[grille(E,K+'gr',pl((0,.620),(a-.02,.620),(a-.02,.755),(a-.05,.783),(0,.783)),'h',.030,frame='gun',bars_='gun',back='well',fw=.012),
       lamp(E,K+'hl',pl((b-.01,.705),(w-.02,.705),(w,.725),(w,.775),(b-.01,.775)),px(b+.02,w-.03,.735,.012,6)+[('strip',[(b+.005,.764),(w-.012,.764),(w-.012,.73)],.0045)],m=m),slot(E,K+'ll',w-.01,.805,.009,m=m)]
    H+=intake(E,K,pl((0,.392),(a-.05,.392),(a-.015,.43),(a-.015,.560),(0,.560)),pl((b+.03,.405),(w-.055,.405),(w-.045,.552),(b+.03,.552)),vanes=3,blades=(),slats=5)
    nose(E,K,H,.826,.735,.76,uw-.02,frows(.598)); badgeE(E,K,.70,.034,.022,.010)
def rear_g5(c,P,K):
    a,b,w=OXc(c),IX(c),FW(c); yb=.690; E=End(c,-1,.860,yb,rear_cover(c,yb,.580)); uw=E.uf+.14; m=wrapm(.60,w,uw)
    H=[lamp(E,K+'tl',pl((b-.01,.75),(w,.75),(w+.01,.79),(w,.83),(b-.01,.83)),[('strip',[(b+.005,.812),(w-.012,.812)],.006,'tail'),('strip',[(b+.005,.768),(w-.012,.768)],.006,'tail'),('strip',[(b+.03,.79),(b+.13,.79)],.005,'light')],lens='smoke',m=m,split=E.xg),
       lamp(E,K+'ls',pl((0,.75),(b-.024,.75),(b-.024,.83),(0,.83)),[('strip',[(0,y),(b-.036,y)],.0045,'tail') for y in (.812,.768)],lens='smoke',deep=.022),vent(E,K+'df',pl((0,.425),(a,.425),(a,.495),(0,.495)),'v',.085),reflector(E,K+'rx',b+.10,w-.01,.470)]
    stern(E,K,H,yb,prof((0,.515),(a+.03,.515),(a+.13,.385),(1.6,.385),r=.03),(.44,.555,.568,.580)); badgeE(E,K,.865,.022)
FR={'g1':(front_g1,rear_g1),'g2':(front_g2,rear_g2),'g3':(front_g3,rear_g3),'g4':(front_g4,rear_g4),'g5':(front_g5,rear_g5)}
def wheel_parts(K,Wd):
    """wheel-local (axis x, outer face +x), right wheel; tyre is made in the game. rr = rim radius"""
    rr=Wd['rr']; n=Wd['n']; kind=Wd['kind']
    M=Mesh(K+'barrel','wh|rec',smooth=True); M.lathe([(rr-.012,-.1),(rr-.012,.075)],28,(0,0,0),'x')
    M=Mesh(K+'lip','wh|'+Wd['lip'],smooth=40); M.lathe([(rr-.012,.075),(rr+.008,.08),(rr+.016,.092),(rr+.008,.1),(rr-.012,.1),(rr-.03,.094)],36,(0,0,0),'x')
    M=Mesh(K+'back','wh|rec',smooth=True); M.lathe([(rr-.03,.09),(.12,.05),(.06,.045)],28,(0,0,0),'x')
    fx=lambda r: .094-.03*((rr-r)/rr)**.8 if kind!='dish' else .09-.012*((rr-r)/rr)
    Ms=Mesh(K+'sp','wh|'+Wd['face'],smooth=35)
    def spoke(a,w0,w1,r0,r1,t=.032):
        R=[]
        for q in range(5):
            r=r0+(r1-r0)*q/4; w=w0+(w1-w0)*q/4; da=w/r; x=fx(r)
            R.append([(x-t,r*math.cos(a-da),r*math.sin(a-da)),(x,r*math.cos(a-da*.8),r*math.sin(a-da*.8)),(x+.004,r*math.cos(a),r*math.sin(a)),(x,r*math.cos(a+da*.8),r*math.sin(a+da*.8)),(x-t,r*math.cos(a+da),r*math.sin(a+da))])
        Ms.grid(R); Ms.f(R[0][::-1]); Ms.f(R[-1])
    r0,r1=.085,rr-.022
    for i in range(n):
        a=2*PI*i/n
        if kind=='twin':
            for d in (-.11,.11): spoke(a+d,Wd['w'],Wd['w']*.8,r0+.02,r1)
        elif kind=='turbine':
            spoke(a,Wd['w']*1.4,Wd['w'],r0,(r0+r1)/2); spoke(a-.08,Wd['w'],Wd['w']*.8,(r0+r1)/2-.01,r1); spoke(a+.08,Wd['w'],Wd['w']*.8,(r0+r1)/2-.01,r1)
        elif kind=='dish':
            spoke(a,Wd['w'],Wd['w']*1.3,r0,r1,.02)
        else: spoke(a,Wd['w']*1.2,Wd['w'],r0,r1)
    M=Mesh(K+'aero','wh|gun',smooth=40); q=rr*(.70 if kind!='dish' else .60); M.lathe([(rr-.032,.090),(rr-.036,.0995),(q+.008,.0935),(q,.0885),(q,.066)],36,(0,0,0),'x')      # aero ring: closes the outer half of the wheel, the spokes run under it
    M=Mesh(K+'aring','wh|'+Wd['lip'],smooth=40); M.lathe([(q+.013,.0935),(q+.011,.0965),(q+.003,.0945),(q+.001,.0885)],36,(0,0,0),'x')
    M=Mesh(K+'hub','wh|'+Wd['face'],smooth=35); M.lathe([(.0,.104),(.05,.104),(.075,.098),(.092,.085),(.1,.06)],32,(0,0,0),'x')
    M=Mesh(K+'cap','wh|black',smooth=40); M.lathe([(0,.1065),(.035,.1065),(.038,.104)],24,(0,0,0),'x')
    M=Mesh(K+'lug','wh|chrome',smooth=30)
    for i in range(5):
        a=2*PI*i/5+.3; M.lathe([(0,.112),(.009,.112),(.011,.098)],8,(0,.062*math.cos(a),.062*math.sin(a)),'x')
    M=Mesh(K+'disc','wh|disc',smooth=40); M.lathe([(.13,-.005),(rr-.04,-.005),(rr-.04,.01),(.13,.01)],28,(0,0,0),'x')
    C_=Mesh(K+'cal','wc|'+Wd['cal'],smooth=40,mods=(('bev',.008,2),))
    a=2.2; r=rr-.06; C_.box((.0,r*math.cos(a),r*math.sin(a)),(.035,0,0),(0,.045*math.cos(a),.045*math.sin(a)),(0,-.11*math.sin(a),.11*math.cos(a)))
