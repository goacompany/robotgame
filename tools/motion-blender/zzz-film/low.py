# lowest point of hips, waist, chest and head pieces (real vertices) over the road, from ae.pkl without the browser: low.py f0 f1 step
import pickle,sys,json,os;from lib import *
m4=lambda a:np.array(a).reshape(4,4).T
def make():
    D=json.load(open('f/d2.json'))['E'];B={}
    f=D['FR'][5][1]
    for n,v in D['G'].items():
        b=n if n in('hips','waist','chest','head','neck') else D['PB'].get(n)
        if b in('hips','waist','chest','head','neck') and f.get(n):
            L=np.linalg.inv(m4(f[b]))@m4(f[n]);p=np.array(v).reshape(-1,3)@L[:3,:3].T+L[:3,3];sc=np.linalg.norm(m4(f[b])[:3,0])/1.3;B.setdefault(b,[]).append((n,np.unique((p*sc).round(2),axis=0)))
    pickle.dump(B,open('lowE.pkl','wb'));return B
B=pickle.load(open('lowE.pkl','rb')) if os.path.exists('lowE.pkl') else make()
def low(t,F):
    o=fk(t);w=qm(t.H,t.W);c=qm(w,t.C);n=qm(c,t.N);Q=dict(hips=t.H,waist=w,chest=c,neck=n,head=qm(n,t.D));r=[]
    for f in F:
        L=[]
        for b,P in B.items():
            for k,p in P:L.append((round(float((qr(np.repeat(Q[b][f:f+1],len(p),0),p)[:,1]).min()+o[b][f,1]),2),k))
        r.append((f,[(round(a+.12,2),b) for a,b in sorted(L)[:4]]))
    return r
if __name__=='__main__':
    a,e,M=pickle.load(open('ae.pkl','rb'))
    for x in low(e,range(*map(int,sys.argv[1:4]))):print(*x)
