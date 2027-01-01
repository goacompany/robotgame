# Motion of a body as a track of 60 frames a second in robot units: taken from recorded people (CMU) or keyed, cut, warped, turned, blended, corrected, then solved onto the joints.
# world: x = the robot's side R (+x), y up, he looks along +z
import sys,math;sys.path.insert(0,'/tmp/claude-0/s/348376429559/scratchpad/z1')
import numpy as np
from bvh import load,LEG
PI=math.pi;FPS=60;L1,L2=1.3,1.49;HIPY=3.08;ANK=.13
# ---- quaternions w x y z, arrays (n,4)
def qm(a,b):
    a,b=np.broadcast_arrays(a,b);w,x,y,z=np.moveaxis(a,-1,0);W,X,Y,Z=np.moveaxis(b,-1,0);return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
qc=lambda a:np.asarray(a)*np.array([1,-1,-1,-1.])
def qr(q,v):
    q=np.asarray(q,float);v=np.asarray(v,float);u=q[...,1:];w=q[...,:1];t=2*np.cross(u,v);return v+w*t+np.cross(u,t)
def ax(a,ang):
    ang=np.asarray(ang,float);h=ang/2;v=np.array(dict(x=(1,0,0),y=(0,1,0),z=(0,0,1))[a],float);return np.concatenate([np.cos(h)[...,None],np.sin(h)[...,None]*v],-1)
def eu(e):  # game euler (three XYZ: Rx Ry Rz)
    e=np.asarray(e,float);return qm(qm(ax('x',e[...,0]),ax('y',e[...,1])),ax('z',e[...,2]))
def m2q(M):
    M=np.asarray(M);n=M.shape[:-2];m=M.reshape(-1,3,3);o=np.zeros((len(m),4));t=m[:,0,0]+m[:,1,1]+m[:,2,2]
    K=np.stack([np.stack([t,m[:,2,1]-m[:,1,2],m[:,0,2]-m[:,2,0],m[:,1,0]-m[:,0,1]],-1),np.stack([m[:,2,1]-m[:,1,2],2*m[:,0,0]-t,m[:,0,1]+m[:,1,0],m[:,0,2]+m[:,2,0]],-1),np.stack([m[:,0,2]-m[:,2,0],m[:,0,1]+m[:,1,0],2*m[:,1,1]-t,m[:,1,2]+m[:,2,1]],-1),np.stack([m[:,1,0]-m[:,0,1],m[:,0,2]+m[:,2,0],m[:,1,2]+m[:,2,1],2*m[:,2,2]-t],-1)],-2)
    w,v=np.linalg.eigh(K);return v[:,:,-1].reshape(*n,4)
def q2m(q):return np.stack([qr(q,np.array(a,float)) for a in((1,0,0),(0,1,0),(0,0,1))],-1)
def cont(q):
    q=np.array(q);s=np.sign((q[1:]*q[:-1]).sum(-1));s[s==0]=1;q[1:]*=np.cumprod(s)[:,None];return q
def slerp(a,b,u):
    a,b=np.broadcast_arrays(np.asarray(a,float),np.asarray(b,float));u=np.asarray(u,float)[...,None]*np.ones(a.shape[:-1]+(1,));d=(a*b).sum(-1,keepdims=True);b=np.where(d<0,-b,b);d=np.clip(abs(d),0,1);th=np.arccos(d);s=np.sin(th);k=s>1e-5
    r=np.where(k,np.sin((1-u)*th)/np.where(k,s,1)*a+np.sin(u*th)/np.where(k,s,1)*b,a+(b-a)*u);return r/np.linalg.norm(r,axis=-1,keepdims=True)
def qe(q,prev=None): # quaternion -> game euler, near prev
    m=q2m(q);y=math.asin(max(-1,min(1,m[0,2])))
    if abs(m[0,2])<.99999:x=math.atan2(-m[1,2],m[2,2]);z=math.atan2(-m[0,1],m[0,0])
    else:x=math.atan2(m[2,1],m[1,1]);z=0
    e=np.array([x,y,z])
    if prev is None:return e
    c=[]
    for a in(e,np.array([x+PI,PI-y,z+PI])):a=a+2*PI*np.round((prev-a)/(2*PI));c.append((abs(a-prev).sum(),tuple(a)))
    return np.array(min(c)[1])
