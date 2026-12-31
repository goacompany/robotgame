# blade held on its way through the other body, measured on the robots as they stand in the game: in and out along the blade; the last one in a plane through the waist
import sys,json,os;sys.path.insert(0,'/home/user/robotgame/tools/motion-blender')
import numpy as np, duel as D
src=open('d.py').read().split('if sys.argv[1]')[0];exec(src.replace('os.path.abspath(__file__)','"/tmp/claude-0/s/348376429559/scratchpad/duel/d.py"'))
def js(s):
    f=B+'/%d.job'%int(time.time()*1e4);open(f+'.t','w').write(json.dumps(dict(clips=s)));os.rename(f+'.t',f)
    while not os.path.exists(f+'.done'):time.sleep(.1)
    r=open(f+'.done').read()[9:];os.remove(f+'.done');return r
def measure(FR):
    b='''(()=>{window.__D=JSON.parse(window.__dj);const D=window.__D,U=window.__du,F=FIGHTERS[0],E=FIGHTERS[1],s=F.H.HSC,B=window.__b0,o=[];const I=new THREE.Matrix4().makeRotationY(B.f).setPosition(B.p.x,F.P.pos.y,B.p.z);I.multiply(new THREE.Matrix4().makeScale(s,s,s));I.invert();const m=X=>new THREE.Matrix4().multiplyMatrices(I,X.matrixWorld).elements.slice();
    for(const i of %s){for(let k=0;k<2;k++){U.put(F,D.A,i/60,1/60);U.put(E,D.E,i/60,1/60)}o.push([m(F.H.bn.chest),m(F.H.bn.sh[1]),m(F.H.bn.sh[-1]),m(E.H.bn.waist),m(E.H.bn.hips)])}window.__o=JSON.stringify(o);0})()'''%json.dumps(FR)
    js('window.__dj='+json.dumps(json.dumps(d))+';window.__o="";0');return [[np.array(m).reshape(4,4).T for m in r] for r in json.loads(js(b))]
lerpt=lambda T,t:float(np.interp(t,[a[0] for a in T],[a[1] for a in T]))
sm=lambda u:u*u*(3-2*u)
def ease(T,t):
    for (a,p),(b,q) in zip(T,T[1:]):
        if t<=b:return p+(q-p)*sm(max(0,(t-a)/(b-a)))
    return T[-1][1]
d=json.load(open('d.json'));n=lambda v:v/np.linalg.norm(v)
def stab(t,W,Hp):
    M=W[:3,:3]/np.linalg.norm(W[:3,0]);e=(W@np.array([.05,.08,.42,1]))[:3];w=n(np.array([-.06,-.12,1.]));return e+w*ease([(1.30,-.45),(1.3667,0),(1.45,.80),(1.60,.85),(1.80,-.08),(1.88,-.4)],t),w
def slic(t,W,Hp):
    u=(t-4.30)/(4.50-4.30);u=min(1.15,max(-.15,u));a=.35-.95*u;w=np.array([np.sin(a),0.0,np.cos(a)]);c=SL;return np.array([1.45-2.9*u,c[1],c[2]+.62]),w
SL=None;PV={}
def exp(v):
    a=np.linalg.norm(v)
    if a<1e-9:return np.eye(3)
    k=v/a;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def aa(R):
    a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1));return np.zeros(3) if a<1e-6 else a/(2*np.sin(a))*np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
def eul(R):return np.array([np.arctan2(-R[1,2],R[2,2]),np.arcsin(np.clip(R[0,2],-1,1)),np.arctan2(-R[0,1],R[0,0])])
WIN=[('L',36,-1,1.18,1.325,1.86,2.02,stab),('R',21,1,4.20,4.30,4.50,4.64,slic)]
orig=[list(r) for r in d['A']]
for it in range(3):
    FR=[i for w in WIN for i in range(int(w[3]*60)+1,int(w[6]*60)+1)];MS=dict(zip(FR,measure(FR)));SL=(MS[264][3]@np.array([0,.02,0,1]))[:3]
    for S,ix,q,a0,a1,b0,b1,fn in WIN:
        last=None;err=[]
        for i in range(int(a0*60)+1,int(b1*60)+1):
            t=i/60;C,sR,sL,W,Hp=MS[i];M=C[:3,:3];sh=(sR if q>0 else sL)[:3,3];tip,w=fn(t,W,Hp);o=np.array([orig[i][ix],orig[i][ix+1],orig[i][ix+2],orig[i][ix+3]])
            if last is None:last=o
            def pts(a):
                A=M@D.rot(a[:3]);el=sh+A@np.array([0,-.8,0]);F=A@D.rot((a[3],0,0));return el+F@np.array([.25*q,-2.45,0]),el+F@np.array([.25*q,-1.2,0])
            def res(a):
                p,k=pts(a);return np.concatenate([3*(p-tip),3*(k-(tip-1.25*w)),.03*(a-last)])
            a=last.copy();lam=1e-2;r=res(a)
            for _ in range(80):
                J=np.stack([(res(a+np.eye(4)[k]*1e-4)-r)/1e-4 for k in range(4)],1);nn=a-np.linalg.solve(J.T@J+lam*np.eye(4),J.T@r);nn[3]=min(-.04,max(-2.35,nn[3]));rn=res(nn)
                if rn@rn<r@r:a,r,lam=nn,rn,max(1e-6,lam*.4)
                else:lam*=4
            last=a;p,k=pts(a);u=sm(min(1,max(0,(t-a0)/(a1-a0)),))*sm(min(1,max(0,(b1-t)/(b1-b0))))
            if a1<=t<=b0:err.append((round(t,2),round(float(np.linalg.norm(p-tip)),2),round(float(np.linalg.norm(k-tip+1.25*w)),2),(sh-tip+2.45*w).round(2).tolist()))
            Ro,Ra=D.rot(o[:3]),D.rot(a[:3]);e=aa(Ro.T@Ra)*u;Rm=Ro@exp(e);v=eul(Rm);v=v+2*np.pi*np.round((prv-v)/(2*np.pi)) if (prv:=PV.get((S,i-1))) is not None else v;PV[S,i]=v;d['A'][i][ix:ix+4]=[*map(float,v),float(o[3]+(a[3]-o[3])*u)]
        print('  ',S,err[::3])
    print(it,'waist',SL.round(2),*err[:0])
    if it==2:
        for S,ix,q,a0,a1,b0,b1,fn in WIN:pass
    E_=err
    for S in ():pass

    if it==0:pass
json.dump(d,open('d.json','w'),separators=(',',':'))
