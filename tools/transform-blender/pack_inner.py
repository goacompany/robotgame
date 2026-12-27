# out/t_*.npz (build_inner.py) and the cuts -> src/19a2b-transform-inner.js: vertex data as in tools/mech-blender/pack.py, packed by pack_inner.mjs
import os, json, subprocess, numpy as np
from cuts import CUTS
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); B = b''; R = []
def octa(N):
    N = N / np.maximum(np.abs(N).sum(1, keepdims=True), 1e-12); u = N[:, :2].copy(); b = N[:, 2] < 0; u[b] = (1 - np.abs(N[b][:, 1::-1])) * np.where(N[b][:, :2] >= 0, 1, -1); k = np.round((u * .5 + .5) * 4095).astype(int)
    return np.stack([k[:, 0] >> 4, k[:, 1] >> 4, (k[:, 0] & 15) | (k[:, 1] & 15) << 4], 1)
for f in sorted(os.listdir(O)):
    if not f.startswith('t_') or not f.endswith('.npz'): continue
    z = np.load(os.path.join(O, f)); P = np.concatenate([z['fP'], z['lP']]); s = float(np.abs(P).max()); nf = len(z['fP'])
    a = np.zeros(len(P), dtype=[('p', '<i2', 3), ('n', 'u1', 3), ('c', 'u1'), ('a', 'u1'), ('z', 'u1')]); a['p'] = np.round(P / s * 32767); a['n'] = octa(np.concatenate([z['fN'], z['lN']]))
    a['c'] = np.concatenate([z['fC'], z['lC']]); a['a'] = np.round(np.clip(np.concatenate([z['fA'], z['lA']]), 0, 1) * 31) * 8
    I = np.concatenate([z['fI'].ravel(), z['lI'].ravel() + nf]).astype('<u4'); vb = a.tobytes(); R.append(dict(n=f[:-4], s=round(s, 5), nv=len(P), ni=len(I), nf=int(z['fI'].size), v=len(B), i=len(B) + len(vb))); B += vb + I.tobytes()
open(O + '/inner.bin', 'wb').write(B); json.dump(R, open(O + '/inner.json', 'w')); json.dump({k: [p, [[round(float(x), 4) for x in q] for q in L]] for k, (p, L) in CUTS.items()}, open(O + '/cuts.json', 'w'), separators=(',', ':'))
subprocess.run(['node', os.path.dirname(O) + '/pack_inner.mjs'], check=True)
