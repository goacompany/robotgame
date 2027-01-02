# the paint of Chugo's panels as build_inner.py wants it: python3 mkskin.py answer-of-skin.js.json chugo-skin.npz   (a python with the bpy module)
# paint of each panel, wing and quarter with their arch lips; the walls of the openings in nose and tail left out. After it: build_inner.py, pack_inner.py
import json,sys,numpy as np
D={k:np.array(v,np.float32).reshape(-1,3,3) for k,v in json.load(open(sys.argv[1])).items()}; lip=[k.split('|')[1] for k in D if k.startswith('fenderR|')]; o={}
g=lambda n:D.get(n,np.zeros((0,3,3),np.float32))
for n in ('tailR','hoodR','fenderR','nose','quarterR','rearWin','cabin','doorR'):
    a=g(n+'|#5c040c') if n=='rearWin' else g(n+'|mCar')
    if n in ('fenderR','quarterR'): a=np.concatenate([a,g(n+'|mCarLip')])
    N=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); L=np.linalg.norm(N,axis=1); a=a[L>1e-9]; N=N[L>1e-9]/L[L>1e-9][:,None]; c=a.mean(1); x=abs(c[:,0]); y=c[:,1]; flat=abs(N[:,2])<.35
    if n=='tailR': kill=flat&(x<.785)&(((y>.705)&(y<.90))|((y>.345)&(y<.668)))          # walls of the openings: nothing for a sheet to follow
    elif n=='nose': kill=flat&(x<.755)&(((y>.335)&(y<.50))|((y>.57)&(y<.765)))
    else: kill=np.zeros(len(a),bool)
    o[n]=a[~kill].astype(np.float32); print(n,len(a),'->',len(o[n]))
# the face of the tail as one sheet that goes in with the recess of the light bar (the ribs of the inner sheet would stand in front of the bar otherwise)
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def clip(T,pl):
    for n,d in pl:
        R=[]
        for P in T:
            Q=[]
            for i in range(len(P)):
                a,b=P[i],P[(i+1)%len(P)]; e,f=n@a-d,n@b-d
                if e>=0: Q.append(a)
                if (e>=0)!=(f>=0) and abs(e-f)>1e-9: Q.append(a+(b-a)*(e/(e-f)))
            if len(Q)>2: R+=[(Q[0],Q[i],Q[i+1]) for i in range(1,len(Q)-1)]
        T=R
    return list(T)
a=g('tailR|mCar').astype(float); t=BVHTree.FromPolygons(a.reshape(-1,3).tolist(),[(i,i+1,i+2) for i in range(0,3*len(a),3)])
X=np.array([0,.06,.12,.18,.24,.30,.36,.42,.48,.54,.60,.66,.72,.755,.775,.80]); Y=[.302,.33,.36,.40,.43,.455,.48,.52,.56,.60,.64,.668,.676,.6855,.70,.72,.738,.7555,.778,.80,.822,.8445,.862,.88,.907,.92,.94,.952,.962,.97,.978]
def h(x,y):
    w=min(1,max(0,(y-.703)/.052),max(0,(.907-y)/.062)) if .703<y<.907 else 0      # gentle slopes: the tool must see which side is inside
    if w>=1: return -2.222+.008+.045*(x/.745)**2
    f=t.ray_cast(Vector((max(x,1e-4),y,-3)),Vector((0,0,1)))[0]
    if f is None or f[2]>-1.95: return None
    return f[2]*(1-w)+w*(-2.222+.008+.045*(x/.745)**2)
Z=[[h(x,y) for x in X] for y in Y]
# no paint in the opening of the valance: the hole stays
F=[]
for j in range(len(Y)-1):
    for i in range(len(X)-1):
        q=[(X[i+m],Y[j+k],Z[j+k][i+m]) for k,m in ((0,0),(0,1),(1,1),(1,0))]
        if any(c[2] is None for c in q): continue
        q=[np.array(c,float) for c in q]; F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
n1=np.array([0,1,1.]); rest=o['tailR'].astype(float); L=np.array([1.,0,0])
new=clip(F,[(-n1,1.26)])+clip([tuple(p) for p in rest],[(L,.80)])+clip(clip([tuple(p) for p in rest],[(-L,-.80)]),[(n1,-1.26)])
o['tailR']=np.array(new,np.float32).reshape(-1,3,3); print('tail as a sheet',len(o['tailR']))
np.savez_compressed(sys.argv[2],**o)
