# The tow truck for the game: the same truck as build_tow.py, rebuilt with fewer points, taken apart along clean cuts into the panels that change shape,
# packed like the robots' mechanics (12 bytes a corner, meshoptimizer).   blender-python export_game.py  ->  out/tow.bin + tow.json ; node pack_tow.mjs -> src/08b3d-tow-mesh.js
import os, sys, json, re
D = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(D, 'build_tow.py')).read()
head, rest = src.split("exec(open(os.path.join(D, 'kit_t.py')).read())\n", 1)
exec(open(os.path.join(D, 'kit_t.py')).read())
# --- lighter kit; LIGHT=1: half the triangles, for a truck that is part of a robot in a fight
LT = os.environ.get('LIGHT') == '1'
_iso, _bev, _lathe, _tube, _ring, _tc, _rp = iso, bevel, lathe, tube, ring, tube_closed, rpoly
def iso(f, off, c, half, N=70): return _iso(f, off, c, half, (24 if LT else 48) if f.__name__ != 'nosef' else (20 if LT else 37))
def bevel(o, w, seg=2, ang=40): return _bev(o, w, 1, ang) if w >= (.009 if LT else .005) else o
def lathe(prof, n=48, M=None, closed=True): return _lathe(prof, (40 if n >= 64 else 20 if n >= 40 else 14) if LT else (64 if n >= 64 else 32 if n >= 40 else 20), M, closed)
def cyl(a, b, r, r2=None, n=28, c=0):
    M, L = between(a, b); r2 = r if r2 is None else r2; m = (40 if n >= 64 else 16 if r > .06 else 10) if LT else (64 if n >= 64 else 28 if r > .06 else 14); return _lathe([(0, 0), (0, r - c), (c, r), (L - c, r2), (L, r2 - c), (L, 0)] if c and r > .05 else [(0, 0), (0, r), (L, r2), (L, 0)], m, M)
def tube(P, r, n=10, smooth=0): return _tube(P, r, 6 if LT else 10, (3 if LT else 5) if smooth else 0)
def rpoly(P, r=.03, n=5): return _rp(P, r, 3 if LT else 5)
S_ = rest.split('MATS = dict(')[0]
S_ = re.sub(r"np\.linspace\(-1\.0, 1\.0, 40\)", "np.linspace(-1.0, 1.0, 18)", S_).replace('for k in range(20): put(\'winch\', \'cable\', ring((-.19 + k * .02, W[1], W[2]), .128, .0105, (1, 0, 0), 36, 6))', "put('winch', 'cable', cyl((-.2, W[1], W[2]), (.2, W[1], W[2]), .137))" if LT else "for k in range(20): put('winch', 'cable', ring((-.19 + k * .02, W[1], W[2]), .128, .0105, (1, 0, 0), 28, 5))")
S_ = S_.replace("for k in range(17):", "for k in range(0):" if LT else "for k in range(17):").replace("tot = sum(", "L = []; tot = sum(" if LT else "tot = sum(")
exec(S_)
# --- triangles in game coordinates, with their corners' normals
def soup(o):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); v = np.empty(n * 3, int); l = np.empty(n * 3, int); me.loop_triangles.foreach_get('vertices', v); me.loop_triangles.foreach_get('loops', l)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); cn = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get('vector', cn); f = lambda a, i: (lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1))(a.reshape(-1, 3)[i]).reshape(-1, 3, 3)
    return np.concatenate([f(co, v), f(cn, l)], 2)
def clip(T, ax, d, keep):
    """triangles cut at one plane: the side where keep * (p[ax] - d) >= 0"""
    if not len(T): return T
    s = keep * (T[:, :, ax] - d); s[np.abs(s) < 1e-6] = 0; full = (s >= 0).all(1); out = [T[full & (s > 0).any(1)]]; q = np.where(~full & (s > 0).any(1))[0]; R = []
    for i in q:
        P = []
        for k in range(3):
            a, b, u, v = T[i, k], T[i, (k + 1) % 3], s[i, k], s[i, (k + 1) % 3]
            if u >= 0: P.append(a)
            if u * v < 0: P.append(a + (b - a) * (u / (u - v)))
        R += [(P[0], P[k], P[k + 1]) for k in range(1, len(P) - 1)]
    if R: out.append(np.array(R))
    return np.concatenate(out)
