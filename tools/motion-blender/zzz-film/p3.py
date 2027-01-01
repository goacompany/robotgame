from lib import *
import p1,p2
from tidy import wings
def force(s,S=56,F=82):  # S: the fists come down; F: the kick takes him
    e=s;n0=len(e)
    # down, arms drawn back; he waits there; then off the ground and down with both fists
    jp=clip('118_20',78,172);T=S;jp=jp.warp([(0,0),(.16,16),(.34,21),(.48,30),(.62,42),(.74,58),(S/60,70),(S/60+.12,78),(S/60+.3,84),(1.9,86)]);e=flow(e,jp,8,yaw=PI);i=n0-8;S+=i;F+=i;up=S-22
    path(e,[(i,nat(e,i)),(up-2,(0,14.0)),(up+8,(0,12.0)),(S-4,(-.05,9.5)),(S+2,(-.05,8.9)),(len(e)-1,(-.05,8.8))])
    n=len(e);x=np.arange(n);h=curve([(0,0),(up,0),(up+7,1.5),(up+12,1.7),(S-5,.5),(S-1,0),(n,0)],x);sh=np.stack([0*x,h[:,0],0*x],-1);e.P=e.P+sh;e.AR=e.AR+sh;e.AL=e.AL+sh
    sink(e,[(0,0),(i,0),(i+18,-.5),(up-4,-.55),(up+2,0),(S-4,0),(S+2,-.95),(n,-.9)])
    for A,o in(('AR',-.42),('AL',.45)):v=getattr(e,A);v[:,0]+=o*ss(i+4,i+16,x)*(1-.0*x);v[:,2]+=(.55 if A=='AR' else -.45)*ss(i+4,i+16,x)*(1-ss(up,up+6,x))+(.75 if A=='AR' else -.55)*ss(S-8,S,x)
    turn(e,'W',[(0,(0,0,0)),(i,(0,0,0)),(i+16,(.35,.25,0)),(up-3,(.4,.3,0)),(up+8,(-.35,0,0)),(S-6,(-.3,0,0)),(S+1,(.9,0,0)),(S+10,(.95,0,0)),(n,(.85,0,0))]);turn(e,'C',[(0,(0,0,0)),(i+16,(.1,.25,0)),(up+8,(-.35,0,0)),(S-6,(-.35,0,0)),(S+1,(.45,0,0)),(n,(.4,0,0))]);turn(e,'D',[(0,(0,0,0)),(i,(-.5,0,0)),(up-3,(-.4,-.3,0)),(up+8,(.3,0,0)),(S+2,(-.3,0,0)),(n,(-.5,-.3,0))])
    for Sd in'RL':
        arm(e,Sd,[(i,1,(.6,.3,.6),(.1,.5,.9)),(i+16,1,(.75,-.35,-.6),(.3,.1,-.9) if Sd=='R' else (.3,.3,.8)),(up-3,1,(.8,-.2,-.7),(.3,.3,-.9) if Sd=='R' else (.2,.4,.8)),(up+7,1,(.35,.95,.1),(-.35,.9,-.35)),(S-6,1,(.3,1,-.1),(-.35,.75,-.6)),(S-2,1,(.25,.5,.85),(-.28,.6,.75)),(S+1,1,(.2,-.45,.95),(-.2,-.5,.9)),(S+10,1,(.2,-.5,.9),(-.18,-.6,.85)),(n,1,(.3,-.55,.85),(-.05,-.5,.9))])
    auto(e)
    # kicked from behind he goes over his own shoulder and comes up with his back turned
    ro=clip('127_23',30,122);ro=ro.warp([(0,0),(.16,14),(.3,28),(.5,46),(.72,66),(.95,88)]);e=e.cut(0,F+5);e=flow(e,ro,5,yaw=PI+.12);i=F;n=len(e);path(e,[(i,nat(e,i)),(i+4,(.25,7.7)),(i+12,(.6,6.6)),(i+28,(.35,5.1)),(i+44,(.5,3.6)),(n-1,(.5,2.4))]);clear(e,i+4,i+46);wings(e,i+6,i+44);auto(e)
    return e,S,F
def gladion(s,S,F):
    a=s;n0=len(a);i=n0-8
    # he lets it come: a slow step back, then over and past it, flat in the air
    st=clip('135_01',2481,2530);st=st.warp([(0,0),(.25,14),(.5,38)]);a=flow(a,st,8,yaw=.1);J=S-17
    bf=clip('88_06',8,62,1);bf=bf.warp([(0,0),(.2,14),(.3,22),(.44,32),(.56,42),(.7,50)]);a=pad(a,J-10);a=flow(a,bf,8,yaw=math.radians(64));k=J-18;n=len(a);path(a,[(i,nat(a,i)),(k,(.0,6.7)),(k+18,(-1.0,7.1)),(k+30,(-3.1,8.8)),(k+42,(-3.5,10.3)),(n-1,(-3.4,10.6))])
    # down low, and round with the left leg into his side
    kk=clip('135_07',352,420);g=F-(n-10);kk=kk.warp([(0,3),(g/60*.5,20),(g/60,35.5),(g/60+.05,37),(g/60+.3,52),(g/60+.65,66)]);aim(kk,g,'L',(-.7,0,8.35),(.87,-.5));a=blend(a,kk,10);A=n-10;reach(a,'L',F,(-.7,3.0,8.35),12,16)
    arm(a,'R',[(0,0,(.9,0,-.2),(.9,.1,0)),(A,0,(.9,0,-.2),(.9,.1,0)),(F,.8,(.9,-.1,-.3),(.8,-.2,-.3)),(len(a),.8,(.8,-.4,.1),(.5,-.4,.7))]);arm(a,'L',[(0,0,(.9,0,-.2),(.9,.1,0)),(A,0,(.9,0,-.2),(.9,.1,0)),(F,.7,(.9,.1,-.4),(.8,.3,-.3)),(len(a),.8,(.7,-.3,.6),(0,.4,.9))])
    auto(a);return a
def piece(a,e):
    e,S,F=force(e);return gladion(a,S,F),e,(S,F)
