# crossings inside each robot, non-joint pairs only: this version against the last one sent
import re,sys
J={('ft','kn'),('kn','th'),('hips','th'),('hips','waist'),('chest','waist'),('chest','neck'),('head','neck'),('chest','sh'),('el','sh'),('el','hand'),('kn','stub')}
def rd(d):
    o={}
    for k in'012':
        r='A'
        for l in open(d+'/ns%s.txt'%k):
            if l.startswith('E ') or ' E below' in l:r='E'
            m=re.match(r'\s+(\w+)/(\w+) x (\w+)/(\w+) start (\d+) max \((\d+), ([\d.]+)\) n (\d+) t (.*)',l)
            if m:
                a,b=m[1],m[3];f=lambda s:re.sub('[RL]$','',s)
                if m[1]==m[2] and m[3]==m[4] and tuple(sorted((f(a),f(b)))) in J and (a[-1]==b[-1] or a[-1] not in'RL' or b[-1] not in'RL'):continue
                o[(k,r,m[1]+'/'+m[2],m[3]+'/'+m[4])]=(int(m[6]),m[7],int(m[8]),int(m[5]))
    return o
a,b=rd(sys.argv[1]),rd(sys.argv[2]);print('sum',sum(v[0]*v[2] for v in a.values()),sum(v[0]*v[2] for v in b.values()),'pairs',len(a),len(b))
for k,v in sorted(b.items(),key=lambda q:-q[1][0]*q[1][2])[:24]:print(k,v,'was',a.get(k))
