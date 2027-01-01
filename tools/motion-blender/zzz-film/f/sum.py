import re,sys
# only what does not sit next to each other
N=[{'knX','thX'},{'ftX','knX'},{'elX','shX'},{'hips','thX'},{'hips','waist'},{'chest','waist'},{'chest','neck'},{'head','neck'},{'armX','chest'},{'elX','handX'},{'chest','shX'},{'knX','stubX'},{'chest','head'}]
k=''
for l in open('/dev/stdin'):
    if 'below' in l:k=l[0];print(l[:150].rstrip());continue
    m=re.match(r'\s+(\w+)/(\w+) x (\w+)/(\w+) start (\d+) max \((\d+), ([\d.]+)\) n (\d+) t (.*)',l)
    if not m:continue
    a,b=m[1],m[3];g=lambda s:re.sub('[RL]$','X',s);side=lambda s:s[-1] if s[-1] in'RL' else ''
    if {g(a),g(b)} in N and (side(a)==side(b) or not side(a) or not side(b)) and int(m[6])<2600:continue
    if int(m[6])>=250:print(' ',k,m[2],'x',m[4],m[6],'@',m[7],'n',m[8],m[9].strip())