def split(T, ax, d): return clip(T, ax, d, 1), clip(T, ax, d, -1)
OUT = {}
def give(p, m, T):
    if len(T): OUT.setdefault((p, m), []).append(T)
def give2(p, m, T):       # right and left half
    r, l = split(T, 0, 0.); give(p + 'R', m, r); give(p + 'L', m, l)
BX = .87; ZN, YN, YR, ZS = 2.55, 1.585, 2.432, -1.12
for (g, m), L in PARTS.items():
    for o in L:
        T = soup(o); lo, hi = T[:, :, :3].min((0, 1)), T[:, :, :3].max((0, 1)); c = (lo + hi) / 2; s = 'R' if c[0] > 0 else 'L'
        if g == 'cab':
            if m == 'amber': give('bar', m, T); continue
            up, dn = split(T, 1, YN); fr, bk = split(dn, 2, ZN); fr, lo_ = split(fr, 1, .985); give('nose', m, fr); give('floorF', m, lo_); a_, b_ = split(bk, 2, 1.17); give('floorF', m, a_); give('floorM', m, b_)
            rf, up = split(up, 1, YR); give2('hood', m, rf); w, b_ = split(up, 2, 1.5); give('rearWin', m, w); give('cabin', m, b_)
        elif g in ('doorR', 'doorL'):
            if m == 'chrome' or abs(c[0]) > 1.08 or lo[2] > 2.0 and m == 'black' and hi[2] > 2.45: give('mir' + s, m, T)
            else: a_, b_ = split(T, 1, 1.60); give('window' + s, m, a_); give(g, m, b_)
        elif g == 'wind': give('rearWin', m, T)
        elif g == 'back': give('cabin', m, T)
        elif g in ('grille', 'lamp', 'front'): give('nose', m, T)
        elif g == 'bumper':
            r, l = split(T, 0, 0.); a_, b_ = split(r, 0, BX); give('trunkR', m, b_); give('floorF', m, a_); a_, b_ = split(l, 0, -BX); give('trunkL', m, a_); give('floorF', m, b_)
        elif g[:4] == 'side':
            if m == 'black' and hi[0] - lo[0] > .2: give('floorR' + s, m, T)
            else: a_, b_ = split(T, 2, ZS); give('fender' + s, m, a_); a_, b_ = split(b_, 2, -2.40); give('quarter' + s, m, a_); give('plate' + s, m, b_)
        elif g[:6] == 'locker': give('lock' + s, m, T)
        elif g == 'bar': give('bar', m, T)
        elif g == 'tail': give('tail' + s, m, T)
        elif g == 'bed' and hi[2] < -2.9: give2('tail', m, T)
        elif g == 'outr': give('outr' + s, m, T) if abs(c[0]) > .98 and m != 'black' else give('floorM', m, T)
        elif g == 'lift': give('floorM', m, T)
        elif g == 'pole': give('post', m, T)
        elif g == 'hook': give('hook', m, T)
        elif g == 'winch': give('winch' if c[1] < 1.9 else 'boomA', m, T)
        elif g == 'crane':
            if c[2] > .1: give('post', m, T)
            elif c[2] < -2: give('boomB' if c[1] > 1 else 'floorM', m, T)
            else: give('floorM', m, T)
        elif g == 'boom':
            t = (c[2] - P0[2]) / (P1[2] - P0[2]); give('boomA' if t < .69 else 'boomB', m, T)
        elif g == 'cableb': give('hook' if c[2] < -2.3 and c[1] < 2.6 else 'floorM', m, T)
        elif g == 'wheel':
            if c[0] > 0: give(('wF' if c[2] > 0 else 'wR' if c[0] > .82 else 'wI'), m, T)
        elif g == 'well': give('floorF', m, T)
        else: give('floorM', m, T)
