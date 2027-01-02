# What sits on the inner sheets of the mass-production robots' panels while they change shape: ribs, hinges, rams, the radiator pack behind the nose. Placed on
# each car's own skin in Blender (nearest point of the sheet), kept as bare strips and tubes, because five cars of finished meshes would weigh a megabyte;
# lining() in 19a3-transform-clips.js builds them. Same list for all five cars, so g1, g2, g4, g5 are stored as steps from g3.
#   python3 grunt_kit.py   (a python with the bpy module)   ->  src/19a2c-transform-kit.js
import os, sys, json, math, zlib, base64
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from grunt_car import Car
SK = np.load(H + '/grunt-skin.npz'); V = lambda *a: np.array(a, float); nrm = lambda v: v / (np.linalg.norm(v) or 1)
GUN, GRA, STL, CHR, RUB, DRK = 0, 1, 2, 3, 4, 8             # palette of the robots' mechanics (mech_kit.py)
PLA = .022
class Kit:
    def __init__(s, t): s.car = Car(t); s.t = t; s.out = {}; s.cuts = s.car.cuts()
    def sheet(s, name, skin, planes):
        T = SK[f'{s.t}_{skin}'].astype(float) / 4000; s.L = s.out[name] = []; bm = bmesh.new()
        for t in T:
            P = [V(*p) for p in t]
            for a, b, c, d in planes:
                n = V(a, b, c); Q = []
                for i in range(len(P)):
                    p, q = P[i], P[(i + 1) % len(P)]; e, f = n @ p - d, n @ q - d
                    if e >= 0: Q.append(p)
                    if (e >= 0) != (f >= 0) and abs(e - f) > 1e-9: Q.append(p + (q - p) * (e / (e - f)))
                P = Q
                if len(P) < 3: break
            if len(P) > 2:
                try: bm.faces.new([bm.verts.new(p) for p in P])
                except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bmesh.ops.dissolve_degenerate(bm, dist=.002, edges=bm.edges); bm.faces.ensure_lookup_table()
        seen = set(); best = []                                      # only the big connected skins; trims and folded lips are left out
        for f in bm.faces:
            if f in seen: continue
            st = [f]; seen.add(f); L = []
            while st:
                g = st.pop(); L.append(g)
                for e in g.edges:
                    for h in e.link_faces:
                        if h not in seen: seen.add(h); st.append(h)
            best.append((sum(g.calc_area() for g in L), L))
        mx = max(a for a, _ in best); s.bv = BVHTree.FromPolygons([tuple(v.co) for a, L in best if a > .2 * mx for g in L for v in g.verts], faces(best, mx)); bm.free()
    def on(s, p, up=0):
        """the point of the inner sheet nearest to a place of the g3 car, and the way into the car"""
        q, n, i, d = s.bv.find_nearest(Vector(s.at(p))); q = V(*q); n = V(*n); w = V(-q[0], .45 - q[1], max(-1.6, min(1.6, q[2])) - q[2])
        if n @ w < 0: n = -n
        return q + n * (PLA + up), n
    def at(s, p): return (s.car.x(p[0]), p[1] if p[1] < .8 else s.car.y(p[1], 'side' if p[2] > -1.0 and p[2] < .7 else 'hood' if p[2] > 0 else 'deck'), s.car.z(p[2]))
    def strip(s, rings, pal): s.L.append((pal, [[list(p) for p in r] for r in rings]))
    def tube(s, a, b, r, pal): s.L.append((pal, (list(a), list(b), r)))
    def rib(s, *pts, w=.036, h=.022, pal=GRA, n=2):
        L = []
        for a, b in zip(pts, pts[1:]): L += [V(*a) + (V(*b) - V(*a)) * i / n for i in range(n)]
        Q = [s.on(p) for p in L + [V(*pts[-1])]]; R = []
        for i, (c, m) in enumerate(Q):
            d = nrm(Q[min(i + 1, len(Q) - 1)][0] - Q[max(i - 1, 0)][0]); t = nrm(np.cross(d, m)); R.append([c + t * w / 2 - m * .006, c + t * w * .3 + m * h, c - t * w * .3 + m * h, c - t * w / 2 - m * .006])
        s.strip(R, pal)
    def pad(s, c, a, b, h=.024, pal=STL):
        q, n = s.on(c); a = V(*a); b = V(*b); a = a - n * (a @ n); b = b - n * (b @ n)
        s.strip([[q + a * x - b - n * .006, q + a * x * .8 - b * .75 + n * h, q + a * x * .8 + b * .75 + n * h, q + a * x + b - n * .006] for x in (-1, 1)], pal)
    def box(s, x0, x1, y0, y1, z0, z1, pal):
        z0, z1 = s.car.z(z0), s.car.z(z1); s.strip([[V(x, y0, z1), V(x, y0, z0), V(x, y1, z0), V(x, y1, z1)] for x in (x0, x1)], pal)
    def ram(s, a, b, r=.013, up=.03):
        p, _ = s.on(a, up); q, _ = s.on(b, up); m = p + (q - p) * .55; s.tube(p, m, r, GUN); s.tube(m - (m - p) * .08, q, r * .6, CHR)
        for c in (a, b): s.pad(c, (0, .026, .018), (.02, 0, 0), up + .006, GRA)
    def hinge(s, a, b, r=.014, up=.010, n=3):
        a = V(*a); b = V(*b)
        for i in range(n): p, _ = s.on(a + (b - a) * (i + .15) / n, up); q, _ = s.on(a + (b - a) * (i + .85) / n, up); s.tube(p, q, r, STL if i % 2 else GRA)
