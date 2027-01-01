# the body keeps clear of itself and of the road: soles, legs, arms, chest against thigh. Small soft pushes, repeated.
from lib import *
def spread(need,s=2.2): # soft in time, never less than what is needed at its height
    n=len(need);m=np.array([need[max(0,i-2):i+3].max() for i in range(n)]);return smooth(m,s)
def soles(t): # a foot near the road lies flatter, then whatever is missing lifts it
    C=((.24,-.13,.78),(-.24,-.13,.78),(.2,-.13,-.36),(-.2,-.13,-.36))
    for S in'RL':
        for _ in range(7):
            A=getattr(t,'A'+S);q=getattr(t,'q'+S);low=np.min([qr(q,np.array(p))[:,1] for p in C],axis=0)+A[:,1];u=np.maximum(0,-low-.01)
            if u.max()<.01:break
            f=qr(q,np.array([0,0,1.]));flat=ax('y',np.unwrap(np.arctan2(f[:,0],f[:,2])));w=np.clip(smooth(np.minimum(1,u*2.2),1.5)*1.2,0,.9);setattr(t,'q'+S,slerp(q,flat,w))
        A=np.array(getattr(t,'A'+S));q=getattr(t,'q'+S);low=np.min([qr(q,np.array(p))[:,1] for p in C],axis=0)+A[:,1];u=np.maximum(0,-low);A[:,1]+=np.maximum(u,smooth(u,1));setattr(t,'A'+S,A)
    return t
def seg(a,b,n,f0=0.,f1=1.):u=np.linspace(f0,f1,n);return a[:,None]*(1-u)[None,:,None]+b[:,None]*u[None,:,None]
def near(p,q,rad): # deepest pair of each frame: how much too near, from q to p
    d=p[:,:,None]-q[:,None];l=np.linalg.norm(d,axis=-1);o=rad-l;k=o.reshape(len(p),-1).argmax(1);i=np.arange(len(p));a,b=np.unravel_index(k,o.shape[1:]);return np.maximum(0,o[i,a,b]),d[i,a,b]/np.maximum(l[i,a,b],1e-6)[:,None],a,b
def legs(t,it=14,k=1.,blade=True):
    for _ in range(it):
        o=fk(t);r=qr(t.H,np.array([1.,0,0]));P={};R=[]
        for S in'RL':
            toe=o['an'+S]+qr(getattr(t,'q'+S),np.array([0,-.02,.62]));heel=o['an'+S]+qr(getattr(t,'q'+S),np.array([0,-.02,-.22]));P[S]=np.concatenate([seg(o['hp'+S],o['kn'+S],3,.5,.9),seg(o['kn'+S],o['an'+S],6),seg(heel,toe,4)],1)
        ra=np.array([.33]*3+[.36 if blade else .41]*6+[.27]*4);u,d,a,b=near(P['R'],P['L'],(ra[:,None]+ra[None])*k)
        if u.max()<.01:break
        s=(d*r).sum(-1);d=un(d+r*np.maximum(0,.35-s)[:,None]*1.5);v=d*[1,.35,1];g={S:(o['an'+S][:,1]<ANK+.04)*1. for S in'RL'};wR=np.where(g['R']>g['L'],.15,np.where(g['L']>g['R'],.85,.5))
        m=spread(u)[:,None]*.6;dd=smooth(v,2)
        for S,w,q in(('R',wR,1),('L',1-wR,-1)):
            A=getattr(t,'A'+S)+dd*m*q*w[:,None]*1.1;A[:,1]=np.maximum(A[:,1],np.minimum(getattr(t,'A'+S)[:,1],ANK) if 0 else getattr(t,'A'+S)[:,1]);setattr(t,'A'+S,A);setattr(t,'k'+S,un(getattr(t,'k'+S)+r*q*m*.8))
    return t
def arms(t,blade,it=14):
    for _ in range(it):
        o=fk(t);c=qm(qm(t.H,t.W),t.C);r=qr(c,np.array([1.,0,0]));fw=qr(c,np.array([0,0,1.]));up=qr(c,np.array([0,1.,0]));B=[];rb=[]
        for S in'RL':
            toe=o['an'+S]+qr(getattr(t,'q'+S),np.array([0,0,.55]));B+=[seg(o['hp'+S],o['kn'+S],4,.2,1),seg(o['kn'+S],o['an'+S],4),seg(o['an'+S],toe,2)];rb+=[.38]*4+[.4]*4+[.28]*2
        ch=o['chest'];B+=[np.stack([ch+fw*.5+up*.25+r*x for x in(-.55,0,.55)]+[ch+fw*.35+up*.75+r*x for x in(-.45,.45)]+[ch-fw*.3+up*.5,o['waist']],1),(o['head']+up*.25)[:,None]];rb+=[.42]*3+[.36]*2+[.6,.42]+[.38]
        if not blade:B+=[np.stack([ch+r*x+up*y+fw*z for q in(1,-1) for x,y,z in((q*1.35,.35,-1.3),(q*1.35,1.0,-1.1),(q*1.7,1.7,-.95),(q*2.1,2.2,-.95))],1)];rb+=[.25]*8
        B=np.concatenate(B,1);rb=np.array(rb);bad=0
        for S,q in(('R',1),('L',-1)):
            e,h=o['el'+S],o['ha'+S];p=seg(e,h,4);ra=[.24,.26,.27,.25]
            if blade:p=np.concatenate([p,seg(h,o['ti'+S],4,.25,1)],1);ra=ra+[.1]*4
            M=(np.array(ra)[:,None]+rb[None]);bo=slice(20,28);M[0,bo]-=.3;M[1,bo]-=.1;u,d,a,b=near(p,B,M)
            if u.max()<.01:continue
            bad=1;d=un(d+r*q*.25);m=spread(u,1.8)[:,None]*.55;dd=smooth(d,1.5);fr=(a/3.)[:,None] if not blade else (np.minimum(a,3)/3.)[:,None];fr=smooth(fr,2);sh=o['sh'+S]
            e2=e+dd*m*(1-.55*fr);e2=sh+un(e2-sh)*.8;h2=h+dd*m*1.1;f=un(h2-e2);setattr(t,'u'+S,qr(qc(c),un(e2-sh)));setattr(t,'f'+S,qr(qc(c),f))
        if not bad:break
    return t
