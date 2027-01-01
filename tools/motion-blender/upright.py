# Gladion's strokes (08i2, DUEL.A) without leaning back: the trunk is brought over his feet, legs and arms are solved anew. The blades keep their way in the world, the feet
# their place; a kick goes no higher than an upright body can lift it.   python3 upright.py   (duel_film.npz: the rows as the film gave them; made on the first run)
import os, re, math, base64, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', '..', 'src', '08i2-duel-data.js'); FILM = os.path.join(HERE, 'duel_film.npz')
W = 59; K = np.array([2000] * 3 + [4000] * (W - 3)); K[[54, 58]] = 1
t = open(SRC).read(); m = re.search(r'txU8\("([^"]+)"\)', t); n = int(re.search(r'n=(\d+)', t).group(1)); b = np.frombuffer(base64.b64decode(m.group(1)), np.uint8); h = len(b) // 2; v = (b[:h].astype(int) | b[h:].astype(int) << 8)
def undo(d, w, k): d = np.where(d > 32767, d - 65536, d).reshape(w, -1); c = np.cumsum(d, axis=1); c = (c + 32768) % 65536 - 32768; return c.T / k
if not os.path.exists(FILM): np.savez_compressed(FILM, A=undo(v[:n * W], W, K))
A = np.load(FILM)['A']; rest = v[n * W:]; out = A.copy()
def rot(e):
    x, y, z = e; cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
def eul(R, near):
    y = math.asin(max(-1, min(1, R[0, 2]))); a = np.array([math.atan2(-R[1, 2], R[2, 2]), y, math.atan2(-R[0, 1], R[0, 0])]); b = np.array([a[0] + math.pi, math.pi - y, a[2] + math.pi]); w = lambda q: near + (q - near + math.pi) % (2 * math.pi) - math.pi
    a, b = w(a), w(b); return a if abs(a - near).sum() <= abs(b - near).sum() else b
# turned (about up), nods, tips to the side
def ypr(R): p = math.asin(max(-1, min(1, -R[1, 2]))); return math.atan2(R[0, 2], R[2, 2]), p, math.atan2(R[1, 0], R[1, 1])
def Rypr(y, p, r): cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r); return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
soft = lambda x, lo, s=.10: lo + s * math.log1p(math.exp(min(50, (x - lo) / s)))         # never under lo, unchanged well above
def side(r, c): return r if abs(r) < c * .6 else math.copysign(c * .6 + c * .4 * math.tanh((abs(r) - c * .6) / (c * .4)), r)
LO, HI = np.array([-3.3, -1.5, -.35, -1.58]), np.array([1.0, 1.5, 1.75, -.04]); unit = lambda q: q / (np.linalg.norm(q) or 1); D = np.array([0, -1., 0]); rep = []
def arm(C, q, a0, last):
    """a0: the joints of the film -> the same ways of upper arm and forearm under the new chest"""
    def res(a): U = C[1] @ rot((a[0], q * a[1], q * a[2])); return np.concatenate([1.0 * (U @ D - C[2]), 1.6 * (U @ rot((a[3], 0, 0)) @ D - C[3]), .10 * (a - a0), .10 * (a - last)])
    a = np.clip(last, LO, HI); r = res(a); lam = 1e-2
    for _ in range(40):
        J = np.stack([(res(a + np.eye(4)[i] * 1e-4) - r) / 1e-4 for i in range(4)], 1); z = np.clip(a - np.linalg.solve(J.T @ J + lam * np.eye(4), J.T @ r), LO, HI); rn = res(z)
        if rn @ rn < r @ r: a, r, lam = z, rn, max(1e-6, lam * .4)
        else: lam *= 4
    return a
