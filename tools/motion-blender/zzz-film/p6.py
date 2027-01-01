from lib import *
import p1
def gladion(X,n=190):  # X: the blade is in his middle; he comes from -z, goes by on the side x<0 and stops behind
    st=clip('135_01',2516,2540);face(st,0,0,-2.1,-8.2);f=qr(st.H[0],np.array([0,0,1.]));v=st.AR[0]-st.AL[0];a0=math.atan2(v[0],v[2]);st.move(-a0);st=still(st,5,40);x=np.arange(40);st.P[:,0]+=-2.1-st.P[0,0];sink(st,[(0,-.1),(25,-.3),(40,-.35)])
    turn(st,'W',[(0,(.3,.3,0)),(40,(.5,.45,0))]);turn(st,'D',[(0,(0,0,0)),(40,(-.2,-.2,0))])
    m=X-30;ru=clip('16_35',23,80);ru=ru.warp([(0,0),(m*.35/60,14),(m/60,50),(m/60+.1,56)]);a=flow(st.cut(0,36),ru,7,yaw=0);sink(a,[(29,0),(40,-.35),(len(a),-.4)]);turn(a,'W',[(29,(0,0,0)),(38,(.55,.3,0)),(X-4,(.45,.5,0)),(len(a),(.3,.5,0))])
    lu=clip('135_09',248,300);lu=lu.warp([(0,0),(.16,18),(.3,36),(.5,44),(.7,46)]);L=X-4;a=a.cut(0,L+6);a=flow(a,lu,6,yaw=0);pad(a,n);x=np.arange(n)
    path(a,[(29,nat(a,29)),(X,(-4.85,-.9)),(X+14,(-4.2,3.6)),(X+34,(-3.6,5.3)),(n-1,(-3.6,5.5))])
    w=ss(X+4,X+18,x)[:,None];o=a.P;g=np.stack([0*x+.75,0*x+ANK,0*x+1.75],-1)+o*[1,0,1];a.AR=a.AR*(1-w)+g*w;g=np.stack([0*x-.75,0*x+ANK,0*x-2.0],-1)+o*[1,0,1];a.AL=a.AL*(1-w)+g*w;w=w[:,0];a.qR=slerp(a.qR,ax('y',0*x+.1),w);a.qL=slerp(a.qL,ax('y',0*x-.9),w);sink(a,[(X+2,0),(X+20,-.25),(n,-.35)])
    low=(.85,-.5,-.35);arm(a,'R',[(0,1,low,(.1,-.35,-1)),(30,1,low,(.0,-.3,-1)),(X-7,1,(.9,-.25,-.35),(.3,-.1,-1)),(X-2,1,(.72,-.6,.5),(.7,-.1,.75)),(X+3,1,(.8,-.6,.2),(1,-.05,.15)),(X+9,1,(.9,-.3,.05),(.95,-.1,.35)),(X+26,1,(.72,-.7,.0),(.75,-.5,.4)),(n,1,(.6,-.8,.0),(.6,-.62,.5))])
    arm(a,'L',[(0,1,(.4,-.4,.9),(-.7,.1,.7)),(30,1,(.3,-.4,.95),(-.75,.1,.65)),(X-4,1,(.5,-.5,.7),(-.4,.2,.9)),(X+8,1,(.8,-.3,.4),(.5,.3,.8)),(X+24,1,(.5,-.35,.85),(-.5,.45,.7)),(n,1,(.5,-.4,.85),(-.5,.35,.75))])
    turn(a,'W',[(0,(0,0,0)),(X-4,(0,0,0)),(X+5,(.15,-.3,0)),(X+22,(.25,-.35,0)),(n,(.3,-.3,0))]);turn(a,'C',[(0,(0,0,0)),(X-4,(0,.25,0)),(X+5,(0,-.25,0)),(n,(.1,-.2,0))]);turn(a,'D',[(0,(0,0,0)),(X+5,(0,.3,0)),(X+22,(-.3,.45,0)),(n,(-.35,.4,0))]);return a
def force(X,n=190):
    e=clip('104_13',150,176);face(e,0,PI,0,0);x=np.arange(n);e=e.at(12+5*np.sin(x/17.));t=X+34;k=ss(t,t+16,x)[:,None]
    e.P=np.stack([.12*np.sin(x/16.)*(1-ss(X-10,X,x)),2.62+.06*np.sin(x/12.)*(1-ss(X-10,X,x)),0*x],-1)
    yw=PI;lat=np.array([math.cos(yw),0,-math.sin(yw)]);fw=np.array([math.sin(yw),0,math.cos(yw)])
    aR=np.tile(lat*.62+fw*.35+np.array([0,ANK,0]),(n,1));aL=np.tile(-lat*.62-fw*.45+np.array([0,ANK,0]),(n,1))
    b0=e.P*[1,0,1];kn=lambda A,q:b0*0+lat*q*.55-fw*1.35+np.array([0,.42,0]);e.AR=aR*(1-k)+kn(aR,1)*k;e.AL=aL*(1-k)+kn(aL,-1)*k
    tip=qm(ax('y',0*x+yw),ax('x',1.35*k[:,0]));e.qR=slerp(ax('y',0*x+yw+.3),tip,k[:,0]);e.qL=slerp(ax('y',0*x+yw-.4),tip,k[:,0])
    y=curve([(0,0),(t,0),(t+6,-.35),(t+15,-.74),(t+19,-.66),(t+24,-.72),(n,-.72)],x)[:,0];e.P[:,1]+=y;e.H=qm(ax('y',0*x+yw),ax('x',.1+.1*k[:,0]));e.kR=np.tile(un(fw+lat*.25),(n,1));e.kL=np.tile(un(fw-lat*.3),(n,1))
    s=np.sin(x/15.)*(1-ss(X-8,X,x));z=np.zeros(3);e.W=eu(np.stack([0*x+.3,.1*s,.12*s],-1));e.C=eu(np.stack([0*x+.25,.1*s,.08*s],-1));e.N=eu(np.stack([0*x+.2,0*x,.1*s],-1));e.D=eu(np.stack([0*x+.35,0*x,.15*s],-1))
    for S,q in(('R',1),('L',-1)):arm(e,S,[(0,1,(.5,-.85,.25),(.1,-.9,.4)),(X,1,(.5,-.85,.3),(.05,-.9,.4)),(X+5,1,(.7,-.7,.2),(.4,-.5,.7)),(X+44,1,(.85,-.5,.1),(.6,-.3,.7)),(X+72,1,(.8,-.6,.1),(.5,-.5,.6)),(n,1,(.7,-.7,.1),(.4,-.65,.5))])
    return e
def fall(X,T0=16): # the upper half: slips along the cut, then goes over forward... (offsets and turn from the moment of the cut)
    tr=[];n=180;y=0;v=0;a=0;w=0
    for i in range(n):
        u=min(1,i/26);s=u*u
        if i>18:v-=.0062;w+=.0021
        yy=-.10*s+y;y+=v;a+=w;G=-1.72
        if yy<G:y+=G-yy;yy=G;v=-v*.18 if v<-.05 else 0;w*=.55
        a=min(a,1.5)
        if a>=1.5:w=0
        d=.42*s+.95*min(1,max(0,(i-18)/34))**1.3;q=[math.sin(a/2),0,.0,math.cos(a/2)];tr.append([round(c,4) for c in(-d*.55,yy,-d*.9,*q)])
    return tr
def piece(X=62):return gladion(X),force(X),X
if __name__=='__main__':
    a,e,X=piece();save(a,e,[],'f/d.json',split=dict(t=X/60+.03,tr=fall(X)))
