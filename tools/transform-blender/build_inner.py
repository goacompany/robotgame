# What is behind the panels while Chugo changes shape: every cut piece gets a pressed inner sheet that follows its skin, with ribs, hinges and rams, so that no
# panel is a sheet of paint; the nose carries the radiator pack; the wheel struts. Only drawn during the change.
#   python3 build_inner.py [names]   (a python with the bpy module)  ->  out/*.npz, then pack_inner.py
import os, sys, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, H + '/../mech-blender')
from mech_kit import *
from cuts import CUTS
SK = np.load(H + '/chugo-skin.npz')
def clip(T, planes):
    out = [list(t) for t in T]
    for a, b, c, d in planes:
        n = V(a, b, c); R = []
        for P in out:
            Q = []
            for i in range(len(P)):
                p, q = P[i], P[(i + 1) % len(P)]; e, f = n @ p - d, n @ q - d
                if e >= 0: Q.append(p)
                if (e >= 0) != (f >= 0) and abs(e - f) > 1e-9: Q.append(p + (q - p) * (e / (e - f)))
            if len(Q) > 2: R.append(Q)
        out = R
    return np.array([(P[0], P[i], P[i + 1]) for P in out for i in range(1, len(P) - 1)], float).reshape(-1, 3, 3)
def inward(p):                       # towards the middle of the car
    return V(0, .45, max(-1.75, min(1.7, p[2]))) - p
class Sheet:
    """the inner sheet behind a piece of skin: closed plate d0..d1 behind the paint"""
    def __init__(s, M, skin, planes, pal=GUN, d0=.006, d1=.026, faces=220):
        T = clip(SK[skin].astype(float), planes); s.skin = T
        bm = bmesh.new()
        for t in T:
            vs = [bm.verts.new(p) for p in t]
            try: bm.faces.new(vs)
            except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bmesh.ops.dissolve_degenerate(bm, dist=.002, edges=bm.edges)
        # only the big connected skins; trims and folded lips are left out
        seen = set(); best = []
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            if f in seen: continue
            st = [f]; seen.add(f); L = []
            while st:
                g = st.pop(); L.append(g)
                for e in g.edges:
                    for h in e.link_faces:
                        if h not in seen: seen.add(h); st.append(h)
            best.append((sum(g.calc_area() for g in L), L))
        mx = max(a for a, _ in best); kill = [g for a, L in best if a < .25 * mx for g in L]; bmesh.ops.delete(bm, geom=kill, context='FACES')
        me = bpy.data.meshes.new('q'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('q', me); bpy.context.scene.collection.objects.link(ob)
        if len(me.polygons) > faces: m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = faces / len(me.polygons)
        dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg).to_mesh(); bm = bmesh.new(); bm.from_mesh(e); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); bm.verts.ensure_lookup_table()
        P = [np.array(v.co) for v in bm.verts]; F = []; N = [V(0, 0, 0) for _ in P]
        for f in bm.faces:
            q = [v.index for v in f.verts]; n = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]])
            if n @ inward(sum(P[i] for i in q) / 3) < 0: q = q[::-1]; n = -n
            F.append(q)
            for i in q: N[i] = N[i] + n
        N = [nrm(n) for n in N]; k = len(P); A = [p + n * d1 for p, n in zip(P, N)]; B = [p + n * d0 for p, n in zip(P, N)]
        ed = {}
        for q in F:
            for i in range(3): ed[(q[i], q[(i + 1) % 3])] = 1
        rim = [(a, b) for a, b in ed if (b, a) not in ed]
        fs = [tuple(q) for q in F] + [tuple(i + k for i in q[::-1]) for q in F] + [(b, a, a + k, b + k) for a, b in rim]
        c0 = sum(A[i] for i in F[0]) / 3; M.add(A + B, fs, [pal] * len(F) + [DRK] * len(F) + [EDG] * len(rim), out=N[F[0][0]], ang=30)
        s.bv = BVHTree.FromPolygons([tuple(p) for p in A], F); s.M = M; bm.free(); bpy.data.objects.remove(ob)
    def on(s, p, up=0):
        q, n, i, d = s.bv.find_nearest(Vector(p)); q = np.array(q); n = np.array(n)
        if n @ inward(q) < 0: n = -n
        return q + n * up, n
    def rib(s, pts, w=.034, h=.03, pal=GRA, n=5):
        """a pressed rib along the points"""
        L = []
        for a, b in zip(pts, pts[1:]):
            for i in range(n): L.append(V(*a) + (V(*b) - V(*a)) * i / n)
        L.append(V(*pts[-1])); Q = [s.on(p) for p in L]
        for (a, na), (b, nb) in zip(Q, Q[1:]):
            if np.linalg.norm(b - a) < .01: continue
            d = nrm(b - a); t = nrm(np.cross(d, nrm(na + nb))); a = a - d * .004; b = b + d * .004
            s.M.hull([c + t * w / 2 * k + m * u for c, m in ((a, na), (b, nb)) for k, u in ((1, -.006), (-1, -.006), (.6, h), (-.6, h))], pal, .003)
    def pad(s, c, a, b, h=.03, pal=STL, r=.004):
        """a plate on the sheet: centre, half sizes along two directions"""
        q, n = s.on(c); a = V(*a); b = V(*b); a = a - n * (a @ n); b = b - n * (b @ n)
        s.M.hull([q + a * x + b * y + n * u for x, y, u in ((1, 1, -.01), (1, -1, -.01), (-1, 1, -.01), (-1, -1, -.01), (.8, .75, h), (.8, -.75, h), (-.8, .75, h), (-.8, -.75, h))], pal, r)
    def ram(s, a, b, r=.018, up=.045):
        p, _ = s.on(a, up); q, _ = s.on(b, up); s.M.ram(p, q, r)
        for c in (a, b): s.pad(c, (0, .028, .02), (.022, 0, 0) if abs(a[0] - b[0]) < .1 else (0, 0, .024), up + .006, GRA)
    def hinge(s, a, b, r=.017, up=.012, n=3):
        a = V(*a); b = V(*b)
        for i in range(n):
            p, _ = s.on(a + (b - a) * (i + .18) / n, up); q, _ = s.on(a + (b - a) * (i + .82) / n, up); s.M.cyl(p, q, r, STL if i % 2 else GRA, 10, .004)
