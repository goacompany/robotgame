# packs the baked clips (chugo-a.json) into src/19a2-transform-data.js: numbers as 16-bit integers, base64        python3 mkjs.py
import json, os, base64, array
H = os.path.dirname(os.path.abspath(__file__)); out = {}
def enc(rows):
    a = array.array('h', [round(x * 5000) for r in rows for x in r]); return base64.b64encode(a.tobytes()).decode()
for key, typ, f in (('A', 'speed', 'chugo-a.json'),):
    d = json.load(open(os.environ.get('TFOUT', f'{H}/{f}'))); parts = {}
    for n, p in d['parts'].items(): q = dict(p); q['A'] = enc(p['A']); q['B'] = enc(p['B']); parts[n] = q
    out.setdefault(typ, {})[key] = {'n': d['n'], 'bones': {n: enc(r) for n, r in d['bones'].items()}, 'parts': parts}
s = '// change of shape, made in Blender: tools/transform-blender (chugo.py, then mkjs.py). Do not edit by hand\nconst TFDATA=' + json.dumps(out, separators=(',', ':')) + ';\n'
open(os.environ.get('TFJS', H + '/../../src/19a2-transform-data.js'), 'w').write(s); print(len(s), 'bytes')
# the inner sheets and the cuts: out/t_*.npz (build_inner.py) -> src/19a2b-transform-inner.js, same format as the robots' mechanics
import sys, subprocess
if '--inner' in sys.argv: subprocess.run(['python3', H + '/pack_inner.py'], check=True)
