import sys;from mo import *
def ev(n):
    try:P,G,dt,J=load(n)
    except Exception as e:return
    k=(L1+L2)/LEG(P);g=min(np.percentile(P[a+'Foot'][1:,1],4) for a in('Left','Right'));N=len(P['Hips']);o=[]
    fw=G['Hips'][:,:,2];yw=np.unwrap(np.arctan2(fw[:,0],fw[:,2]))
    for S,a in(('R','Left'),('L','Right')):
        f=P[a+'Foot'];h=(f[:,1]-g)*k;r=np.linalg.norm(f-P[a+'UpLeg'],axis=1)*k;i=1
        while i<N-1:
            if h[i]>1.7 and h[i]==h[max(1,i-25):i+25].max():
                v=np.linalg.norm(np.diff(f[max(1,i-12):i+12],axis=0),axis=1).max()*k*60;w=slice(max(1,i-30),min(N-1,i+30));dy=np.degrees(yw[w][-1]-yw[w][0]);o.append((i,S,round(float(h[i]),1),'ext',round(float(r[i-8:i+8].max()),2),'v',int(v),'dyaw',int(dy),'hipY',round(float((P['Hips'][i,1]-g)*k),1)));i+=25
            i+=1
    print(n,N,o)
for n in sys.argv[1:]:ev(n)
