# it.sh [range] : rebuild, Blender, dump the end of p5, print what is under the road
cd /tmp/claude-0/s/348376429559/scratchpad/z1;PY=../v/bin/python;$PY all.py >/dev/null;$PY blend.py f/d.json f/db.json duel1v1.blend 2>&1 | grep back;cd f;PY=../../v/bin/python;BX=box2 $PY dump.py "${1:-[654,720,6]}" d3.json >/dev/null;python3 - <<'P'
import json,numpy as np
D=json.load(open('d3.json'));m4=lambda a:np.array(a).reshape(4,4).T
for k in 'E':
    X=D[k];G={n:np.array(v).reshape(-1,3) for n,v in X['G'].items() if len(v)}
    for f in X['FR']:
        L=sorted([(round(float((G[n]@m4(m)[1,:3]+m4(m)[1,3]).min()-361.5)/1.3,2),n+'/'+X['PB'].get(n,'')) for n,m in f[1].items() if m and n in G]);H={n.split('/')[0]:a for a,n in L}
        print(round(float(f[0])*60),' '.join('%s %.2f'%(n,a) for a,n in L[:7]),'| hips %.2f chest7 %.2f ftR %.2f ftL %.2f haR %.2f haL %.2f'%tuple(H[x] for x in('hips','part7','ftR','ftL','handR','handL')))
P
