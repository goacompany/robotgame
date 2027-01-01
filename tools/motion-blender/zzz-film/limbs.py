# ankles that bend only as far as an ankle can (the heel comes up, the knee follows the foot), wrists that lag and give, hands that open
from lib import *
BALL=np.array([0,-.13,.52]);D=math.radians
def shin(t,S,o): # frame of the shin: hinge across, up to the knee
    k=un(o['kn'+S]-o['an'+S]);e=un(o['an'+S]-o['hp'+S]);p=getattr(t,'k'+S);p=un(p-(p*e).sum(-1,keepdims=True)*e);th=un(o['kn'+S]-o['hp'+S]);y=-th;z=un(p-(p*th).sum(-1,keepdims=True)*th);x=np.cross(y,z);z=un(np.cross(x,k));return np.stack([x,k,z],-1)
def angles(M,q): # foot in the shin: turn (about the shin), pitch (+ toes down), roll
    r=np.einsum('nji,njk->nik',M,q2m(q));z=r[...,2];y=r[...,1];return np.arctan2(z[:,0],np.hypot(z[:,1],z[:,2])),np.arctan2(-z[:,1],z[:,2]),np.arcsin(np.clip(y[:,0],-1,1))
def build(M,tw,pi,ro):
    z=np.stack([np.sin(tw),-np.cos(tw)*np.sin(pi),np.cos(tw)*np.cos(pi)],-1);yx=np.sin(ro);y0=np.stack([yx,np.cos(pi),np.sin(pi)],-1);x=un(np.cross(y0,z));y=np.cross(z,x);R=np.stack([x,y,z],-1);return m2q(np.einsum('nij,njk->nik',M,R))
def soft(a,lo,hi,s=D(6)):
    a=np.where(a>hi-s,hi-s+2*s*np.tanh((a-hi+s)/(2*s))*.5*2/2,a);return np.where(a<lo+s,lo+s+s*np.tanh((a-lo-s)/s),a)
def feet(t,dors=34,it=10,dmin=1.9):
    n=len(t);K=('P','AR','AL','qR','qL','kR','kL');Z={k:np.array(getattr(t,k)) for k in K};lim={S:np.full(n,D(dors)) for S in'RL'}
    for r in range(6):
        for k in K:setattr(t,k,np.array(Z[k]))
        _feet(t,lim,it);o=fk(t);bad=0
        for S in'RL':
            A=getattr(t,'A'+S);need=np.maximum(0,dmin+.02-np.linalg.norm(A-o['hp'+S],axis=1))*((A+qr(getattr(t,'q'+S),np.tile(BALL,(n,1))))[:,1]<.5);bad=max(bad,need.max());w=np.array([need[max(0,i-3):i+4].max() for i in range(n)]);lim[S]=np.minimum(D(64),lim[S]+smooth(np.where(w>.005,D(5)+w*.8,0),2))
        if bad<.01:break
    for _ in range(4): # what is still missing: he stands up a little
        o=fk(t);up=np.zeros(n)
        for S in'RL':
            A=getattr(t,'A'+S);v=o['hp'+S]-A;d=np.linalg.norm(v,axis=1);g=np.maximum(0,dmin+.01-d)*((A+qr(getattr(t,'q'+S),np.tile(BALL,(n,1))))[:,1]<.5);h=ss(.5,.8,v[:,1]/d);up=np.maximum(up,g*h)
            p=un(-v*[1,0,1]+1e-6);m=np.array([(g*(1-h))[max(0,i-2):i+3].max() for i in range(n)]);setattr(t,'A'+S,A+p*smooth(m,2)[:,None]*1.1) # sits low: the foot goes out instead
        m=np.array([up[max(0,i-2):i+3].max() for i in range(n)]);t.P=t.P+np.stack([0*m,smooth(m,2),0*m],-1)
    y=(t.P-Z['P'])[:,1];print('hips up',round(float(y.max()),2),int(y.argmax()),'over .2:',[int(f) for f in np.where(y>.2)[0]][::6]);return t
def _feet(t,lim,it):
    n=len(t)
    for S in'RL':
        dors=lim[S]
        for j in range(it):
            o=fk(t);M=shin(t,S,o);q=getattr(t,'q'+S);A=getattr(t,'A'+S);tw,pi,ro=angles(M,q)
            # the knee goes over the foot, as far as a hip lets it
            if j<5:
                ex=np.where(abs(tw)>1.5,0,np.sign(tw)*np.maximum(0,abs(tw)-D(8)))*np.clip((o['hp'+S]-A)[:,1]/1.2,0,1);ex=smooth(np.clip(ex,-D(14),D(14)),2.5)*.5;e=un(A-o['hp'+S]);k=getattr(t,'k'+S);k=un(k-(k*e).sum(-1,keepdims=True)*e);c,s=np.cos(-ex)[:,None],np.sin(-ex)[:,None];setattr(t,'k'+S,un(k*c+np.cross(e,k)*s));o=fk(t);M=shin(t,S,o);tw,pi,ro=angles(M,q)
            Q=build(M,soft(np.where(abs(tw)>2.6,0,tw),-D(18),D(18)),soft(pi,-dors,D(48)),soft(ro,-D(15),D(15)))
            Q=slerp(q,Q,np.full(n,.7));Q=slerp(Q,qs(Q,1.3),np.full(n,.8))
            low=(A+qr(q,np.tile(BALL,(n,1))))[:,1];w=np.clip(1-(low-.03)/.25,0,1);w=(w*w*(3-2*w))[:,None]   # near the road he turns on the ball of the foot, in the air at the ankle
            b0=qr(q,np.tile(BALL,(n,1)));b1=qr(Q,np.tile(BALL,(n,1)));A2=A+(b0-b1)*w
            y=np.min([(A2+qr(Q,np.tile(np.array(p),(n,1))))[:,1] for p in((.22,-.13,.72),(-.22,-.13,.72),(.2,-.13,-.34),(-.2,-.13,-.34))],axis=0);A2[:,1]+=np.maximum(0,-y)
            setattr(t,'q'+S,Q);setattr(t,'A'+S,A2)
    return t
