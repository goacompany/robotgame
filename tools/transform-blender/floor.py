# lowest point of the thrown robot at every sample of a change at speed (its middle held where it is), measured on the real meshes in the open game page
#   python3 floor.py PORT TYPE CLIP   ->  floor.json (read by fling.py); the page must hold the present clip
import sys, os, json, fcntl, urllib.request
H = os.path.dirname(os.path.abspath(__file__)) + '/'; port, ty, clip = sys.argv[1:4]; sys.path.insert(0, H); import fling
post = lambda j: urllib.request.urlopen(urllib.request.Request('http://localhost:' + port, j.encode()), timeout=900).read().decode()
d = json.load(open(H + f'out/{ty}-{clip.lower()}.json'))['fling']; N = len(d['c']) - 1
s = open(H + 'cinst.js').read().replace('(()=>{', '(()=>{window.ME="%s";window.CLIP="%s";' % (ty, clip), 1); i = s.index("const at0=new Set()")
g = '''const TC=TFCX.CL[F.type][window.CLIP],q=%s,c=%s,o=[],KF=TC.F;TC.F=null;set(.3);if(H.tcp)for(const x of it)if(x.pc){const E=H.tcp.N.find(E=>E.k===x.n);if(E)x.o=E.n}
for(let n=0;n<q.length;n++){const u=Math.min(.9995,Math.max(.0005,n/%d));set(u);const [X,Y,Z,W]=q[n],r=[2*(X*Y+Z*W),1-2*(X*X+Z*Z),2*(Y*Z-X*W)],sc=H.root.scale.x;let m=1e9,mb='';
 for(const x of it){let g;if(x.pc){if(u>=TC.cut[x.src])continue;g=x.pc}else if(x.p){const S=TC.parts[x.n]||{};if(u<(S.cut||0)||F.type!=='mixer'&&(x.i===1||x.i===4)||S.hide&&u>=S.hide)continue;g=(u<(S.t||[.5,.5])[1]-.02?C.car:C.rob)[x.i]}else if(x.rb){const k=TFCX.kin(F,x.rb.k);if(u<k[1])continue;g=x.rb.g}else{g=C.bone[x.b];if(TFCX.sz(TC,x.rk,u)<.6||u<.25&&!/hand/.test(x.n))continue}
  if(!g||!x.o.visible)continue;const e=x.o.matrixWorld.elements,a=g.attributes.position.array,px=c[n][0]*sc,py=c[n][1]*sc,pz=c[n][2]*sc,k0=r[0]*e[0]+r[1]*e[1]+r[2]*e[2],k1=r[0]*e[4]+r[1]*e[5]+r[2]*e[6],k2=r[0]*e[8]+r[1]*e[9]+r[2]*e[10],k3=r[0]*(e[12]-px)+r[1]*(e[13]-py)+r[2]*(e[14]-pz)+py;
  for(let i=0;i<a.length;i+=3){const y=k0*a[i]+k1*a[i+1]+k2*a[i+2]+k3;if(y<m){m=y;mb=x.n}}}
 o.push([+(m/sc).toFixed(4),mb])}
TC.F=KF;return JSON.stringify(o)})()''' % (json.dumps(d['q']), json.dumps(d['c']), N)
o = json.loads(post(s[:i] + g)); low = [a for a, b in o]
with open(H + 'out/lock', 'w') as l:
    fcntl.flock(l, fcntl.LOCK_EX); p = H + 'floor.json'; D = json.load(open(p)) if os.path.exists(p) else {}; D[ty + clip] = low; json.dump(D, open(p + '.new', 'w'), separators=(',', ':'), sort_keys=True); os.replace(p + '.new', p)
print(ty, clip, ' '.join(f'{i/N:.2f}:{a:.2f}{b}' for i, (a, b) in enumerate(o) if i % 3 == 0))