def chest(t,blade=True,it=12): # the bonnet on his chest and a thigh that comes up
    for _ in range(it):
        o=fk(t);c=qm(qm(t.H,t.W),t.C);r=qr(c,np.array([1.,0,0]));fw=qr(c,np.array([0,0,1.]));up=qr(c,np.array([0,1.,0]));ch=o['chest'];u=0
        B=np.stack([ch+fw*.55+up*y+r*x for x in(-.6,0,.6) for y in((.1,.45) if blade else (.4,.7))],1)
        for S in'RL':p=np.concatenate([seg(o['hp'+S],o['kn'+S],3,.55,1),seg(o['kn'+S],o['an'+S],4)],1);ra=np.array([.34]*3+[.38]*4);u=np.maximum(u,near(p,B,ra[:,None]+(.4 if blade else .24))[0])
        if u.max()<.01:break
        a=spread(u,2.)*.35;t.W=qm(t.W,ax('x',-a))
    return t
def fold(t,dmin): # a leg folded shorter than it can: the ankle goes out along the leg, and where the road is in the way the hips come up
    for _ in range(3):
        o=fk(t);up=np.zeros(len(t))
        for S in'RL':
            A=np.array(getattr(t,'A'+S));v=A-o['hp'+S];d=np.linalg.norm(v,axis=1);need=np.maximum(0,dmin+.01-d);need=np.maximum(need,smooth(need,1.5))*(A[:,1]>ANK+.04);B=A+v/np.maximum(d,.2)[:,None]*need[:,None];lo=ANK+.1;up=np.maximum(up,np.maximum(0,lo-B[:,1])*(need>1e-3));B[:,1]=np.where(need>1e-3,np.maximum(B[:,1],np.minimum(lo,A[:,1])),A[:,1]);setattr(t,'A'+S,B)
        if up.max()<.01:break
        t.P=t.P+np.stack([0*up,spread(up,3),0*up],-1)
    return t
def wings(t,f0,f1,s=3.): # lying and rolling: the door wings stay above the road
    o=fk(t);c=qm(qm(t.H,t.W),t.C);low=np.min([(o['chest']+qr(c,np.array(p)))[:,1] for p in((2.3,2.5,-1.),(-2.3,2.5,-1.),(1.6,1.4,-.9),(-1.6,1.4,-.9),(1.3,.1,-1.5),(-1.3,.1,-1.5),(1.1,1.2,-1.5),(-1.1,1.2,-1.5))],0);x=np.arange(len(t));u=np.where((x>=f0)&(x<=f1),np.maximum(0,.02-low),0);u=spread(u,s);d=np.stack([0*u,u,0*u],-1);t.P=t.P+d;t.AR=t.AR+d;t.AL=t.AL+d;return t
def ease(t,keep,it=4): # a start or stop harder than a body of this weight could make, away from the blows: rounded off
    n=len(t);x=np.arange(n);P={'hips':.28,'chest':.36,'head':.45,'knR':.7,'knL':.7,'anR':.75,'anL':.75,'haR':.75,'haL':.75}
    for _ in range(it):
        o=fk(t);b=np.zeros(n)
        for k,th in P.items():a=np.linalg.norm(o[k][2:]-2*o[k][1:-1]+o[k][:-2],axis=1);b[1:-1]=np.maximum(b[1:-1],(a>th)*1.)
        for k in keep:b[max(0,k-2):k+3]=0
        if not b.any():break
        w=np.clip(smooth(np.array([b[max(0,i-3):i+4].max() for i in x]),1.5),0,1)
        for k in KEYS:
            v=getattr(t,k);z=slerp(v,qs(v,1.5),w) if k in QK else v+(smooth(v,1.5)-v)*w[:,None];setattr(t,k,un(z) if k in VK else z)
    return t
def tidy(t,blade,keep=()):
    for S in'RL':setattr(t,'k'+S,un(smooth(getattr(t,'k'+S),2.)))
    ease(t,keep);fold(t,1.89 if blade else 1.72);soles(t);legs(t,blade=blade);chest(t,blade);arms(t,blade);legs(t,6,blade=blade);fold(t,1.89 if blade else 1.72);soles(t);return t
def left(t,blade,f=None): # what remains, for the eye
    pass