un=lambda v:v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def smooth(x,s):  # gaussian, frames
    if s<=0:return np.array(x)
    r=int(3*s)+1;k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum();x=np.asarray(x,float);p=np.concatenate([np.repeat(x[:1],r,0),x,np.repeat(x[-1:],r,0)]);return np.apply_along_axis(lambda c:np.convolve(c,k,'valid'),0,p)
qs=lambda q,s:un(smooth(cont(q),s))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
KEYS=('P','H','W','C','N','D','uR','fR','uL','fL','AR','AL','qR','qL','kR','kL')   # hips place and turn, waist, chest, neck, head (to the one before), arm ways in the chest, ankles, feet, knee ways
QK={'H','W','C','N','D','qR','qL'};VK={'uR','fR','uL','fL','kR','kL'}
class Tr:
    def __init__(s,**k):s.__dict__.update(k)
    def __len__(s):return len(s.P)
    def cp(s):return Tr(**{k:np.array(getattr(s,k)) for k in KEYS})
    def at(s,f): # at these (broken) frames
        f=np.clip(np.asarray(f,float),0,len(s)-1);i=np.minimum(f.astype(int),len(s)-2);u=f-i;o={}
        for k in KEYS:
            a=getattr(s,k)
            if k in QK:o[k]=slerp(a[i],a[i+1],u)
            else:
                v=a[i]+(a[i+1]-a[i])*u[:,None];o[k]=un(v) if k in VK else v
        return Tr(**o)
    def cut(s,a,b):return Tr(**{k:np.array(getattr(s,k)[a:b]) for k in KEYS})
    def warp(s,keys,n=None): # [(out second, source frame)...] smooth and never back
        from math import ceil
        t=np.array([k[0] for k in keys],float)*FPS;f=np.array([k[1] for k in keys],float);n=int(round(t[-1]))+1;x=np.arange(n);return s.at(pchip(t,f,x))
    def move(s,yaw=0,d=(0,0,0),o=None): # turn round o (or the hips at the start), then shift
        o=np.array([s.P[0,0],0,s.P[0,2]]) if o is None else np.array(o,float);q=ax('y',np.array(yaw,float));d=np.array(d,float)
        for k in('P','AR','AL'):setattr(s,k,qr(q,getattr(s,k)-o)+o+d)
        for k in('H','qR','qL'):setattr(s,k,qm(q,getattr(s,k)))
        for k in('kR','kL'):setattr(s,k,qr(q,getattr(s,k)))
        return s
    def mir(s): # the other side
        t=s.cp();V=np.array([-1,1,1.]);Q=np.array([1,1,-1,-1.])
        t.P=s.P*V
        for k in('H','W','C','N','D'):setattr(t,k,getattr(s,k)*Q)
        for a,b in(('uR','uL'),('fR','fL'),('AR','AL'),('kR','kL')):setattr(t,a,getattr(s,b)*V);setattr(t,b,getattr(s,a)*V)
        t.qR=s.qL*Q;t.qL=s.qR*Q;return t
    def yaw(s,i=0):v=qr(s.H[i],np.array([0,0,1.]));return math.atan2(v[0],v[2])
def pchip(t,f,x):
    h=np.diff(t);d=np.diff(f)/h;m=np.zeros(len(t))
    for i in range(1,len(t)-1):
        if d[i-1]*d[i]>0:w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1];m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    m[0]=d[0];m[-1]=d[-1];i=np.clip(np.searchsorted(t,x,'right')-1,0,len(t)-2);u=(x-t[i])/h[i]
    return (2*u**3-3*u**2+1)*f[i]+(u**3-2*u**2+u)*h[i]*m[i]+(-2*u**3+3*u**2)*f[i+1]+(u**3-u**2)*h[i]*m[i+1]
