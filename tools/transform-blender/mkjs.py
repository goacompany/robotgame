# packs the baked clips (chugo-a.json, out/g1-a.json ...) into src/19a2-transform-data.js: 16-bit numbers, every channel as steps from sample to sample,
# all low bytes, then all high bytes, deflated, base64. A track is [offset, samples].        python3 mkjs.py
import json, os, sys, base64, zlib
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from grunt_car import Car
G = ['g1', 'g2', 'g3', 'g4', 'g5']; out = {}; B = []; at = 0; seen = {}
def enc(rows):
    global at
    a = np.round(np.array(rows, float) * 5000).astype(np.int64).T; d = np.diff(a, axis=1, prepend=0).astype(np.int16).ravel(); k = d.tobytes()
    if k not in seen: seen[k] = [at, len(rows)]; B.append(d); at += len(d)
    return seen[k]
for key, typ, f in (('A', 'speed', 'chugo-a.json'),) + tuple(('A', g, f'out/{g}-a.json') for g in G) + (('A', 'mixer', 'mixer-a.json'),):
    d = json.load(open(os.environ.get('TFOUT_' + typ, f'{H}/{f}'))); parts = {}
    for n, p in d['parts'].items(): q = dict(p); q['A'] = enc(p['A']); q['B'] = enc(p['B']); parts[n] = q
    out.setdefault(typ, {})[key] = {'n': d['n'], 'bones': {n: enc(r) for n, r in d['bones'].items()}, 'parts': parts}
    if 'len' in d: out[typ][key].update(len=d['len'], cuts={})
    if typ in G: out[typ][key]['cuts'] = {k: [p, [[round(float(x), 4) for x in q] for q in L]] for k, (p, L) in Car(typ).cuts().items()}
b = np.concatenate(B).astype('<i2').view(np.uint8); b = np.concatenate([b[0::2], b[1::2]]).tobytes(); c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(b) + c.flush()
s = '// changes of shape, made in Blender: tools/transform-blender (chugo.py, grunt.py, then mkjs.py). Do not edit by hand\nconst TFDATA=' + json.dumps(out, separators=(',', ':')) + f',TFRAW={{n:{len(b)},d:"{base64.b64encode(z).decode()}"}};\n'
open(os.environ.get('TFJS', H + '/../../src/19a2-transform-data.js'), 'w').write(s); print(len(s), 'bytes')
# the inner sheets and the cuts: out/t_*.npz (build_inner.py) -> src/19a2b-transform-inner.js, same format as the robots' mechanics
import subprocess
if '--inner' in sys.argv: subprocess.run(['python3', H + '/pack_inner.py'], check=True)
