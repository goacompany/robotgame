import numpy as np,os,functools
ROOT='/home/user/una-dinosauria/cmu-mocap/data/'
def _R(ax,a):
    c,s=np.cos(a),np.sin(a);o,z=np.ones_like(a),np.zeros_like(a)
    m={'X':[o,z,z,z,c,-s,z,s,c],'Y':[c,z,s,z,o,z,-s,z,c],'Z':[c,-s,z,s,c,z,z,z,o]}[ax];return np.stack(m,-1).reshape(*a.shape,3,3)
@functools.lru_cache(40)
def load(name):
    s,n=name.split('_');f=ROOT+'%03d/%s.bvh'%(int(s),name);L=open(f).read().split('\n');J=[];st=[];i=0;ch=0
    while not L[i].startswith('MOTION'):
        w=L[i].split()
        if w and w[0] in('ROOT','JOINT','End'):J.append([w[-1] if w[0]!='End' else J[st[-1]][0]+'_end',st[-1] if st else -1,None,None,ch])
        elif w and w[0]=='{':st.append(len(J)-1)
        elif w and w[0]=='}':st.pop()
        elif w and w[0]=='OFFSET':J[-1][2]=np.array(w[1:4],float)
        elif w and w[0]=='CHANNELS':J[-1][3]=w[2:];ch+=int(w[1])
        i+=1
    nf=int(L[i+1].split()[1]);dt=float(L[i+2].split(':')[1]);D=np.array([l.split() for l in L[i+3:i+3+nf] if l.strip()],float)
    if 1:k=max(1,int(round(1/60/dt)));D=D[::k];dt*=k
    P={};G={};nf=len(D)
    for n,p,o,c,a in J:
        R=np.broadcast_to(np.eye(3),(nf,3,3));T=np.broadcast_to(o,(nf,3)).copy()
        if c:
            for q,x in enumerate(c):
                v=D[:,a+q]
                if x.endswith('position'):T[:,'XYZ'.index(x[0])]+=v
                else:R=R@_R(x[0],np.radians(v))
        if p<0:G[n]=R;P[n]=T
        else:pn=J[p][0];G[n]=G[pn]@R;P[n]=P[pn]+np.einsum('nij,nj->ni',G[pn],T)
    return P,G,dt,J
# frame 0 of these files is the T pose
LEG=lambda P:np.linalg.norm(P['LeftLeg'][0]-P['LeftUpLeg'][0])+np.linalg.norm(P['LeftFoot'][0]-P['LeftLeg'][0])