END = 745; lastA = {}; lastE = {}
ramp = lambda a, b, f: (lambda u: u * u * (3 - 2 * u))(max(0, min(1, (f - a) / (b - a))))
for f in range(END):
    dr = ramp(649, 657, f) * (1 - ramp(690, 700, f))      # the heel that comes down: through to the ground, his weight behind it
    R = A[f]; o = out[f]; k = 1 if f < 715 else 1 - (f - 715) / (END - 715); e = lambda i: R[i:i + 3]
    H = rot(e(6)); Wa = H @ rot(e(9)); C = Wa @ rot(e(12)); N = C @ rot(e(15)); Hd = N @ rot(e(18)); new = []
    for M, lo, c in ((H, -.02 + .06 * dr, .22), (Wa, .05 + .14 * dr, .24), (C, .12 + .24 * dr, .26)):
        y, p, r = ypr(M); p2, r2 = soft(p, lo), side(r, c); new.append(Rypr(y, p + (p2 - p) * k, r + (r2 - r) * k))
    H2, W2, C2 = new; near = lambda i: np.clip(out[f - 1][i:i + 3], -4.5, 4.5) if f else R[i:i + 3]
    o[6:9] = eul(H2, near(6)); o[9:12] = eul(H2.T @ W2, near(9)); o[12:15] = eul(W2.T @ C2, near(12))
    # he goes on looking where he looked, chin level
    y, p, r = ypr(Hd); p2 = p + (max(-.12, min(.22, p)) - p) * k; G = Rypr(y, p2, side(r, .25)); L = C2.T @ G; q = eul(L, np.zeros(3)); q = np.clip(q, (-.42, -.95, -.35), (.14, .95, .35)); ch = abs(C2 - C).max() > .02
    if ch: w = min(1, abs(C2 - C).max() / .15); nk, hd = q * .45, q * .55; o[15:18] = R[15:18] + (nk - R[15:18]) * w; o[18:21] = R[18:21] + (hd - R[18:21]) * w
    hp = np.array([R[3], R[4] + 3.08, R[5]]); far = 0
    # legs
    for i, q in ((27, 1), (42, -1)):
        T = H @ rot(e(i)); S = T @ rot(e(i + 3)); F = S @ rot(e(i + 6)); J = hp + H @ np.array([q * .40, -.16, 0]); Kn = J + T @ (D * 1.3); Ft = Kn + S @ (D * 1.49); J2 = hp + H2 @ np.array([q * .40, -.16, 0]); G = Ft.copy()
        if ch or True:
            air = max(0, min(1, (Ft[1] - .5) / .6)); top = hp[1] - .30; y = G[1]
            if y > top - .35: G[1] = top - .35 + .35 * math.tanh((y - top + .35) / .35)            # as high as the hip
            if q > 0 and dr > 0: g = ramp(651, 659, f) * (1 - ramp(690, 700, f)); G = G * (1 - g) + np.array([.34, .17, 1.72]) * g; air = max(0, min(1, (G[1] - .5) / .6))
            d = G - J2; l = np.linalg.norm(d); l2 = min(2.775, max(1.89, l))
            if air > 0 or l > l2: G = J2 + d / l * l2; far = max(far, l - l2 if air == 0 else 0); l = l2
            else: l = max(l, 1.70)
            for go in range(30):       # the thigh stays off the belly: a little over level at most, else the foot comes lower
                d = unit(G - J2); l = max(1.70, min(2.775, np.linalg.norm(G - J2))); ca = (1.3 ** 2 + l * l - 1.49 ** 2) / (2 * 1.3 * l); pole = (Kn - J) - ((Kn - J) @ d) * d; fw = H2[:, 2] - (H2[:, 2] @ d) * d; up = np.array([0, 1., 0]) - d[1] * d
                pole = unit(unit(pole) * min(1, np.linalg.norm(pole) / .15) + .25 * fw + .25 * air * up); a = math.acos(max(-1, min(1, ca))); th = unit(d * math.cos(a) + pole * math.sin(a)); v_ = H2.T @ th
                if k < 1 or math.atan2(v_[2], -v_[1]) < 1.50 or G[1] < .4: break
                G = G - np.array([0, .07, 0])
            K2 = J2 + th * 1.3; sh = unit(G - K2)
            X = T[:, 0] - (T[:, 0] @ th) * th; X2 = np.cross(th, sh); X2 = -X2 if X2 @ X < 0 else X2; X = unit(X2) if np.linalg.norm(X2) > .08 else unit(X); mk = lambda dn: np.stack([X, -dn, np.cross(X, -dn)], 1); T2, S2 = mk(th), mk(sh)
            F2 = F @ np.eye(3) if air < 1 else S2 @ rot(e(i + 6)); w = air
            if 0 < air < 1: u, _, vt = np.linalg.svd(F * (1 - w) + S2 @ rot(e(i + 6)) * w); F2 = u @ vt
            if q > 0 and dr > 0 and air < 1: F2 = F2 if g < .5 else Rypr(ypr(H2)[0] + .15, 0, 0)
            o[i:i + 3] = eul(H2.T @ T2, near(i)); o[i + 3:i + 6] = eul(T2.T @ S2, near(i + 3)); o[i + 6:i + 9] = np.clip(eul(S2.T @ F2, near(i + 6)), -1.0, 1.0)
    # arms
    for i, q in ((21, 1), (36, -1)):
        U = C @ rot(e(i)); Fo = U @ rot(e(i + 3)); a0 = np.array([R[i], q * R[i + 1], q * R[i + 2], R[i + 3]]); w = min(1, abs(C2 - C).max() / .05)
        a0 = np.clip(a0, LO - (0, 9, 9, 0), HI + (9, 9, 9, 0)); ls = lastA.get(i, a0)
        if w > 0: a = arm((0, C2, U @ D, Fo @ D), q, a0, ls * .5 + a0 * .5 if f else a0); a = a0 + (a - a0) * w
        else: a = a0
        lastA[i] = a; o[i:i + 3] = a[0], q * a[1], q * a[2]; o[i + 3] = a[3]
    if far > .05: rep.append((f, round(far, 2)))
    c2 = ypr(C2)[1]
