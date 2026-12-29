# keeps the parts clear of each other on the way: small steps aside of panels, arms and neck, found by trying (relax.js) in the open game page.
#   python3 relax.py PORT TYPE CLIP [SECONDS] [STEPS] [SEED] [TEMP]     type speed|g1..g5|mixer, clip A..F
# PORT: a page of the game built with NOCLEAR=1 (python3 mkjs.py, build.py) that answers POSTed javascript in its own scope (window.__E) and has MeshBVHLib.
# STEPS: moments looked at between two samples (2 rough, 4 fine, 8 to finish). Goes on from out/relax-TYPECLIP.json, writes that and clear.json (read by mkjs.py).
import sys, os, json, fcntl, urllib.request
H = os.path.dirname(os.path.abspath(__file__)) + '/'; A = sys.argv[1:] + [None] * 7; port, ty, clip = A[:3]; sec = float(A[3] or 40); zz = int(A[4] or 4); seed = int(A[5] or 1); T0 = float(A[6] or 1)
post = lambda j: urllib.request.urlopen(urllib.request.Request('http://localhost:' + port, j.encode()), timeout=900).read().decode()
s = open(H + 'cinst.js').read().replace('(()=>{', '(()=>{window.ME="%s";window.CLIP="%s";window.ZZ=%d;' % (ty, clip, zz), 1); r = open(H + 'relax.js').read(); r = r[r.index('{') + 1:r.rindex('})()')]
o = post(s[:s.rindex("return 'at0 '")] + '{' + r + '}})()')
if not o.startswith('frames'): sys.exit(o[:600])
st = H + f'out/relax-{ty}{clip}.json'; m = ty == 'mixer'; n0 = None
if os.path.exists(st): post('INIT(%s)' % open(st).read())
elif clip in 'EF' and os.path.exists(H + f'out/relax-{ty}{"BD"[clip == "F"]}.json'): post('INIT(%s)' % open(H + f'out/relax-{ty}{"BD"[clip == "F"]}.json').read())        # they open and close like those
elif clip != 'A' and os.path.exists(H + f'out/relax-{ty}A.json'): post('INIT(%s)' % open(H + f'out/relax-{ty}A.json').read())       # the ways at speed begin with what holds for the first
else: post('RELAX(%s,%s)' % (sec, '.5,.07,1.5' if m else '.3,.05,4'))
def save():
    open(st, 'w').write(post('GETOFF()')); X = json.loads(post('EXPO()'))
    with open(H + 'out/lock', 'w') as l:
        fcntl.flock(l, fcntl.LOCK_EX); p = H + 'clear.json'; D = json.load(open(p)) if os.path.exists(p) else {}; D[ty + clip] = X; json.dump(D, open(p + '.new', 'w'), separators=(',', ':'), sort_keys=True); os.replace(p + '.new', p)
if sec: d = json.loads(post('ANNEAL(%s,%d,%s,%s)' % (sec, seed, .1 if m else .05, T0))); print(ty, clip, 'crossings', d['from'], '->', d['to'], d['left'][:12], flush=True); save()
if '--tidy' in sys.argv: d = json.loads(post('TIDY(%s,%d)' % (max(15, sec * .4), seed))); print(ty, clip, 'smoother', d['from'], '->', d['to'], 'crossings', d['hits']); save()
