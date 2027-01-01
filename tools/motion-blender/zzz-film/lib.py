from mo import *
import json
def clip(n,a,b,mir=0,**k):
    t=human(n,a,b,**k);return t.mir() if mir else t
def face(t,f,yaw,x=0,z=0): # hips over (x,z) and his front to yaw in frame f
    o=np.array([t.P[f,0],0,t.P[f,2]]);return t.move(yaw-t.yaw(f),np.array([x,0,z])-o,o)
def aim(t,f,S,pt,d): # the kicking foot S is at pt in frame f and the leg goes the way d (x,z)
    A=getattr(t,'A'+S)[f];h=t.P[f];v=A-h;a=math.atan2(v[0],v[2]);b=math.atan2(d[0],d[1]);o=np.array([A[0],0,A[2]]);return t.move(b-a,np.array([pt[0],0,pt[2]])-o,o)
def flow(a,b,n,by='P',f=0,yaw=None): # b is put where a ends: over the same spot (hips, or a foot), turned the same way
    L=len(a)-n;k={'P':'P','R':'AR','L':'AL'}[by];o=getattr(b,k)[f];e=getattr(a,k)[L+f];b.move((a.yaw(L+f) if yaw is None else yaw)-b.yaw(f),np.array([e[0]-o[0],0,e[2]-o[2]]),np.array([o[0],0,o[2]]));return blend(a,b,n)
def hold(t,f,n,drift=.0): # the picture f stays n frames more, sinking on slowly
    x=np.concatenate([np.arange(f),f+drift*np.arange(n),np.arange(f,len(t))]);return t.at(x)
def foot(t,S,keys,flat=None): # (frame, w, (x,y,z), yaw, pitch) in the world
    x=np.arange(len(t));w=np.clip(curve([(k[0],k[1]) for k in keys],x)[:,0],0,1)*lead(keys,x);p=curve([(k[0],k[2]) for k in keys],x);A=getattr(t,'A'+S);setattr(t,'A'+S,A+(p-A)*w[:,None])
    if len(keys[0])>3:
        y=curve([(k[0],k[3]) for k in keys],x)[:,0];c=curve([(k[0],k[4] if len(k)>4 else 0) for k in keys],x)[:,0];q=qm(ax('y',y),ax('x',c));setattr(t,'q'+S,slerp(getattr(t,'q'+S),q,w))
    return t
def knee(t,S,keys):
    x=np.arange(len(t));w=np.clip(curve([(k[0],k[1]) for k in keys],x)[:,0],0,1)*lead(keys,x);k0=getattr(t,'k'+S);v=un(curve([(k[0],k[2]) for k in keys],x));setattr(t,'k'+S,vs(k0,v,w));return t
def pad(t,n):
    for k in KEYS:v=getattr(t,k);setattr(t,k,np.concatenate([v,np.repeat(v[-1:],max(0,n-len(v)),0)])[:n])
    return t
def still(t,f,n):return t.at(np.full(n,float(f)))
def save(A,E,ev,out,**k):
    n=max(len(A),len(E));pad(A,n);pad(E,n);a,x,PA=solve(A);e,y,PE=solve(E,1.7);print('n',n,'T',round((n-1)/60,2),'short legs',round(x,2),round(y,2));json.dump(dict(fps=60,T=(n-1)/60,ev=ev,A=a,E=e,**k),open(out,'w'));return PA,PE
def steer(t,keys): # the whole of him goes aside by (frame,(x,z)); feet that stood are set down anew by auto()
    return shift(t,[(f,(d[0],0,d[1])) for f,d in keys])
def go(t,f0,f1,p): # he ends up over p (x,z) in frame f1, the way there keeps its shape
    d=np.array(p,float)-t.P[f1,[0,2]];return steer(t,[(0,(0,0)),(f0,(0,0)),(f1,tuple(d)),(max(f1+1,len(t)),tuple(d))])
def path(t,w): # hips over these points (frame,(x,z)); before the first nothing changes
    k=[(0,(0,0))] if w[0][0]>0 else [];k+=[(f,tuple(np.array(p,float)-t.P[min(f,len(t)-1),[0,2]])) for f,p in w]
    if k[-1][0]<len(t)-1:k.append((len(t),k[-1][1]))
    return steer(t,k)
def nat(t,i,p=None): # where he is at frame i
    return(float(t.P[i,0]),float(t.P[i,2]))
def slide(t,keys): # he goes with both feet on the floor (no steps): (frame,(x,z)) offsets
    return steer(t,keys)
def last(t,n=12):return t.cut(len(t)-n,len(t))
def nudge(t,S,f0,f1,d,w=9): # the foot stands that much aside between these frames
    x=np.arange(len(t));k=ss(f0-w,f0,x)*(1-ss(f1,f1+w,x));A=getattr(t,'A'+S);setattr(t,'A'+S,A+np.array([d[0],0,d[1]])*k[:,None]);return t
def twist(t,keys): # the hips turn on the legs (world yaw)
    y=curve(keys,np.arange(len(t)))[:,0];t.H=qm(ax('y',y),t.H);return t
def _chest(t):return qm(qm(t.H,t.W),t.C)
def hand(t,S,keys,b=.88): # (frame, w, point, pole): the point b along the forearm is there (world); pole = where the elbow goes
    q=1 if S=='R' else -1;c=_chest(t);o=fk(t)['sh'+S];x=np.arange(len(t));w=np.clip(curve([(k[0],k[1]) for k in keys],x)[:,0],0,1)*lead(keys,x);p=curve([(k[0],k[2]) for k in keys],x);e=curve([(k[0],k[3]) for k in keys],x)
    v=p-o;d=np.linalg.norm(v,axis=1);dc=np.clip(d,abs(.8-b)+.15,.8+b-.01);n=v/d[:,None];h=un(e-(e*n).sum(-1,keepdims=True)*n);ca=np.clip((.64+dc*dc-b*b)/(1.6*dc),-1,1);el=.8*(n*ca[:,None]+h*np.sqrt(1-ca*ca)[:,None]);f=un(n*dc[:,None]-el);u=un(el)
    setattr(t,'u'+S,vs(getattr(t,'u'+S),qr(qc(c),u),w));setattr(t,'f'+S,vs(getattr(t,'f'+S),qr(qc(c),f),w));return t
def armw(t,S,keys): # like arm(), ways in the world
    c=_chest(t);x=np.arange(len(t));w=np.clip(curve([(k[0],k[1]) for k in keys],x)[:,0],0,1)*lead(keys,x);f=np.array([k[0] for k in keys],float);i=np.clip(np.searchsorted(f,x,'right')-1,0,len(f)-2);u=np.clip((x-f[i])/(f[i+1]-f[i]),0,1);u=u*u*(3-2*u)
    for j,n in((2,'u'),(3,'f')):v=np.array([un(np.array(k[j],float)) for k in keys]);g=vs(v[i],v[i+1],u);setattr(t,n+S,vs(getattr(t,n+S),qr(qc(c),g),w))
    return t
def swirl(t,f0,f1,ang): # all of him comes round by so much more on the way, about his own hips
    q=ax('y',ang*ss(f0,f1,np.arange(len(t))));o=np.array(t.P)*[1,0,1]
    for k in('H','qR','qL'):setattr(t,k,qm(q,getattr(t,k)))
    for k in('kR','kL'):setattr(t,k,qr(q,getattr(t,k)))
    for k in('AR','AL'):setattr(t,k,qr(q,getattr(t,k)-o)+o)
    return t
wrap=lambda a:(a+PI)%(2*PI)-PI
