from lib import *
import p1,p2,p3,p4,p5,p6,pickle
from tidy import tidy
import limbs
def eq(a,e,n):pad(a,n);pad(e,n);return a,e
def make(upto=6):
    M={};a,e=p1.piece();a,e=eq(a,e,156);M['p1']=dict(cut=57,cut2=94,kick=106,end=156)
    if upto>1:a,e,c=p2.piece(a,e);M['p2']=dict(par1=c[0],par2=c[1],kick=c[2]);a,e=eq(a,e,c[2]+44)
    if upto>2:a,e,c=p3.piece(a,e);M['p3']=dict(slam=c[0],kick=c[1]);a,e=eq(a,e,c[1]+52)
    if upto>3:n=len(a);a,e,X=p4.piece(a,e,n+90);M['p4']=dict(shots=a.S,cut=X);a,e=eq(a,e,X+40)
    if upto>4:n=len(a);a,e,c=p5.piece(a,e,n+80,n+114);M['p5']=dict(sweep=c[0],axe=c[1]);a,e=eq(a,e,c[1]+66)
    if upto>1:H=[M[p][k] for p in M for k in M[p] if k in('cut','cut2','par1','par2','slam','kick','sweep','axe')]+list(M.get('p4',{}).get('shots',[]))+[M['p1']['kick']+2]+([M['p4']['cut']+4] if 'p4' in M else []);tidy(a,True,H);tidy(e,False,H+([M['p5']['axe']+4] if 'p5' in M else []));touch(a,e,M)
    return a,e,M
def touch(a,e,M): # last of all: blades, fists and feet meet where they should
    c=M['p2']['par1'];X=(1,-.5,-.2)
    hand(a,'R',[(c-8,0,(1.3,2.9,7.0),X),(c-3,1,(.9,3.2,7.3),X),(c,1,(.0,3.8,7.35),X),(c+4,1,(-1.1,4.8,7.0),(.8,-.5,.3)),(c+9,1,(-1.6,5.2,6.5),(.7,-.4,.5)),(c+18,0,(-1.5,4.8,6.5),(.7,-.4,.5))],1.75)
    hand(e,'R',[(c-8,0,(-.9,3.4,8.1),(-1,-.5,0)),(c-2,1,(-.3,3.75,7.75),(-1,-.5,0)),(c,1,(-.2,3.8,7.45),(-1,-.5,0)),(c+3,1,(-1.3,4.3,7.6),(-1,-.5,0)),(c+7,0,(-2.2,4.4,8.3),(-1,-.5,.3))])
    c=M['p2']['par2'];X=(-.25,-1,-.25)
    hand(a,'R',[(c-9,0,(-.9,3.4,6.4),X),(c-3,1,(-.5,3.8,6.5),X),(c,1,(-.02,4.15,6.5),X),(c+6,1,(.2,4.45,6.4),X),(c+15,0,(.6,4.3,6.3),X)],1.9)
    armw(e,'L',[(c-20,0,(.85,-.5,.0),(.7,-.4,-.5)),(c-10,1,(.85,-.5,.0),(.7,-.4,-.5)),(c+8,1,(.85,-.5,.0),(.7,-.3,-.5)),(c+16,0,(.85,-.5,.0),(.7,-.4,-.5))])
    c=M['p2']['kick'];armw(e,'R',[(c-14,0,(-.9,-.2,-.3),(-.6,.5,-.6)),(c-5,1,(-.95,-.2,-.2),(-.7,.6,-.3)),(c+2,1,(-.9,-.1,-.4),(-.5,.2,-.8)),(c+10,0,(-.8,-.4,-.4),(-.4,-.3,-.8))])
    k=M['p3']['kick'] if 'p3' in M else 0
    if k:
        o=fk(e);c=qm(qm(e.H,e.W),e.C);g=o['chest'][k]+qr(c[k:k+1],np.array([2.05,.75,-1.0]))[0]+np.array([-.3,.1,.1]);reach(a,'L',k-1,g+np.array([-.15,0,.1]),11,5);reach(a,'L',k+6,g+np.array([-.7,-.7,.5]),6,12)
    if 'p5' in M:
        n=len(e);x=np.arange(n);s=curve([(0,0),(636,0),(662,.16),(n,.16)],x)[:,0]
        for k in('P','AR','AL'):getattr(e,k)[:,2]+=s
        armw(e,'L',[(580,0,(.85,-.5,.1),(.75,-.5,.35)),(592,1,(.85,-.5,.1),(.75,-.5,.35)),(606,1,(.85,-.5,.1),(.75,-.5,.35)),(622,0,(.85,-.5,.1),(.75,-.5,.35))]);armw(a,'R',[(606,0,(.6,-.75,-.25),(.6,-.5,.3)),(619,1,(.6,-.75,-.25),(.6,-.5,.3)),(640,1,(.6,-.75,-.25),(.6,-.5,.3)),(652,0,(.6,-.75,-.2),(.6,-.5,.3))])
        y=curve([(0,0),(492,0),(499,.45),(508,.45),(516,0),(n,0)],x)[:,0]
        for k in('P','AR','AL'):getattr(e,k)[:,1]+=y
        back(a,[(346,0),(353,.34),(359,.34),(367,0)]);back(e,[(246,0),(253,.16),(262,.16),(272,0)])
        o=fk(e);v=un((o['hpL']-o['hpR'])*[1,0,1]);b=curve([(0,0),(590,0),(598,.35),(606,.35),(616,0),(n,0)],x)[:,0:1];e.kL=un(e.kL+v*b);e.kR=un(e.kR-v*b)