def faces(best, mx):
    F = []; k = 0
    for a, L in best:
        if a <= .2 * mx: continue
        for g in L: m = len(g.verts); F.append(tuple(range(k, k + m))); k += m
    return F
def make(t):
    K = Kit(t); C = K.cuts; piece = lambda n: K.sheet(n, C[n][0] + 'R', C[n][1])
    zt = -2.36
    piece('tailA')
    for x in (.07, .30): K.rib((x, .40, zt), (x, .90, zt), n=10)
    K.rib((.03, .62, zt), (.35, .62, zt), w=.05); K.ram((.18, .42, zt), (.18, .80, zt)); K.hinge((.36, .58, zt), (.36, .9, zt), n=4); K.pad((.18, .84, zt), (.07, 0, 0), (0, .03, 0))
    piece('tailB')
    for x in (.45, .72): K.rib((x, .42, zt), (x, .88, zt), n=10)
    K.rib((.41, .64, zt), (.77, .64, zt), w=.05); K.ram((.58, .52, zt), (.58, .82, zt)); K.hinge((.79, .42, zt), (.79, .86, zt), n=4)
    piece('tailC')
    K.rib((.95, .40, -2.2), (.95, .88, -2.2), n=8); K.rib((.96, .42, -2.08), (.96, .84, -2.08), n=8); K.rib((.88, .62, -2.32), (.96, .62, -2.05), w=.05); K.ram((.95, .44, -2.26), (.95, .82, -2.12), up=.022)
    piece('tailD')
    for x in (.06, .30): K.rib((x, 1.04, -2.30), (x, 1.04, -2.06), n=1)
    K.rib((.03, 1.04, -2.16), (.34, 1.04, -2.16), w=.05); K.hinge((.03, 1.04, -2.31), (.34, 1.04, -2.31), n=4)
    piece('tailE')
    for x in (.44, .72): K.rib((x, 1.03, -2.28), (x, 1.03, -2.06), n=1)
    K.rib((.40, 1.03, -2.16), (.77, 1.03, -2.16), w=.05); K.hinge((.40, 1.03, -2.30), (.76, 1.03, -2.30), n=4)
    for k, z0, z1 in (('A', 1.57, 2.0), ('B', 1.12, 1.56), ('C', .68, 1.11), ('D', 1.57, 2.0), ('E', 1.12, 1.56), ('F', .68, 1.11)):
        piece('hood' + k); I = k in 'DEF'; m = (z0 + z1) / 2
        for x in ((.06, .32) if I else (.45, .68)): K.rib((x, .95, z0 + .03), (x, .95, z1 - .03), w=.036)
        a, b = (.03, .36) if I else (.41, .73); K.rib((a, .95, m), (b, .95, m), w=.05); x = (a + b) / 2; K.ram((x, .95, z0 + .06), (x, .95, m - .05)); K.pad((x, .95, (m + z1) / 2 + .02), (.06, 0, 0), (0, 0, .06), .016)
        for z in (z0 + .035, z1 - .035): K.rib((a, .95, z), (b, .95, z), w=.03, h=.018, pal=GUN)
    for k, a, b in (('A', .03, .36), ('B', .42, .74)):
        piece('trunk' + k); m = (a + b) / 2
        for z in (-2.0, -1.74): K.rib((a, 1.04, z), (b, 1.04, z), w=.034, h=.018)
        K.rib((m, 1.04, -1.98), (m, 1.04, -1.76), w=.05, h=.02, n=1); K.pad((m - .1, 1.04, -1.87), (.05, 0, 0), (0, 0, .05), .014); K.pad((m + .1, 1.04, -1.87), (.05, 0, 0), (0, 0, .05), .014)
    K.sheet('fender', 'fenderR', [])
    for z in (.70, .95): K.rib((.96, .36, z), (.94, .84, z), n=6)
    K.rib((.92, .86, .70), (.92, .88, 1.3), (.90, .86, 1.95), w=.05, h=.026, n=5); K.rib((.95, .5, 1.92), (.92, .80, 1.92), n=5); K.ram((.95, .42, .82), (.94, .78, .82)); K.rib((.95, .60, .66), (.95, .60, .98), w=.05, n=1)
    for z in (1.12, 1.62): K.pad((.92, .84, z), (0, .05, 0), (0, 0, .06), .03)
    K.sheet('quarter', 'quarterR', [])
    for z in (-.78, -1.02): K.rib((.95, .36, z), (.92, .88, z), n=6)
    K.rib((.92, .92, -.80), (.92, .94, -1.4), (.92, .92, -1.95), w=.05, h=.026, n=3); K.rib((.95, .56, -.76), (.95, .56, -1.06), w=.05, n=1); K.ram((.95, .40, -.90), (.93, .82, -.90))
    for z in (-1.2, -1.66): K.pad((.92, .90, z), (0, .05, 0), (0, 0, .06), .03)
    # radiator pack and cross members behind the grille (whole width)
    K.sheet('nose', 'nose', [])
    K.box(-.66, .66, .44, .52, 2.05, 2.15, GRA); K.box(-.62, .62, .74, .80, 2.03, 2.13, GRA); K.box(-.54, .54, .52, .74, 2.10, 2.18, DRK)
    for i in range(11): x = -.50 + i * .1; K.box(x - .014, x + .014, .53, .735, 2.075, 2.12, STL)
    for s in (1, -1):
        a = V(s * .27, .63, K.car.z(2.10)); K.tube(a, a - V(0, 0, .06), .105, GUN); K.tube(a - V(0, 0, .05), a - V(0, 0, .085), .045, STL)
        for x0, x1 in ((.60, .74),): K.tube(V(s * x0, .48, K.car.z(2.10)), V(s * x0, .66, K.car.z(2.06)), .024, GUN); K.tube(V(s * x0, .64, K.car.z(2.06)), V(s * x0, .78, K.car.z(2.03)), .015, CHR)
        K.tube(V(s * .04, .83, K.car.z(2.05)), V(s * .60, .79, K.car.z(2.03)), .018, RUB); K.tube(V(s * .04, .42, K.car.z(2.07)), V(s * .66, .46, K.car.z(2.08)), .02, RUB)
    return K.out
