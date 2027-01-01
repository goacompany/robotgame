# crossings between the two bodies in every 1/30 s:  xchk.py  -> per moment the pairs
import sys,json;sys.path.insert(0,'../../v459/ov');sys.argv=['x','speed']
from ovk import *
from multiprocessing import Pool
D=json.load(open(__import__('os').environ.get('DJ','dump.json')));B={}
for k in 'AE':
    o=Body();o.k=k;o.F={n:np.array(v).reshape(-1,3,3) for n,v in D[k]['G'].items() if len(v)};o.bb={n:(v.reshape(-1,3).min(0),v.reshape(-1,3).max(0)) for n,v in o.F.items()};o.T={n:tree(v) for n,v in o.F.items()};B[k]=o
C=Body();C.F={**{'a'+n:v for n,v in B['A'].F.items()},**{'e'+n:v for n,v in B['E'].F.items()}};C.bb={**{'a'+n:v for n,v in B['A'].bb.items()},**{'e'+n:v for n,v in B['E'].bb.items()}};C.T={**{'a'+n:v for n,v in B['A'].T.items()},**{'e'+n:v for n,v in B['E'].T.items()}}
m4=lambda a:np.array(a).reshape(4,4).T

def grp(k,n):return D[k]['PB'].get(n,n) if n.startswith('part') else n
def one(a):
    k,i=a;o=B[k];W={n:m4(m) for n,m in D[k]['FR'][i][1].items() if m and n in o.F};r={};N=sorted(W)
    c={n:(w[:3,:3]@((o.bb[n][0]+o.bb[n][1])/2)+w[:3,3],np.linalg.norm(o.bb[n][1]-o.bb[n][0])/2*np.linalg.norm(w[:3,0])) for n,w in W.items()}
    y=min(((o.F[n].reshape(-1,3)@w[1,:3]).min()+w[1,3],n) for n,w in W.items())
    for x,a in enumerate(N):
        for e in N[x+1:]:
            if grp(k,a)==grp(k,e) or ((c[a][0]-c[e][0])**2).sum()>(c[a][1]+c[e][1])**2:continue
            q=cross(o,a,e,np.linalg.inv(W[e])@W[a])
            if q:r[grp(k,a)+'/'+a+' x '+grp(k,e)+'/'+e]=q[0]
    return k,D[k]['FR'][i][0],r,y
if __name__=='__main__':
    with Pool(int(__import__("os").environ.get("NP","1"))) as p:R=p.map(one,[(k,i) for k in 'AE' for i in range(0,len(D['A']['FR']))],8)
    for k in 'AE':
        Q=[q for q in R if q[0]==k];g=Q[0][3][0];P={}
        for _,t,r,y in Q:
            for n,v in r.items():P.setdefault(n,[]).append((v,float(t)))
        print(k,'below ground:',[(t,round(float(y[0]-g),2),y[1]) for _,t,r,y in Q if y[0]<g-.05][:40])
        for n,v in sorted(P.items(),key=lambda q:-max(q[1])[0]):
            b=Q[0][2].get(n,0);h=[x for x in v if x[0]>b+60]
            if h:print('  ',n,'start',b,'max',max(v),'n',len(h),'t',h[0][1],'-',h[-1][1])