def lead(keys,x,b=6.): # nothing before the first key, eased in over the frames just before it
    f=float(keys[0][0]);return np.ones(len(x)) if f<=0 else np.clip((np.asarray(x,float)-f+b)/b,0,1)**2*(3-2*np.clip((np.asarray(x,float)-f+b)/b,0,1))
def curve(pts,x): # (t, value) -> smooth curve through them
    q={}
    for p in pts:q[p[0]]=p[1]
    pts=sorted(q.items(),key=lambda z:z[0])
    if len(pts)==1:pts=pts+[(pts[0][0]+1,pts[0][1])]
    t=np.array([p[0] for p in pts],float);v=np.array([np.atleast_1d(p[1]) for p in pts],float);return np.stack([pchip(t,v[:,j]+np.arange(len(t))*0,np.clip(x,t[0],t[-1])) for j in range(v.shape[1])],-1)
# ---- from a recording
def human(name,f0=1,f1=None,sm=1.2,low=.12,wide=1.0):
    P,G,dt,J=load(name);f1=f1 or len(P['Hips']);S=slice(f0,f1);k=(L1+L2)/LEG(P);gr=min(np.percentile(P[a+'Foot'][1:,1],4) for a in('Left','Right'));q={j:m2q(G[j][S]) for j in('Hips','Spine1','Head','LeftFoot','RightFoot','LeftUpLeg','RightUpLeg')}
    p={j:P[j][S]*k for j in P};t=Tr();t.H=qs(q['Hips'],sm);mid=(p['LeftUpLeg']+p['RightUpLeg'])/2;t.P=mid-qr(t.H,np.array([0,-.16,0]));t.P[:,1]+=ANK-gr*k-low
    c=qs(q['Spine1'],sm);r=qm(qc(t.H),c);I=np.array([1,0,0,0.]);t.W=slerp(I,r,np.full(len(r),.4));t.C=qm(qc(t.W),r);h=qm(qc(c),qs(q['Head'],sm));h=qm(ax('x',np.full(len(h),0.)),h);t.N=slerp(I,h,np.full(len(h),.3));t.D=qm(qc(t.N),h)
    for S_,n in(('R','Left'),('L','Right')):
        u=un(smooth(p[n+'ForeArm']-p[n+'Arm'],sm));f=un(smooth(p[n+'Hand']-p[n+'ForeArm'],sm));setattr(t,'u'+S_,qr(qc(c),u));setattr(t,'f'+S_,qr(qc(c),f))
        a=smooth(p[n+'Foot'],sm*.6);a[:,1]+=ANK-gr*k;setattr(t,'A'+S_,a);setattr(t,'q'+S_,qs(q[n+'Foot'],sm))
        hip,kn,an=p[n+'UpLeg'],p[n+'Leg'],p[n+'Foot'];d=un(an-hip);b=(kn-hip);b=b-(b*d).sum(-1,keepdims=True)*d;w=np.clip(np.linalg.norm(b,axis=-1,keepdims=True)/.35-.3,0,1);z=qr(q[n+'UpLeg'],np.array([0,0,1.]));z=un(z-(z*d).sum(-1,keepdims=True)*d);setattr(t,'k'+S_,un(smooth(un(b)*w+z*(1-w),sm)))
    return t
def home(t,i=0,yaw=True): # stands at 0, looks along +z in frame i
    o=np.array([t.P[i,0],0,t.P[i,2]]);return t.move(-t.yaw(i) if yaw else 0,-o,o)