def report(t):
    for S in'RL':
        o=fk(t);tw,pi,ro=[np.degrees(v) for v in angles(shin(t,S,o),getattr(t,'q'+S))];print(S,'turn',np.percentile(tw,[1,50,99]).round(),'pitch',np.percentile(pi,[1,50,99]).round(),'roll',np.percentile(ro,[1,50,99]).round())
def rot(a): # shortest turn as vector <-> quaternion
    a=np.where(a[:,:1]<0,-a,a);v=a[:,1:];n=np.linalg.norm(v,axis=1,keepdims=True);return v/np.maximum(n,1e-9)*2*np.arctan2(n,a[:,:1])
def vq(v):n=np.linalg.norm(v,axis=1,keepdims=True);return np.concatenate([np.cos(n/2),v/np.maximum(n,1e-9)*np.sin(n/2)],1)
def hands(t,rows,blade,op): # op: (frame, 0 fist .. 1 open)
    n=len(t);c=qm(qm(t.H,t.W),t.C);R=np.array(rows);x=np.arange(n);o=fk(t);O=np.array([v for v in[[1 if any(a<=f<b for a,b in op) else 0][0] for f in x]],float);out=[]
    for S,i,s in(('R',21,1),('L',36,-1)):
        Q=cont(qm(c,qm(eu(R[:,i:i+3]),ax('x',R[:,i+3]))))      # forearm in the world
        L=np.array(Q)
        for f in range(1,n):L[f]=un(slerp(L[f-1:f],Q[f:f+1],np.array([.30 if blade else .24])))[0]  # the hand comes after the arm
        v=rot(qm(qc(Q),qs(L,1.)));v*=np.array([1,.45,.8]);m=D(20 if blade else 34);l=np.linalg.norm(v,axis=1,keepdims=True);v=v/np.maximum(l,1e-6)*m*np.tanh(l*.85/m)
        rest=np.stack([0*x+.0,0*x,s*(D(5)+D(13)*smooth(O,3))],-1);v=smooth(v+rest,1.);q=vq(v)
        # a hand that comes down on the road: palm down, fingers ahead and outwards
        h=o['ha'+S];fd=qr(Q,np.tile(np.array([0,-1.,0]),(n,1)));g=np.clip(1-(h[:,1]-.35)/.6,0,1)*O;g=smooth(g*g*(3-2*g),2)
        if g.max()>.05:
            a=un(fd*[1,0,1]);d=un(a*np.cos(.3)+np.array([0,-math.sin(.12),0]));Y=-d;X=np.array([0,s*1.,0])-Y*(s*Y[:,1:2]);X=un(X);Z=np.cross(X,Y);P=m2q(np.stack([X,Y,Z],-1));r=rot(qm(qc(Q),P));l=np.linalg.norm(r,axis=1,keepdims=True);r=r/np.maximum(l,1e-6)*np.minimum(l,1.5);q=slerp(q,vq(r),g)
        out.append((q,O))
    pv=[np.zeros(3),np.zeros(3)]
    for f in range(n):
        for j,(q,O_) in enumerate(out):e=qe(q[f],pv[j]);pv[j]=e;rows[f]+=[round(float(v),4) for v in e]+[float(O_[f])]
    return rows

def elbows(t,lim=-.22): # no raised upper arm far behind the chest, no arm straight as a stick, the elbow pit forward and up (back of the hand up)
    n=len(t)
    for S,q in(('R',1),('L',-1)):
        V=np.array([q,1,1.]);u=getattr(t,'u'+S)*V;f=getattr(t,'f'+S)*V;u0=u
        m=np.where(u[:,1]>-.75,lim,lim-(-.75-u[:,1])*2.5);z=np.maximum(0,m-u[:,2]);z=smooth(z,1.5);u=un(u+np.array([0,0,1.])*z[:,None]+np.array([0,-.25,0])*z[:,None]);f=un(f+(u-u0))
        an=np.degrees(np.arccos(np.clip((u*f).sum(1),-1,1)));w=1-ss(20,42,an)
        d=np.array([-.25,.55,.8])+0*u;d=un(d-(d*u).sum(-1,keepdims=True)*u);g=D(24);mid=un(u+f);d=un(d-(d*mid).sum(-1,keepdims=True)*mid)
        w=smooth(w,1.5);u2=un(mid*math.cos(g/2)-d*math.sin(g/2));f2=un(mid*math.cos(g/2)+d*math.sin(g/2));setattr(t,'u'+S,vs(u,u2,w)*V);setattr(t,'f'+S,vs(f,f2,w)*V)
    return t