def back(t,K): # the trunk leans back by so much (a knee comes up)
    v=curve([(0,0),*K,(len(t),0)],np.arange(len(t)))[:,0];t.W=qm(t.W,ax('x',-v*.5));t.C=qm(t.C,ax('x',-v*.5))
def steps(t): # where and when a foot comes down hard
    o=[]
    for S in'RL':
        A=getattr(t,'A'+S)
        for f0,f1 in contacts(t,S,h=.1,v=.05,mn=4):
            k=A[max(0,f0-9):f0+1,1].max()-ANK
            if f0>4 and k>.3:o.append([round(f0/60,3),round(float(A[f0,0]),2),round(float(A[f0,2]),2),int(k>1.0)])
    return sorted(o)
OPEN=[(60,172),(242,292),(360,412),(464,614),(614,900)]
def rows(a,e,op=OPEN):limbs.elbows(a);limbs.elbows(e);limbs.feet(a);limbs.feet(e,dmin=1.72);A,x,_=solve(a);E,y,_=solve(e,1.7);limbs.hands(a,A,True,[]);limbs.hands(e,E,False,op);print('short legs',round(x,2),round(y,2));return A,E
if __name__=='__main__':
    import sys;u=int(sys.argv[1]) if len(sys.argv)>1 else 6;a,e,M=make(u);A,E=rows(a,e);print(M,len(A));d=dict(fps=60,ev=[],A=A,E=E,stepA=steps(a),stepE=steps(e));X=M.get('p4')
    if X:s=X['shots'];d['gun']=[[s[0]/60-.3,0],[s[0]/60-.08,1],[s[2]/60+.12,1],[s[2]/60+.35,0]]
    if u>5:b,f,c=p6.piece();tidy(b,True,[c]);tidy(f,False,[c]);B,F=rows(b,f,[(0,999)]);n=len(A);d['A']+=B;d['E']+=F;d['split']=dict(t=(n+c)/60+.03,tr=p6.fall(c));M['p6']=dict(start=n,cut=n+c);d['cutat']=n/60;d['stepA']+=[[q[0]+n/60,*q[1:]] for q in steps(b)]
    d['T']=(len(d['A'])-1)/60;d['M']=M;from cam import cam;d['cam']=cam(M);json.dump(d,open('f/d.json','w'));print(M,d['T']);pickle.dump((a,e,M),open('ae.pkl','wb'))