# ---- feet that stand stay where they stand
def plant(t,S,segs,flat=True):
    """segs: (f0, f1[, x, z, yaw]) frames the sole is on the ground; the way in between keeps its shape"""
    A,q=getattr(t,'A'+S),getattr(t,'q'+S);n=len(t);x=np.arange(n);fw=qr(q,np.array([0,0,1.]));yw=np.unwrap(np.arctan2(fw[:,0],fw[:,2]));dx=[];
    for g in segs:
        a,b=max(0,g[0]),min(n-1,g[1]);m=(a+b)//2;y=g[4] if len(g)>4 and g[4] is not None else float(np.median(yw[a:b+1]));X=g[2] if len(g)>2 and g[2] is not None else float(np.median(A[a:b+1,0]));Z=g[3] if len(g)>3 and g[3] is not None else float(np.median(A[a:b+1,2]));dx.append((a,b,X,Z,y))
    off=np.zeros((n,3));w=np.zeros(n);T=np.array(A);Q=np.array(q)
    for i,(a,b,X,Z,y) in enumerate(dx):
        off[a:b+1]=np.array([X,ANK,Z])-A[a:b+1];w[a:b+1]=1;T[a:b+1]=[X,ANK,Z];Q[a:b+1]=ax('y',np.array(y+2*PI*0.))
    for i in range(len(dx)+1):   # in the air: the offsets run from one to the next
        a=dx[i-1][1] if i else -1;b=dx[i][0] if i<len(dx) else n;L=b-a
        for f in range(a+1,b):
            if f<0 or f>=n:continue
            u=(f-a)/L;e=u*u*(3-2*u);o0=off[a] if a>=0 else None;o1=off[b] if b<n else None
            if o0 is None:o0=o1*(1 if 1 else 0) if o1 is not None else 0;
            if o1 is None:o1=o0
            T[f]=A[f]+o0*(1-e)+o1*e;T[f,1]=max(ANK,A[f,1]+(o0[1]*(1-e)+o1[1]*e if not np.isscalar(o0) else 0))
            r0=min(1,(f-a)/5) if a>=0 else 1;r1=min(1,(b-f)/5) if b<n else 1;r=min(r0,r1);g=Q[a] if (a>=0 and (b>=n or f-a<b-f)) else Q[b] if b<n else q[f];Q[f]=slerp(g[None],q[f][None],np.array([r*r*(3-2*r)]))[0]
    setattr(t,'A'+S,T);setattr(t,'q'+S,cont(Q));return t
def contacts(t,S,h=.16,v=.035,mn=5):
    A=getattr(t,'A'+S);sp=np.linalg.norm(np.gradient(smooth(A,1),axis=0)[:,[0,2]],axis=1);on=(A[:,1]<ANK+h)&(sp<v);o=[];i=0
    while i<len(on):
        if on[i]:
            j=i
            while j+1<len(on) and (on[j+1] or (j+3<len(on) and on[j+2] and on[j+3])):j+=1
            if j-i>=mn:o.append((i,j))
            i=j+1
        else:i+=1
    return o
def auto(t,**k):
    for S in'RL':plant(t,S,contacts(t,S,**k))
    return t
def blend(a,b,n,at=None): # b goes on where a ends, n frames over each other; b is already in the world
    L=len(a)-n;o={};u=ss(0,1,(np.arange(n)+1)/(n+1))
    for k in KEYS:
        x,y=getattr(a,k),getattr(b,k)
        if k in QK:m=slerp(x[L:],y[:n],u)
        else:m=x[L:]+(y[:n]-x[L:])*u[:,None];m=un(m) if k in VK else m
        o[k]=np.concatenate([x[:L],m,y[n:]])
    return Tr(**o)
def fk(t): # where his joints are
    o={'hips':t.P};w=qm(t.H,t.W);o['waist']=t.P+qr(t.H,np.array([0,.26,0]));c=qm(w,t.C);o['chest']=o['waist']+qr(w,np.array([0,.45,0]));n=qm(c,t.N);o['neck']=o['chest']+qr(c,np.array([0,.85,-.02]));h=qm(n,t.D);o['head']=o['neck']+qr(n,np.array([0,.1,0]));o['top']=o['head']+qr(h,np.array([0,.62,0]))
    o['belly']=o['chest']+qr(c,np.array([0,.3,.75]));o['back']=o['chest']+qr(c,np.array([0,.45,-.75]))
    for S,q in(('R',1),('L',-1)):
        o['sh'+S]=o['chest']+qr(c,np.array([q*1.02,.72,0]));o['el'+S]=o['sh'+S]+.8*qr(c,getattr(t,'u'+S));o['ha'+S]=o['el'+S]+.88*qr(c,getattr(t,'f'+S));o['ti'+S]=o['el'+S]+2.45*qr(c,getattr(t,'f'+S))
        o['hp'+S]=t.P+qr(t.H,np.array([q*.4,-.16,0]));A=getattr(t,'A'+S);v=A-o['hp'+S];d=np.linalg.norm(v,axis=1);dc=np.clip(d,1.7,2.784);e=un(v);k=getattr(t,'k'+S);k=un(k-(k*e).sum(-1,keepdims=True)*e);ca=np.clip((L1*L1+dc*dc-L2*L2)/(2*L1*dc),-1,1);o['kn'+S]=o['hp'+S]+L1*(e*ca[:,None]+k*np.sqrt(1-ca*ca)[:,None]);o['an'+S]=A
    return o