def low(f):                          # the pieces of the tail lie flat on each other: low ribs
    def g(M):
        o = Sheet.rib.__defaults__; Sheet.rib.__defaults__ = (.034, .018) + o[2:]
        try: f(M)
        finally: Sheet.rib.__defaults__ = o
    return g
@low
def tailA(M):
    s = Sheet(M, 'tailR', CUTS['tailA'][1], faces=120)
    for x in (.07, .29): s.rib([(x, .40, -2.2), (x, .90, -2.2)])
    s.rib([(.03, .60, -2.2), (.33, .60, -2.2)], .05, .024); s.ram((.18, .42, -2.2), (.18, .80, -2.2), .013, .02); s.hinge((.355, .40, -2.2), (.355, .9, -2.2), n=5); s.pad((.18, .72, -2.2), (.07, 0, 0), (0, .05, 0), .024, STL)
@low
def tailB(M):
    s = Sheet(M, 'tailR', CUTS['tailB'][1], faces=120)
    for x in (.44, .72): s.rib([(x, .42, -2.2), (x, .90, -2.2)])
    s.rib([(.40, .62, -2.2), (.77, .62, -2.2)], .05, .024); s.ram((.58, .46, -2.2), (.58, .84, -2.2), .013, .02); s.hinge((.365, .44, -2.2), (.365, .86, -2.2), n=5); s.hinge((.79, .42, -2.2), (.79, .88, -2.2), n=5)
@low
def tailC(M):
    s = Sheet(M, 'tailR', CUTS['tailC'][1], faces=120)
    s.rib([(.86, .40, -2.0), (.85, .88, -2.0)]); s.rib([(.86, .42, -1.88), (.86, .84, -1.88)]); s.rib([(.84, .62, -2.16), (.88, .62, -1.86)], .05, .024); s.ram((.85, .44, -2.1), (.85, .82, -1.94), .013, .02)
@low
def tailD(M):
    s = Sheet(M, 'tailR', CUTS['tailD'][1], faces=80)
    for x in (.06, .30): s.rib([(x, .95, -2.14), (x, .95, -1.83)])
    s.rib([(.03, .95, -1.96), (.33, .95, -1.96)], .05, .03); s.ram((.18, .95, -2.12), (.18, .95, -1.86), .012, .018); s.hinge((.03, .95, -2.17), (.33, .95, -2.17), n=5)
@low
def tailE(M):
    s = Sheet(M, 'tailR', CUTS['tailE'][1], faces=80)
    for x in (.42, .72): s.rib([(x, .94, -2.12), (x, .94, -1.88)])
    s.rib([(.39, .94, -1.98), (.77, .94, -1.98)], .05, .03); s.ram((.57, .94, -2.12), (.57, .94, -1.88), .012, .018); s.hinge((.39, .94, -2.16), (.76, .94, -2.16), n=5)
def hood(M, k, z0, z1):
    s = Sheet(M, 'hoodR', CUTS['hood' + k][1], faces=70); m = (z0 + z1) / 2; I = k in 'DEF'
    for x in ((.06, .29) if I else (.45, .68)): s.rib([(x, .9, z0 + .03), (x, .9, z1 - .03)], .036, .022)
    s.rib([(.03, .9, m), (.35, .9, m)] if I else [(.39, .9, m), (.71, .9, m)], .05, .026); x = .17 if I else .565; s.ram((x, .9, z0 + .05), (x, .9, z1 - .05), .012, .03)
