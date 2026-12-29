# packs the baked clips (chugo-a.json, out/g1-a.json ...) into src/19a2-transform-data.js: 16-bit numbers, every channel as steps from sample to sample,
# all low bytes, then all high bytes, deflated, base64. A track is [offset, samples], or [offset, samples, x]: the difference to the track at x.        python3 mkjs.py
import json, os, sys, base64, zlib
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from grunt_car import Car; import fling
def pack(b):
    """deflate; zopfli finds the shorter way to write the same if it is there"""
    try: import zopfli.zlib as Z; return Z.compress(b, numiterations=8)[2:-4]
    except ImportError: c = zlib.compressobj(9, zlib.DEFLATED, -15); return c.compress(b) + c.flush()
G = ['g1', 'g2', 'g3', 'g4', 'g5']; out = {}; B = []; at = 0; seen = {}
def enc(rows, ref=None):
    global at
    a = np.round(np.array(rows, float) * 5000).astype(np.int64)
    if ref: a = a - ref[0]
    d = np.diff(a.T, axis=1, prepend=0).astype(np.int16).ravel(); k = (d.tobytes(), ref and ref[1][0])
    if k not in seen: seen[k] = [at, len(rows)] + ([ref[1][0]] if ref else []); B.append(d); at += len(d)
    return seen[k]
# what keeps the parts clear of each other on the way (relax.js finds it in the open game, clear.json holds it): small steps aside, in the space each track is in.
# They are tracks of their own (cA, cB, for bones c), so that the four ways of changing can share every track that is the same in them
CLEAR = json.load(open(H + '/clear.json')) if os.path.exists(H + '/clear.json') and not os.environ.get('NOCLEAR') else {}
FLOOR = json.load(open(H + '/floor.json')) if os.path.exists(H + '/floor.json') else {}
def enc3(o, n, i0):
    r = np.zeros((n, 3)); [r.__setitem__(int(i) - i0, np.round(v, 3)) for i, v in o.items()]; return enc(r)
first = {}
def share(k, rows):
    """a track of B, C or D that is the one of A but for the last digit takes that one"""
    a = np.round(np.array(rows, float) * 5000).astype(np.int64)
    if k in first and first[k][0].shape == a.shape:
        A, e = first[k]; w = a.shape[1]
        if w >= 4:      # a turn may be written with either sign
            f = np.sign((a[:, -4:] * A[:, -4:]).sum(1, keepdims=True)); f[f == 0] = 1; a[:, -4:] *= f.astype(np.int64)
        a = np.where(np.abs(a - A) <= 4, A, a)
        return e if (a == A).all() else enc(a / 5000, first[k])
    e = enc(rows)
    if k not in first: first[k] = (a, e)
    return e
for key in 'ABCD':
    for typ, f in (('speed', 'chugo-a.json' if key == 'A' else f'out/speed-{key.lower()}.json'),) + tuple((g, f'out/{g}-{key.lower()}.json') for g in G) + (('mixer', 'mixer-a.json' if key == 'A' else f'out/mixer-{key.lower()}.json'),):
        f = f'{H}/{f}'
        if not os.path.exists(f): continue
        d = json.load(open(f)); X = CLEAR.get(typ + key, {}); parts = {}; N = d['n']
        for n, p in d['parts'].items():
            q = dict(p); q['A'] = share((typ, n, 'A'), p['A']); q['B'] = share((typ, n, 'B'), p['B'])
            for t, i0 in (('A', 0), ('B', p['sw'])):
                if f'{n}:{t}' in X: q['c' + t] = enc3(X[f'{n}:{t}'], len(p[t]), i0)
            if key != 'A': A = out[typ]['A']['parts'][n]; q = {k: x for k, x in q.items() if k in 'AB' or k[0] == 'c' or A.get(k) != x}
            parts[n] = q
        D = {'n': N, 'bones': {n: share((typ, '*' + n), r) for n, r in d['bones'].items()}, 'parts': parts}; c = {n[1:]: enc3(o, N, 0) for n, o in X.items() if n[0] == '*'}
        if c: D['c'] = c
        if 'fling' in d: D['f'] = enc(fling.track(d['fling'], FLOOR.get(typ + key)))
        out.setdefault(typ, {})[key] = D
        if key == 'A':
            if 'len' in d: D.update(len=d['len'], cuts={})
            if typ in G: D['cuts'] = {k: [p, [[round(float(x), 4) for x in q] for q in L]] for k, (p, L) in Car(typ).cuts().items()}
b = np.concatenate(B).astype('<i2').view(np.uint8); b = np.concatenate([b[0::2], b[1::2]]).tobytes(); j = json.dumps(out, separators=(',', ':')).encode(); z = pack(b + j)       # the list of tracks goes in behind the numbers
s = '// changes of shape, made in Blender: tools/transform-blender (chugo.py, grunt.py, then mkjs.py). Do not edit by hand\n' + f'const TFRAW={{n:{len(b)},j:{len(j)},d:"{base64.b64encode(z).decode()}"}};\n'
open(os.environ.get('TFJS', H + '/../../src/19a2-transform-data.js'), 'w').write(s); print(len(s), 'bytes')
# the inner sheets and the cuts: out/t_*.npz (build_inner.py) -> src/19a2b-transform-inner.js, same format as the robots' mechanics
import subprocess
if '--inner' in sys.argv: subprocess.run(['python3', H + '/pack_inner.py'], check=True)