RAD=dict(hips=.62,waist=.5,top=.05,head=.45,belly=.05,back=.35,shR=.5,shL=.5,elR=.33,elL=.33,haR=.25,haL=.25,knR=.38,knL=.38,anR=.13,anL=.13)
def clear(t,f0,f1,s=2.5,rad=None,feet=True): # nothing of him goes under the road between these frames: the whole of him comes up as much as is missing
    o=fk(t);r=dict(RAD);r.update(rad or {});low=np.min([o[k][:,1]-r[k] for k in r],axis=0);x=np.arange(len(t));u=np.where((x>=f0)&(x<=f1),np.maximum(0,-low),0)
    m=np.array([u[max(0,i-2):i+3].max() for i in x]);u=np.maximum(smooth(m,s),0);d=np.stack([0*u,u,0*u],-1);t.P=t.P+d
    if feet:t.AR=t.AR+d;t.AL=t.AL+d
    return t
# ---- corrections
def tw(t,keys): # soft weights (frame, w)
    return curve(keys,np.arange(len(t)))[:,0]
def turn(t,k,keys,local=True): # add game euler (frame,(x,y,z)) to H (in his own space) or W C N D
    x=np.arange(len(t));e=curve(keys,x)*lead(keys,x)[:,None];setattr(t,k,qm(getattr(t,k),eu(e)) if local else qm(eu(e),getattr(t,k)));return t
def shift(t,keys,feet=True): # the whole of him, world
    d=curve(keys,np.arange(len(t)));t.P=t.P+d
    if feet:t.AR=t.AR+d;t.AL=t.AL+d
    return t
def sink(t,keys):t.P=t.P+np.stack([np.zeros(len(t)),curve(keys,np.arange(len(t)))[:,0]*lead(keys,np.arange(len(t))),np.zeros(len(t))],-1);return t
def arm(t,S,keys,sp='c'):
    """(frame, w, upper, fore): ways of upper and forearm in his chest (x out) or 'b' = in his body's facing; w how much of it"""
    q=1 if S=='R' else -1;V=np.array([q,1,1.]);x=np.arange(len(t));w=np.clip(curve([(k[0],k[1]) for k in keys],x)[:,0],0,1)*lead(keys,x)
    for j,n in((2,'u'),(3,'f')):
        f=np.array([k[0] for k in keys],float);v=[un(np.array(k[j],float)*V) for k in keys];i=np.clip(np.searchsorted(f,x,'right')-1,0,len(f)-2);u=np.clip((x-f[i])/(f[i+1]-f[i]),0,1);u=u*u*(3-2*u);A=np.array(v)[i];B=np.array(v)[i+1];g=vs(A,B,u)
        if sp=='b':
            c=qm(qm(t.H,t.W),t.C);h=qr(t.H,np.array([0,0,1.]));y=ax('y',np.arctan2(h[:,0],h[:,2]));g=qr(qc(c),qr(y,g))
        c0=getattr(t,n+S);setattr(t,n+S,vs(c0,g,w))
    return t
def vs(a,b,u): # way to way on the ball
    d=np.clip((a*b).sum(-1),-1,1);th=np.arccos(d);s=np.sin(th);k=s>1e-4;s=np.where(k,s,1);return un(np.where(k[:,None],(np.sin((1-u)*th)/s)[:,None]*a+(np.sin(u*th)/s)[:,None]*b,a+(b-a)*u[:,None]))