print('feet out of reach', rep[:20], len(rep)); dd = np.abs(np.diff(out[:END], axis=0)); d0 = np.abs(np.diff(A[:END], axis=0))
nm = ['x', 'z', 'yaw', 'hx', 'hy', 'hz'] + [b + c for b in ('hips', 'waist', 'chest', 'neck', 'head') for c in 'xyz'] + [b + S + c for S in 'RL' for b in ('sh', 'el', 'th', 'kn', 'ft') for c in 'xyz']
use = lambda f: any(a <= f < b for a, b in ((24, 140), (180, 276), (484, 534), (604, 690)))
J = sorted(((round(dd[f, c], 2), round(d0[f, c], 2), nm[c], f) for f in range(END - 1) for c in range(51) if use(f) and dd[f, c] > .35 and dd[f, c] > d0[f, c] + .15), reverse=True); print('jumps', J[:24], len(J))
assert abs(np.round(out * K)).max() < 32768, abs(out[:, :51]).max(0)
ch = np.diff(np.round(out * K).astype(int), axis=0, prepend=0).T.ravel(); u = np.concatenate([ch & 65535, rest]); s = base64.b64encode(bytes((u & 255).astype(np.uint8)) + bytes((u >> 8).astype(np.uint8))).decode()
open(SRC, 'w').write(t[:m.start(1)] + s + t[m.end(1):]); print('wrote', len(s))
# check: where the feet are now against the film
def feet(R): hp = np.array([R[3], R[4] + 3.08, R[5]]); H = rot(R[6:9]); r = []; [r.append(hp + H @ np.array([q * .4, -.16, 0]) + H @ rot(R[i:i + 3]) @ (D * 1.3) + H @ rot(R[i:i + 3]) @ rot(R[i + 3:i + 6]) @ (D * 1.49)) for i, q in ((27, 1), (42, -1))]; return r
bad = [(f, S, round(float(np.linalg.norm(a - b)), 2), [round(float(x), 2) for x in a], [round(float(x), 2) for x in b]) for f in range(END) if use(f) for S, a, b in zip('RL', feet(A[f]), feet(out[f])) if np.linalg.norm(a - b) > .25]
print('feet moved', len(bad), *bad[::9], sep='\n')