def hoodA(M): hood(M, 'A', 1.51, 1.96)
def hoodB(M): hood(M, 'B', 1.05, 1.51)
def hoodC(M): hood(M, 'C', .6, 1.05)
def hoodD(M): hood(M, 'D', 1.51, 1.96)
def hoodE(M): hood(M, 'E', 1.05, 1.51)
def hoodF(M): hood(M, 'F', .6, 1.05)
def fender(M, k, z0, z1, lo):
    s = Sheet(M, 'fenderR', CUTS['fender' + k][1], faces=140)
    for z in (z0 + .06, (z0 + z1) / 2, z1 - .06): s.rib([(.88, lo, z), (.86, .84, z), (.77, .88, z)], .034, .024)
    s.rib([(.88, .82, z0 + .03), (.88, .82, z1 - .03)], .05, .03)
    if k != 'B': s.ram((.88, .40, z0 + .12), (.88, .74, z1 - .12), .014, .035)
def fenderA(M): fender(M, 'A', 1.47, 1.96, .42)
def fenderB(M): fender(M, 'B', .98, 1.47, .82)
def fenderC(M): fender(M, 'C', .48, .98, .36)
def nose(M):
    s = Sheet(M, 'nose', [(1, 0, 0, 0), (0, 0, -1, -2.31)], faces=260)
    # cross member and radiator pack behind the grille
    M.box(.0, .70, .46, .54, 2.10, 2.20, GRA, .012); M.box(.0, .66, .74, .80, 2.08, 2.18, GRA, .012); M.box(.04, .56, .52, .76, 2.14, 2.24, DRK, .004)
    for i in range(9): M.box(.06 + i * .056, .085 + i * .056, .535, .745, 2.118, 2.15, STL, .002)
    for x in (.17, .43): M.turn((x, .64, 2.14), (x, .64, 2.05), [(0, .10, GUN), (.03, .10, GUN), (.03, .085, DRK), (.05, .085, DRK), (.05, .045, STL), (.09, .035, GRA)], 14, .004)
    M.ram((.62, .50, 2.12), (.62, .78, 2.02), .024); M.ram((.74, .42, 2.10), (.74, .74, 2.0), .02)
    M.tube([(.02, .79, 2.06), (.2, .82, 2.02), (.46, .81, 2.05), (.62, .70, 2.10)], .018, RUB, 6, 3); M.tube([(.02, .44, 2.12), (.25, .42, 2.04), (.52, .44, 2.06), (.70, .5, 2.12)], .022, RUB, 6, 3)
    for z in (2.0, 2.12): s.rib([(.05, .86, z), (.80, .82, z)], .034, .024)
def quarter(M):
    s = Sheet(M, 'quarterR', [(0, -1, 0, -.95)], faces=240)
    s.rib([(.86, .36, -.58), (.84, .88, -.58)]); s.rib([(.86, .36, -.80), (.84, .88, -.80)]); s.rib([(.88, .90, -.62), (.90, .92, -1.4), (.88, .90, -1.88)], .05, .03); s.rib([(.86, .55, -.55), (.86, .55, -.9)], .05, .03); s.ram((.86, .40, -.69), (.84, .82, -.69), .016)
def barrel(M):                       # wheel strut, two parts that slide in one another: outer tube from the chest (0) upwards, rod from the wheel (0) downwards
    M.turn((0, -.05, 0), (0, .46, 0), [(0, .04, GRA), (.03, .055, GUN), (.36, .055, GUN), (.37, .062, STL), (.43, .062, STL), (.45, .048, DRK), (.51, .040, DRK)], 12, .004); M.box(-.05, .05, -.06, .03, -.034, .034, GRA, .01)
def rod(M):
    M.turn((0, .03, 0), (0, -.52, 0), [(0, .034, GRA), (.05, .034, GRA), (.06, .026, CHR), (.55, .026, CHR)], 10, .003); M.box(-.05, .05, -.035, .05, -.04, .04, GUN, .012)
ALL = {k: v for k, v in list(globals().items()) if k in CUTS or k in ('nose', 'quarter', 'barrel', 'rod')}
if __name__ == '__main__':
    os.makedirs(H + '/out', exist_ok=True)
    for n in (sys.argv[1:] or [k for k in ALL if not k.startswith('glass')]):
        r = {}
        for q, fine in (('f', True), ('l', False)):
            M = Mech(n, fine); ALL[n](M); occ = []
            if n in CUTS: occ = [clip(SK[CUTS[n][0] + ('' if CUTS[n][0] == 'rearWin' else 'R')].astype(float), CUTS[n][1])]
            elif n in ('nose', 'quarter'): occ = [SK[n if n == 'nose' else n + 'R'].astype(float)]
            M.done(occ, rays=24); r.update({q + k: v for k, v in zip('PNCAI', M.out)}); r[q + 'E'] = np.zeros(len(M.out[0]))
        np.savez(f'{H}/out/t_{n}.npz', **r); print(n, len(r['fI']), 'tris', len(r['lI']), 'light', flush=True)