def reach(t,S,f,p,w0=10,w1=10): # the foot passes p (world) in frame f
    A=getattr(t,'A'+S);x=np.arange(len(t));w=np.where(x<f,ss(f-w0,f,x),1-ss(f,f+w1,x));setattr(t,'A'+S,A+(np.array(p,float)-A[f])*w[:,None]);return t
# ---- onto the joints
LO,HI=np.array([-3.3,-1.5,-.35,-2.35]),np.array([1.0,1.5,1.75,-.04])
def _f(a):
    cx,sx,cy,sy,cz,sz=math.cos(a[0]),math.sin(a[0]),math.cos(a[1]),math.sin(a[1]),math.cos(a[2]),math.sin(a[2]);ce,se=math.cos(a[3]),math.sin(a[3])
    # columns y and z of Rx Ry Rz
    yx,yy,yz=-cy*sz,cx*cz-sx*sy*sz,sx*cz+cx*sy*sz;zx,zy,zz=sy,-sx*cy,cx*cy
    return(-yx,-yy,-yz,-(yx*ce+zx*se),-(yy*ce+zy*se),-(yz*ce+zz*se))
def _ref(a,T,last,w=.06,n_=12):
    R=lambda a:np.array([p-o for p,o in zip(_f(a),T)]+([w*(x-y) for x,y in zip(a,last)] if last is not None else [0,0,0,0]));r=R(a);lam=1e-2
    for _ in range(n_):
        J=np.stack([(R(a+np.eye(4)[i]*1e-4)-r)/1e-4 for i in range(4)],1);n=np.clip(a-np.linalg.solve(J.T@J+lam*np.eye(4),J.T@r),LO,HI);rn=R(n)
        if rn@rn<r@r:
            d=abs(n-a).max();a,r,lam=n,rn,max(1e-6,lam*.3)
            if d<2e-3:break
        else:lam*=5
    return a
def arm_solve(U,F,q): # every frame has a few ways to hold the arm there; the chain of ways with the least jumps and the least error is taken
    V=np.array([q,1,1.]);T=[(*u,*f) for u,f in zip(U*V,F*V)];C=[]
    for u,f in zip(U*V,F*V):
        y=-u;z=f-(f@u)*u;nz=np.linalg.norm(z);e=-math.acos(max(-1,min(1,f@u)));S=[]
        if nz>1e-3:
            z/=nz;a=qe(m2q(np.stack([np.cross(y,z),y,z],-1)))
            for b in(np.array([*a,e]),np.array([a[0]+PI,PI-a[1],a[2]+PI,e])):b=b.copy();b[:3]-=2*PI*np.round((b[:3]-np.array([-1.1,0,.5]))/(2*PI));S.append(_ref(np.clip(b,LO,HI),(*u,*f),None))
        C.append(S)
    n=len(C)
    for rng in(range(n),range(n-1,-1,-1)):
        last=None
        for i in rng:
            c=[_ref(x,T[i],last) for x in ([last] if last is not None else C[i][:1] or [np.array([-.5,0,.3,-.6])])];last=c[0];C[i].append(last)
    er=[np.array([sum((p-o)**2 for p,o in zip(_f(a),T[i])) for a in C[i]]) for i in range(n)];cost=er[0]*3;B=[]
    for i in range(1,n):
        d=((np.array(C[i])[:,None]-np.array(C[i-1])[None])**2)@np.array([1,1,1,.6]);m=cost[None]+d*1.2+np.maximum(0,d-.35)*6;B.append(m.argmin(1));cost=m.min(1)+er[i]*3
    k=int(cost.argmin());o=[C[-1][k]]
    for i in range(n-2,-1,-1):k=int(B[i][k]);o.append(C[i][k])
    A=np.array(o[::-1])
    for _ in range(2): # settle between the neighbours
        M=smooth(A,1.2);A=np.array([_ref(A[i],T[i],M[i],.35,5) for i in range(n)])
    return A
