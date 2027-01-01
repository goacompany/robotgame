import pj,json,numpy as np
J=pj.joints();M=json.load(open('f/d.json'))['M'];n=len(J['A'])
for k in 'AE':
    hitl={}
    for p in('hips','chest','head','knR','knL','anR','anL','handR','handL'):
        x=np.array([J[k][f][p] for f in range(n)]);a=np.linalg.norm(x[2:]-2*x[1:-1]+x[:-2],axis=1);th={'hips':.3,'chest':.4,'head':.5}.get(p,.75)
        for f in np.where(a>th)[0]:hitl.setdefault(int(f)+1,[]).append(p+'%.1f'%a[f])
    print(k,'jerks',{f:v for f,v in hitl.items() if abs(f-M['p6']['start'])>2})
    for S in'RL':
        x=np.array([J[k][f]['an'+S] for f in range(n)]);t=np.array([J[k][f]['toe'+S] for f in range(n)]);on=(x[:,1]<.2);v=np.linalg.norm(np.diff(x[:,[0,2]],axis=0),axis=1);b=[(f,round(float(v[f]),2)) for f in range(n-1) if on[f] and on[f+1] and v[f]>.06 and abs(f-M['p6']['start'])>2];print(k,S,'slides',b)