OFF0 = {'wF': (.90, .48, 3.22), 'wR': (.93, .48, -1.75), 'wI': (.70, .48, -1.75)}
# every part's own zero point: the middle of its box (wheels: the hub)
ON = {q for q, _ in OUT}; OFF = {}
for p in ON:
    P = np.concatenate([t for (q, _), L in OUT.items() if q == p for t in L])[:, :, :3].reshape(-1, 3); OFF[p] = tuple(((P.min(0) + P.max(0)) / 2).round(3))
OFF.update(OFF0)
for p in ('nose', 'floorF', 'cabin', 'rearWin', 'floorM', 'bar', 'post', 'boomA', 'boomB', 'winch', 'hook'): OFF[p] = (0., *OFF[p][1:])
H = []; B = b''; BB = {}
def octa(N):
    N = N / np.maximum(np.abs(N).sum(1, keepdims=True), 1e-12); u = N[:, :2].copy(); b = N[:, 2] < 0; u[b] = (1 - np.abs(N[b][:, 1::-1])) * np.where(N[b][:, :2] >= 0, 1, -1); k = np.round((u * .5 + .5) * 4095).astype(int); return np.stack([k[:, 0] >> 4, k[:, 1] >> 4, (k[:, 0] & 15) | (k[:, 1] & 15) << 4], 1)
tot = 0
for (p, m), L in sorted(OUT.items()):
    if p[-1] == 'L' and p[:-1] + 'R' in {q for q, _ in OUT}: continue      # the left side is the right one mirrored
    T = np.concatenate(L); P = T[:, :, :3].reshape(-1, 3); N = T[:, :, 3:].reshape(-1, 3)
    bb = BB.setdefault(p, [P.min(0), P.max(0)]); bb[0] = np.minimum(bb[0], P.min(0)); bb[1] = np.maximum(bb[1], P.max(0))
    if p in OFF: P = P - np.array(OFF[p])
    # corners at one place whose directions hardly differ share one: fewer points, and no hairline between the triangles that meet there
    key = np.unique(np.round(P / np.abs(P).max() * 32767).astype(int), axis=0, return_inverse=True)[1].ravel(); order = np.argsort(key, kind='stable'); N = N.copy(); st = np.r_[0, np.where(np.diff(key[order]))[0] + 1, len(order)]
    for a_, b_ in zip(st, st[1:]):
        q = order[a_:b_]
        while len(q): k_ = N[q] @ N[q[0]] > .985; k_[0] = True; w_ = q[k_]; v_ = N[w_].sum(0); N[w_] = v_ / max(np.linalg.norm(v_), 1e-9); q = q[~k_]
    s = float(np.abs(P).max()); A = np.concatenate([np.round(P / s * 32767), octa(N)], 1).astype(int); u, inv = np.unique(A, axis=0, return_inverse=True); I = inv.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    q = u[:, :3].astype(float); f = np.cross(q[I[:, 1]] - q[I[:, 0]], q[I[:, 2]] - q[I[:, 0]]); r = (f * N[np.unique(A, axis=0, return_index=True)[1]][I].sum(1)).sum(1) < 0; I[r] = I[r][:, [0, 2, 1]]      # splinters turned over by the rounding
    a = np.zeros(len(u), dtype=[('p', '<i2', 3), ('n', 'u1', 3), ('c', 'u1', 3)]); a['p'] = u[:, :3]; a['n'] = u[:, 3:]; vb = a.tobytes(); ib = I.astype('<u4').tobytes()
    H.append(dict(n=p + '|' + m, s=round(s, 5), nv=len(u), ni=I.size, v=len(B), i=len(B) + len(vb))); B += vb + ib; tot += len(I)
os.makedirs(D + '/out', exist_ok=True); open(D + '/out/tow.bin', 'wb').write(B); json.dump(dict(H=H, C={p: [float(x) for x in OFF[p]] for p in sorted(BB)}), open(D + '/out/tow.json', 'w'))
cnt = {}
for h in H: cnt[h['n'].split('|')[0]] = cnt.get(h['n'].split('|')[0], 0) + h['ni'] // 3
for p in sorted(BB): print(p.ljust(9), str(cnt[p]).rjust(6), OFF[p], BB[p][0].round(2), BB[p][1].round(2))
print('tris', tot, 'KB', len(B) // 1024)
