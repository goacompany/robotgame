from bvh import *
import sys
for n in sys.argv[1:]:
    P,G,dt,J=load(n);f=G['Hips'][:,:,2];y=np.degrees(np.unwrap(np.arctan2(f[:,0],f[:,2])));o=[];i=1;w=40
    while i<len(y)-w:
        d=y[i+w]-y[i]
        if abs(d)>120:
            k=max(range(i,min(i+40,len(y)-w)),key=lambda q:abs(y[q+w]-y[q]));o.append((k,int(y[k+w]-y[k])));i=k+w
        else:i+=3
    print(n,len(y),o)
