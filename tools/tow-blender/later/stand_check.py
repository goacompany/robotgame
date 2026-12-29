# st.py dump.json type : standing pose, every pair of pieces of different parts: crossing triangles; also which part touches what (gap)
import bpy,json,sys,numpy as np
from mathutils.bvhtree import BVHTree
G='nose floorF cabin rearWin floorM hoodR fenderR wheelFR doorR windowR quarterR trunkR floorRR wheelRR tailR hoodL fenderL wheelFL doorL windowL quarterL trunkL floorRL wheelRL tailL'.split()
X='bar post boomA boomB winch lockR lockL outrR outrL plateR plateL hook'.split()
D=json.load(open(sys.argv[1]))[sys.argv[2]];k=sys.argv[2]
if k!='g6':X=[]
N=G+X;R={}
PBx=D[-1]['PB']
for m in D[:-1]:
    if 't' not in m:continue
    n=m['n'];n=N[int(n[4:])] if n.startswith('part') and int(n[4:])<len(N) else n
    R.setdefault(n,[]).append(np.array(m['t']).reshape(-1,3,3))
R={n:np.concatenate(v) for n,v in R.items()};T={n:BVHTree.FromPolygons(v.reshape(-1,3).tolist(),[(i,i+1,i+2) for i in range(0,len(v)*3,3)]) for n,v in R.items()}
Ci=np.linalg.inv(np.array(D[-1]['B']['chest']).reshape(4,4).T);W=np.linalg.inv(Ci)
B={n:np.linalg.inv(np.array(m).reshape(4,4).T) for n,m in D[-1]['B'].items()}
K=sorted(R);pt=set(N)
def bone(n):return PBx[N.index(n)] if n in pt else n
for i,a in enumerate(K):
    for b in K[i+1:]:
        if a not in pt and b not in pt:continue
        h=T[a].overlap(T[b])
        if h:
            p=np.array([R[a][x].mean(0) for x,_ in h]+[R[b][y].mean(0) for _,y in h]);q=B[bone(a)] if bone(a) in B else Ci;p=p@q[:3,:3].T+q[:3,3];print(a.ljust(9),b.ljust(9),str(len(h)).rjust(5),bone(a),p.min(0).round(2),p.max(0).round(2))
print('nearest:')
for a in K:
    if a not in pt:continue
    r=[]
    for b in K:
        if b==a:continue
        P=R[a].reshape(-1,3)[::max(1,len(R[a])//900)];d=min((T[b].find_nearest(p.tolist(),.5)[3] or 9) for p in P);Q=R[b].reshape(-1,3)[::max(1,len(R[b])//900)];d2=min((T[a].find_nearest(p.tolist(),.5)[3] or 9) for p in Q);r.append((min(d,d2),b))
    r.sort();print(' ',a.ljust(9),' '.join('%s %.3f'%(b,d) for d,b in r[:3]))