KS = {t: make(t) for t in ('g3', 'g1', 'g2', 'g4', 'g5')}; spec = {}; flat = {t: [] for t in KS}
for n in KS['g3']:
    spec[n] = [[p, len(d) if isinstance(d, list) else 0] for p, d in KS['g3'][n]]
    for t in KS:
        for p, d in KS[t][n]: assert isinstance(d, list) or math.dist(d[0], d[1]) > .004, (t, n, d)  # a tube without length has no direction: NaN in the game
        for p, d in KS[t][n]: flat[t] += [x for r in d for q in r for x in q] if isinstance(d, list) else [*d[0], *d[1], d[2]]
q = {t: np.round(np.array(v) * 4000).astype(int) for t, v in flat.items()}; N = len(q['g3']); assert all(len(v) == N for v in q.values())
b = np.concatenate([q['g3']] + [q[t] - q['g3'] for t in ('g1', 'g2', 'g4', 'g5')]).astype('<i2').view(np.uint8); b = np.concatenate([b[0::2], b[1::2]]).tobytes(); c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(b) + c.flush()
S = '// ribs, hinges and rams on the inner sheets of the mass-production robots, placed in Blender (tools/transform-blender/grunt_kit.py). Do not edit by hand\n// piece -> [palette, stations (0: a tube)]\nconst TFKIT=' + json.dumps(spec, separators=(',', ':')) + f',TFKIT_D={{w:{N},n:{len(b)},d:"{base64.b64encode(z).decode()}"}};\n'
open(H + '/../../src/19a2c-transform-kit.js', 'w').write(S); print({k: len(v) for k, v in spec.items()}, N, 'numbers per car', len(S), 'bytes')
