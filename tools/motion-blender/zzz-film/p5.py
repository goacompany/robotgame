from lib import *
import p1,p2,p3,p4
from tidy import wings
G=p1.G1
def groggy(e,end,to,yaw0,yaw1,T): # reels about with loose arms, comes round to yaw1 at `to` in frame end
    i=len(e)-8;st=clip('104_13',44,132);m=end-i;st=st.warp([(0,0),(m*.24/60,14),(m*.5/60,38),(m*.8/60,66),(m/60,82),((m+T)/60,87)]);e=flow(e,st,8,yaw=yaw0);n=len(e);x=np.arange(n)
    t=(yaw1-yaw0)*ss(i+4,end-4,x);o=np.array(e.P)
    q=ax('y',t)
    for k in('H','qR','qL'):setattr(e,k,qm(q,getattr(e,k)))
    for k in('kR','kL'):setattr(e,k,qr(q,getattr(e,k)))
    b=np.array([e.P[i,0],0,e.P[i,2]])
    for k in('AR','AL'):setattr(e,k,qr(q,getattr(e,k)-o*[1,0,1])+o*[1,0,1])
    p=np.array(to,float);path(e,[(i,nat(e,i)),((i+end)//2,tuple((np.array(nat(e,i))+p)/2)),(end,to),(n-1,to)])
    turn(e,'D',[(0,(0,0,0)),(i,(0,0,0)),(i+10,(.4,0,.15)),((i+end)//2,(.3,0,-.2)),(end,(.5,0,.2)),(n,(.5,0,.2))]);return e
def force(s,C,d,S,X):  # C: the foot Gladion turns on; S: sweep, X: heel from above
    u=np.array([math.sin(d),math.cos(d)]);p=np.array(C)+u*3.25;v=d-PI/2-.1;e=groggy(s,S-3,tuple(p),s.yaw(-1),v,4)
    for Sd in'RL':arm(e,Sd,[(0,0,(.9,-.6,0),(.5,-.8,.3)),(S-34,0,(.9,-.6,0),(.5,-.8,.3)),(S-24,.8,(.9,-.5,.1),(.75,-.6,.3)),(S-4,.8,(.85,-.6,.1),(.65,-.7,.3)),(len(e),.8,(.85,-.6,.1),(.65,-.7,.3))])
    lt=np.array([math.cos(v),-math.sin(v)]);fv=np.array([math.sin(v),math.cos(v)]);pr=p+lt*.5-fv*.25;pl=p-lt*.55+fv*.3;foot(e,'R',[(0,0,(pr[0],ANK,pr[1]),v+.3),(S-26,0,(pr[0],ANK,pr[1]),v+.3),(S-16,1,(pr[0],ANK,pr[1]),v+.3),(len(e),1,(pr[0],ANK,pr[1]),v+.3)]);foot(e,'L',[(0,0,(pl[0],ANK,pl[1]),v-.3),(S-30,0,(pl[0],ANK,pl[1]),v-.3),(S-20,1,(pl[0],ANK,pl[1]),v-.3),(len(e),1,(pl[0],ANK,pl[1]),v-.3)])
    e=e.cut(0,S+2);k=X-S;f=clip('90_18',42,120);f=f.warp([(0,0),(k*.35/60,9),(k*.8/60,15),(k/60,19),(k/60+.07,24),(k/60+.5,40),(k/60+1.1,60)]);e=flow(e,f,3,yaw=v);n=len(e);x=np.arange(n);i=S-1
    path(e,[(i,nat(e,i)),(X,(p[0]-.1*u[0],p[1]-.1*u[1])),(n-1,(p[0],p[1]))]);h=curve([(0,0),(S,0),(S+k*.45,1.15),(X-3,1.25),(X,1.0),(X+4,0),(X+9,.25),(X+15,0),(n,0)],x);sh=np.stack([0*x,h[:,0],0*x],-1);e.P=e.P+sh;e.AR=e.AR+sh;e.AL=e.AL+sh
    sw=curve([(0,0),(S-1,0),(S+5,1.5),(S+14,1.3),(X,.3),(n,0)],x)*np.array([-math.cos(d),0,math.sin(d)]);e.AR=e.AR+sw;e.AL=e.AL+sw;e.P=e.P+sw*.15
    for Sd in'RL':
        w=(.5,.9,.2) if Sd=='R' else (.25,.95,.35);arm(e,Sd,[(S-4,0,w,w),(S+4,1,w,(.3,1,.4) if Sd=='R' else (-.2,1,.5)),(X-2,1,(.4,.9,.2),(.1,1,.3)),(X+4,1,(.4,.7,.7) if Sd=='R' else (.3,.95,.15),(.0,.8,.8) if Sd=='R' else (.05,.95,.4)),(X+16,1,(.7,.8,.1),(.5,.95,.0)),(n,1,(.75,.75,-.1),(.55,.9,-.1))])
    hd=np.array([math.cos(d),0,-math.sin(d)]);uw=np.array([u[0],0,u[1]]);armw(e,'L',[(S+3,0,hd+[0,.4,0],hd+[0,.5,0]),(X-8,1,hd*.9+uw*.15+[0,.35,0],hd+uw*.2+[0,.5,0]),(X+1,1,hd+uw*.3+[0,.25,0],hd*.95+uw*.3+[0,.5,0]),(X+8,1,hd+uw*.3+[0,.2,0],hd*.95+uw*.25+[0,.45,0]),(X+15,0,hd+[0,.1,0],hd+[0,.1,0])])
    turn(e,'W',[(S,(0,0,0)),(S+10,(.2,0,0)),(X-1,(.1,0,0)),(X+3,(.7,0,0)),(X+12,(.15,0,0)),(n,(0,0,0))]);turn(e,'D',[(S,(0,0,0)),(X,(.0,0,0)),(X+3,(.6,0,0)),(X+14,(0,0,0)),(n,(0,.3,0))])
    slump(e,X,n);clear(e,S+3,X+2,1.5,dict(knR=.3,knL=.3));return e
def slump(e,X,n): # he comes to lie on the road: seat down, back against his own rear wheels, heels and hands on the ground
    x=np.arange(n);w=ss(X+1,X+9,x);e.P[:,1]=e.P[:,1]*(1-w)+(.45+curve([(0,.4),(X+4,.4),(X+9,.14),(X+14,.16),(X+21,0),(n,0)],x)[:,0])*w
    turn(e,'H',[(X,(0,0,0)),(X+5,(.25,0,0)),(X+12,(.56,0,0)),(X+20,(.64,0,0)),(n-16,(.68,0,0)),(n,(.72,0,0))]);turn(e,'W',[(X+4,(0,0,0)),(X+14,(.2,0,0)),(n,(.16,0,0))]);turn(e,'D',[(X+4,(0,0,0)),(X+10,(-.3,0,0)),(X+18,(.3,.1,0)),(n,(.42,.1,.1))])
    c=qm(qm(e.H,e.W),e.C);o=fk(e);P=e.P[n-1];r=qr(c[-1:],np.array([1.,0,0]))[0]*[1,0,1];r=un(r);b=(P-o['neck'][n-1])*[1,0,1];b=un(b)
    for S,q in(('R',1),('L',-1)):
        d=un(b+r*q*.34);a=math.atan2(d[0],d[2]);g=P*[1,0,1]+d*1.95+r*q*.2+[0,ANK,0];foot(e,S,[(X+1,0,tuple(g+[0,.7,0]),a,-.3),(X+7,.7,tuple(g+[0,.5,0]),a,-.3),(X+14,1,tuple(g+[0,.25,0]),a,-.45),(n,1,tuple(g+[0,.3,0]),a,-.5)]);knee(e,S,[(X+1,0,(0,1,0)),(X+10,1,tuple(np.array([0,1,0])+r*q*.25)),(n,1,tuple(np.array([0,1,0])+r*q*.25))])
        D=np.array([0,1.,0]);armw(e,S,[(X+6,0,r*q+D*.2+b*.2,r*q+D*.5+b*.2),(X+13,1,r*q+D*.05+b*.35,r*q+D*.25+b*.4),(X+21,1,r*q-D*.5+b*.45,r*q*.9-D*.55+b*.5),(n,1,r*q-D*.52+b*.45,r*q*.85-D*.6+b*.55)])
def gladion(s,C,d,S,X,e):
    a=s;i=len(a)-8;C=np.array([C[0],0,C[1]]);f=np.array([math.sin(d),0,math.cos(d)]);r=np.array([math.cos(d),0,-math.sin(d)]);s0=S-22
    tu=clip('135_06',231,262);tu=tu.warp([(0,0),(.12,10),(.34,28)]);a=flow(a,tu,8);L=len(a)-6;ru=clip('16_35',18,80);m=s0-L;ru=ru.warp([(0,0),(m/60,56),(m/60+.1,61)]);a=flow(a,ru,7,yaw=d);q=C-f*.6;path(a,[(i,nat(a,i)),(L,nat(a,L)),(s0,(q[0],q[2])),(len(a)-1,(q[0]+.3*f[0],q[2]+.3*f[2]))]);turn(a,'W',[(i,(0,0,0)),(L,(.2,0,0)),(L+8,(.5,0,0)),(s0,(.4,.3,0)),(len(a),(.4,.3,0))])
    a=pad(a,s0+5);n=X-s0+75;x=np.arange(n)*1.;t=still(a,s0,n);k=S-s0;K=X-s0   # authored on his standing foot
    th=curve([(0,d+.5),(6,d-.9),(14,d-3.4),(k,d-2*PI),(k+6,d-2*PI-1.0),(k+13,d-2*PI-.75),(K-8,d-2*PI-.25),(K,d-2*PI),(n,d-2*PI)],x)[:,0];lg=np.stack([np.sin(th),0*x,np.cos(th)],-1)
    R=curve([(0,-.5),(7,.5),(k+5,.5),(k+16,.25),(K-7,.1),(K,.7),(K+6,.85),(n,.8)],x);y=curve([(0,2.5),(7,1.85),(k+3,1.82),(k+14,2.45),(K-8,2.95),(K-3,2.8),(K,2.6),(K+5,2.3),(K+28,2.45),(n,2.47)],x)[:,0];t.P=C+lg*R;t.P[:,1]=y
    by=curve([(0,d),(6,d-1.0),(14,d-3.5),(k,d-2*PI-.35),(k+6,d-2*PI-1.2),(k+14,d-2*PI-.7),(K-7,d-2*PI+.25),(K,d-2*PI+.05),(n,d-2*PI+.1)],x)[:,0]
    t.H=qm(ax('y',by),qm(ax('x',curve([(0,.2),(8,.35),(k+4,.3),(k+14,.15),(K-7,-.5),(K,-.35),(K+6,-.3),(K+30,-.35),(n,-.35)],x)[:,0]),ax('z',curve([(0,0),(8,.25),(k+4,.3),(k+14,.1),(K-7,0),(n,0)],x)[:,0])))
    t.AL=np.tile(C+np.array([0,ANK,0]),(n,1));t.qL=ax('y',curve([(0,d+.3),(6,d-.6),(14,d-3.0),(k,d-5.4),(k+8,d-6.4),(k+14,d-2*PI-.5),(n,d-2*PI-.5)],x)[:,0]);t.kL=un(np.stack([np.sin(by-.5),0*x+.25,np.cos(by-.5)],-1))
    o=fk(e);T=o['belly'][X]-np.array([0,0,0]);T=T+np.array([0,.1,0]);hp=t.P
    up=hp+f*1.5+np.array([0,1.95,0])+r*.5;out=hp+lg*2.3;out[:,1]=.32;fr=hp+f*1.9-r*.5+np.array([0,.3,0])
    w1=ss(k+5,k+15,x)[:,None];w2=ss(k+12,K-8,x)[:,None];Ar=out*(1-w1)+fr*w1;Ar=Ar*(1-w2)+up*w2;w3=(np.clip((x-(K-6))/6,0,1)**1.6)[:,None];g=o['belly'][np.clip((s0+x).astype(int),0,len(e)-1)]+np.array([0,.34,0])-f*.3;mid=hp+f*2.5+np.array([0,.9,0]);b=(1-w3)**2*up+2*(1-w3)*w3*mid+w3**2*g;t.AR=np.where(x[:,None]<K-6,Ar,b)
    en=ss(0,7,x)[:,None];t.AR=t.AR*en+(hp-f*.9+r*.4+np.array([0,-1.6,0]))*(1-en);t.AR[:,1]=np.maximum(t.AR[:,1],ANK)
    dr=un(t.AR-(t.P+qr(t.H,np.array([.4,-.16,0]))));t.kR=un(np.where((x<k+10)[:,None],np.array([0,1.,0]),-f*.6-r*.0+np.array([0,.8,0]))*1.+0);bk=qr(t.H,np.array([0,0,1.]));w=ss(k+6,k+16,x)[:,None];rx=qr(t.H,np.array([1.,0,0]));bk=un(np.cross(dr,rx));t.kR=un(np.array([0,1.,0])*(1-w)+bk*w+1e-3)
    bu=curve([(0,0),(K-3,0),(K+2,1),(K+5,1),(K+14,.0),(n,0)],x);t.kR=un(t.kR-r*.3*bu+np.array([0,.3,0])*bu)
    sole=un(np.cross(dr,np.cross(np.array([0,1.,0]),dr)));z=un(np.cross(dr,np.cross(np.where((x<k+10)[:,None],lg*0+np.array([0,1.,0]),bk),dr)));
    Y=-dr;Z=un(z-(z*Y).sum(-1,keepdims=True)*Y);M=np.stack([np.cross(Y,Z),Y,Z],-1);t.qR=slerp(m2q(M),qm(ax('y',by+.1),ax('x',0*x+.12)),ss(K-4,K+1,x))
    t.W=eu(curve([(0,(.3,.2,0)),(8,(.35,-.3,0)),(k,(.3,-.3,0)),(k+12,(.1,.2,0)),(K-7,(-.35,.1,0)),(K,(.0,-.1,0)),(K+8,(.1,-.1,0)),(K+30,(.05,-.1,0)),(n,(.05,-.1,0))],x));t.C=eu(curve([(0,(.1,.2,0)),(8,(.2,-.3,0)),(k,(.1,-.2,0)),(k+12,(0,.2,0)),(K-7,(-.2,0,0)),(K,(.1,-.1,0)),(K+20,(.3,-.1,0)),(n,(.3,-.1,0))],x));t.N=eu(curve([(0,(0,0,0)),(n,(0,0,0))],x));t.D=eu(curve([(0,(-.2,0,0)),(k,(-.3,.2,0)),(K-7,(.3,0,0)),(K,(0,0,0)),(n,(.05,0,0))],x))
    arm(t,'R',[(0,1,(.9,-.3,-.3),(.8,-.2,-.4)),(6,1,(.45,-.6,.6),(-.4,-.1,.9)),(14,1,(.8,.1,-.5),(.6,.3,-.7)),(k-3,1,(.7,.1,-.7),(.5,.4,-.75)),(k+10,1,(.5,-.5,.7),(-.4,.1,.9)),(k+19,1,(.7,.0,-.5),(.6,.4,-.6)),(K-7,1,(.9,.15,-.5),(.8,.3,-.5)),(K,1,(.88,-.3,-.25),(.85,-.05,.3)),(K+10,1,(.85,-.4,-.1),(.8,-.1,.45)),(n,1,(.75,-.62,.0),(.65,-.4,.6))]);arm(t,'L',[(0,1,(.9,-.3,-.3),(.8,-.2,-.4)),(8,1,(.8,-.4,-.3),(.7,-.5,-.4)),(k,1,(.8,-.4,-.35),(.7,-.45,-.45)),(k+14,1,(.9,-.1,.1),(.8,.1,.4)),(K-7,1,(.9,.2,.3),(.6,.6,.5)),(K,1,(.9,.1,.1),(.7,.5,.3)),(K+10,1,(.85,-.2,.4),(.4,.3,.9)),(n,1,(.7,-.4,.6),(-.2,.1,1))])
    return blend(a,t,5)
def piece(a,e,S=92,X=124):
    c=(-1.5,6.9);p=nat(a,len(a)-1);d=math.atan2(c[0]-p[0],c[1]-p[1]);e=force(e,c,d,S,X);return gladion(a,c,d,S,X,e),e,(S,X)
