# arms no shoulder can hold: upper arm far behind the chest while raised, or the elbow pit turned up/back (forearm rolled over)
import json,sys
from mo import *
d=json.load(open('f/db.json'))
def segs(b):
    o=[];s=None
    for f,v in enumerate(list(b)+[0]):
        if v and s is None:s=f
        if not v and s is not None:o+=[(s,f-1)] if f-s>2 else [];s=None
    return o
def run(k):
    R=np.array(d[k]);r={}
    for S,i,q in(('R',21,1),('L',36,-1)):
        Q=eu(R[:,i:i+3]);V=np.array([q,1,1.]);n=len(Q);T=lambda v,Q=Q:qr(Q,np.tile(np.array(v,float),(n,1)))*V
        u=T([0,-1,0]);FQ=qm(Q,ax('x',R[:,i+3]));f=T([0,-1,0],FQ);b=T([q,0,0],FQ);fl=-np.degrees(R[:,i+3]);r[S]=(u,f,b,fl)
        print(k,S,'behind',segs((u[:,2]<-.35)&(u[:,1]>-.55)),'| inside-out',segs((b[:,0]<-.25)&(b[:,1]<-.2)),'| palm up',segs(b[:,1]<-.6))
    return r
if __name__=='__main__':
    for k in'AE':
        r=run(k)
        for x in(780,800,840,900) if k=='A' else ():
            for S in'RL':print(x,S,*[v[x].round(2) for v in r[S]])
