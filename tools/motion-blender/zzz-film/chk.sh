# chk.sh : lowest points and crossings over the whole film, step $1
cd /tmp/claude-0/s/348376429559/scratchpad/z1;PY=$PWD/../v/bin/python;$PY all.py | grep -v p1;cd f
for k in 0 1 2;do $PY dump.py "[$((k*303)),$((k*303+303)),${1:-6}]" n$k.json >/dev/null;done
for k in 0 1 2;do (DJ=n$k.json timeout 85 $PY xchk.py > nx$k.txt)& done;wait;cat nx?.txt|cut -c1-170
$PY - <<'P'
import json,numpy as np
m4=lambda a:np.array(a).reshape(4,4).T
for k in'AE':
    lo=[]
    for i in range(3):
        D=json.load(open('n%d.json'%i))[k];G={n:np.unique(np.array(v).reshape(-1,3).round(1),axis=0) for n,v in D['G'].items() if len(v)}
        for f in D['FR']:
            L=sorted((round(float((G[n]@m4(m)[1,:3]+m4(m)[1,3]).min()-361.5)/1.3,2),n) for n,m in f[1].items() if m and n in G);lo.append((round(float(f[0])*60),*L[0]))
    print(k,'under',[x for x in lo if x[1]<-.08]);print(k,'above',[x for x in lo if x[1]>.08])
P
