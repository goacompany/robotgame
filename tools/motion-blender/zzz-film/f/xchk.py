# crossings between the two bodies in every 1/30 s:  xchk.py  -> per moment the pairs
import sys,json;sys.path.insert(0,'../../v459/ov');sys.argv=['x','speed']
from ovk import *
from multiprocessing import Pool
D=json.load(open(__import__('os').environ.get('DJ','dump.json')));B={}
for k in 'AE':
    o=Body();o.k=k;o.F={n:np.array(v).reshape(-1,3,3) for n,v in D[k]['G'].items() if len(v)};o.bb={n:(v.reshape(-1,3).min(0),v.reshape(-1,3).max(0)) for n,v in o.F.items()};o.T={n:tree(v) for n,v in o.F.items()};B[k]=o
C=Body();C.F={**{'a'+n:v for n,v in B['A'].F.items()},**{'e'+n:v for n,v in B['E'].F.items()}};C.bb={**{'a'+n:v for n,v in B['A'].bb.items()},**{'e'+n:v for n,v in B['E'].bb.items()}};C.T={**{'a'+n:v for n,v in B['A'].T.items()},**{'e'+n:v for n,v in B['E'].T.items()}}
m4=lambda a:np.array(a).reshape(4,4).T
def one(i):
    WA={n:m4(m) for n,m in D['A']['FR'][i][1].items() if m and n in B['A'].F};WE={n:m4(m) for n,m in D['E']['FR'][i][1].items() if m and n in B['E'].F};r={}
    c=lambda o,n,W:(W[:3,:3]@((o.bb[n][0]+o.bb[n][1])/2)+W[:3,3],np.linalg.norm(o.bb[n][1]-o.bb[n][0])/2*np.linalg.norm(W[:3,0]))
    ca={n:c(B['A'],n,W) for n,W in WA.items()};ce={n:c(B['E'],n,W) for n,W in WE.items()}
    for a in WA:
        for e in WE:
            if ((ca[a][0]-ce[e][0])**2).sum()>(ca[a][1]+ce[e][1])**2:continue
            x=cross(C,'a'+a,'e'+e,np.linalg.inv(WE[e])@WA[a])
            if x:r[(D['A']['PB'].get(a,'')+'/'+a if a.startswith('part') else a)+' x '+(D['E']['PB'].get(e,'')+'/'+e if e.startswith('part') else e)]=x[0]
    return D['A']['FR'][i][0],r
if __name__=='__main__':
    with Pool(int(__import__("os").environ.get("NP","1"))) as p:
        for t,r in p.map(one,range(len(D['A']['FR']))):
            if r:print(t,sum(r.values()),'; '.join('%s %d'%q for q in sorted(r.items(),key=lambda q:-q[1])[:4]))