def solve(t,dmin=1.89,gnd=True,asm=1.0):
    """-> rows for the game: x z yaw, hips from there, hips, waist..., right side, left side (51 numbers) and what was out of reach"""
    n=len(t);R=q2m(t.H);J={};up=np.zeros(n);P=np.array(t.P)
    for S,q in(('R',1),('L',-1)):J[S]=qr(t.H,np.array([q*.4,-.16,0]))
    for _ in range(8):  # no leg shorter than it folds: the hips go up over a foot that stands
        for S in'RL':
            A=getattr(t,'A'+S);v=P+J[S]-A;d=np.linalg.norm(v,axis=1);g=(A[:,1]<ANK+.05);need=np.where(g&(d<dmin),dmin-d,0)/np.maximum(.35,v[:,1]/np.maximum(d,1e-6));P[:,1]+=need
    P[:,1]=np.maximum(P[:,1],smooth(P[:,1],1.5)) if gnd else P[:,1]
    for _ in range(4):  # nor longer: down to the foot that stands
        for S in'RL':
            A=getattr(t,'A'+S);v=P+J[S]-A;d=np.linalg.norm(v,axis=1);g=(A[:,1]<ANK+.05);o=np.where(g&(d>2.77),d-2.77,0);P[:,1]-=o/np.maximum(.5,v[:,1]/d)
    L={};bad=0
    for S,q in(('R',1),('L',-1)):
        h=P+J[S];A=np.array(getattr(t,'A'+S));v=A-h;d=np.linalg.norm(v,axis=1);dc=np.clip(d,dmin,2.784);A=h+v*(dc/d)[:,None];bad=max(bad,float(np.max(np.where(getattr(t,'A'+S)[:,1]<ANK+.03,d-2.79,0))));e=un(v);k=getattr(t,'k'+S);k=un(k-(k*e).sum(-1,keepdims=True)*e)
        ca=np.clip((L1*L1+dc*dc-L2*L2)/(2*L1*dc),-1,1);th=e*ca[:,None]+k*np.sqrt(1-ca*ca)[:,None];kb=PI-np.arccos(np.clip((L1*L1+L2*L2-dc*dc)/(2*L1*L2),-1,1))
        y=-th;z=un(k-(k*th).sum(-1,keepdims=True)*th);M=np.stack([np.cross(y,z),y,z],-1);qt=m2q(M);L[S]=(qm(qc(t.H),qt),kb,qm(qc(qm(qt,ax('x',kb))),getattr(t,'q'+S)))
    from multiprocessing import Pool
    with Pool(2) as p:aR,aL=p.starmap(arm_solve,[(t.uR,t.fR,1),(t.uL,t.fL,-1)])
    if asm:aR=smooth(aR,asm);aL=smooth(aL,asm)
    f=qr(t.H,np.array([0,0,1.]));yw=np.unwrap(np.arctan2(f[:,0],f[:,2]));g=np.hypot(f[:,0],f[:,2])  # the place he stands on keeps still while he lies or turns over
    rows=[];pv={}
    def E(k,Q,i):e=qe(Q[i],pv.get(k,np.zeros(3)));pv[k]=e;return list(e)
    ya=yw.copy();last=yw[0]
    for i in range(n):
        if g[i]>.45:last=yw[i]
        ya[i]=last
    ya=smooth(ya[:,None],2)[:,0];H=qm(ax('y',-ya),t.H)
    for i in range(n):
        r=[P[i,0],P[i,2],ya[i],0,P[i,1]-HIPY,0,*E('H',H,i),*E('W',t.W,i),*E('C',t.C,i),*E('N',t.N,i),*E('D',t.D,i)]
        for S,q,a in(('R',1,aR),('L',-1,aL)):
            r+=[a[i,0],q*a[i,1],q*a[i,2],a[i,3],0,0];r+=E('t'+S,L[S][0],i);r+=[L[S][1][i],0,0];r+=E('f'+S,L[S][2],i)
        rows.append([round(float(v),4) for v in r])
    return rows,bad,P
