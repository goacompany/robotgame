# tune_grunt.py port seconds seed out.json types : random search over the V(...) values of grunt.py for the fewest crossings, in an open game page
# (types `speed` = Chugo, `mixer` = Slabshot; cinst.js counts them); Blender stays loaded, one try takes about a second
import sys, os, json, random, time, urllib.request, io, contextlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import bpy
port, sec, seed, res, types = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split(','); random.seed(seed)
def post(j):
    r = urllib.request.urlopen(urllib.request.Request('http://localhost:' + port, j.encode()), timeout=600).read().decode()
    if r.startswith('FAIL'): raise RuntimeError(r[:600])
    return r
OWN = {'speed': 'chugo', 'mixer': 'mixer'}.get(types[0]); PY = H + f"/{OWN or 'grunt'}.py"; CODE = compile(open(PY).read(), PY, 'exec'); W = f'/tmp/tg{port}'; os.environ.update(TFBEST=W + 'b.json', TFOUT=W + 'a.json', TFSPAN=W + 's.json')
eng = open(H + '/../../src/19a2-transform-data.js').read() + open(H + '/../../src/19a2c-transform-kit.js').read() + open(H + '/../../src/19a2d-mixer-kit.js').read() + open(H + '/../../src/19a3-transform-clips.js').read().replace('let TFCX=(', 'TFCX=(', 1); assert post('(()=>{' + eng + '\n;return "ok"})()') == 'ok'
post("""window.SETC=(g,D)=>{const C=TFCX.CL[g].A,f=(R)=>{const w=R[0].length,a=new Float32Array(R.length*w);R.forEach((r,i)=>a.set(r,i*w));a.w=w;return a};for(const k in D.bones)C.B[k]=f(D.bones[k]);for(const k in D.parts){const p=D.parts[k],q=C.P[k];for(const n of['sw','t','op','z','hide'])if(n in p)q[n]=p[n];q.A=f(p.A);q.B=f(p.B)}return 'ok'};1""")
U = [round(.0125 * i, 4) for i in range(1, 80)] if types != ['mixer'] else [round(.018 * i, 4) for i in range(1, 56)]; cin = open(H + '/cinst.js').read(); ready = [None]
def run(b):
    json.dump(b, open(W + 'b.json', 'w')); cost = 0; LL = {}
    for g in types:
        sys.argv = ['grunt.py', g]
        with contextlib.redirect_stdout(io.StringIO()): exec(CODE, {'__file__': PY, '__name__': '__main__'})
        if ready[0] != g: post(cin.replace('(()=>{', '(()=>{window.ME="%s";window.CLIP="A";' % g, 1)); ready[0] = g
        L = json.loads(post('(()=>{SETC("%s",%s);const r=COLL(%s);return JSON.stringify([...r.R].map(([k,v])=>[k,v.length]))})()' % (g, open(W + 'a.json').read(), U)))
        for k, n in L: cost += n * (.5 if '*' in k or '+' in k else 1); LL[k] = LL.get(k, 0) + n
    SP.update(json.load(open(W + 's.json')))
    pen = sum(((x - y) / SP[k][1]) ** 2 for k in b if k in SP for x, y in (zip(b[k], SP[k][0]) if isinstance(b[k], list) else [(b[k], SP[k][0])]))
    return cost / len(types) + .1 * pen, LL
SP = {}; run({}); f = f'{H}/{OWN}-best.json' if OWN else f'{H}/grunt-best-{types[0]}.json'; f = f if OWN or os.path.exists(f) else H + '/grunt-best.json'; b0 = json.load(open(f)) if os.path.exists(f) else {}; q = lambda x, d, sp: min(d + sp, max(d - sp, x))
B = {k: ([q(x, d, SP[k][1]) for x, d in zip(v, SP[k][0])] if isinstance(v, list) else q(v, *SP[k])) for k, v in b0.items() if k in SP}
c, L = run(B); print('start', round(c, 1), flush=True); t0 = time.time(); n = 0
while time.time() - t0 < sec:
    b = dict(B)
    for k in random.sample(list(SP), random.choice([1, 1, 2, 3])):
        d, sp = SP[k]; cur = b.get(k, d); f = lambda x, d0: min(d0 + sp, max(d0 - sp, x + random.gauss(0, sp * .5)))
        b[k] = [round(f(x, y), 3) if random.random() < .7 else x for x, y in zip(cur, d)] if isinstance(d, list) else round(f(cur, d), 3)
    try: c2, L2 = run(b)
    except Exception as e: print(str(e)[:200]); continue
    n += 1
    if c2 < c: c, B, L = c2, b, L2; json.dump(B, open(res, 'w'))
json.dump(B, open(res, 'w')); print(n, 'tries, cost', round(c, 1)); print(sorted(L.items(), key=lambda x: -x[1])[:60])
