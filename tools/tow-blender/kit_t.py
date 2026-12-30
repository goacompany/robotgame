# small modelling kit for the tow truck: game coordinates (x across, y up, z forward) -> Blender (x, -z, y)
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
C = bpy.context; SC = C.scene; PI = math.pi
PARTS = {}                                  # (group, material) -> objects
def G(x, y, z): return Vector((x, -z, y))
def link(bm, name='o'):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); return o
def fixn(bm): bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def drop(*L):
    for o in L: bpy.data.objects.remove(o, do_unlink=True)
def copy(o): q = bpy.data.objects.new(o.name, o.data.copy()); SC.collection.objects.link(q); return q
def boo(o, b, op='DIFFERENCE', keep=False):
    """o cut by / joined with / kept inside b (closed solids)"""
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = b; m.solver = 'MANIFOLD'; C.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old)
    if not keep: drop(b)
    return o
def bevel(o, w, seg=2, ang=40):
    m = o.modifiers.new('v', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(ang); m.use_clamp_overlap = True; C.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); return o
def put(g, m, o, bev=0, seg=2, ang=40, smooth=35):
    if bev: bevel(o, bev, seg, ang)
    if smooth: o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(smooth))
    PARTS.setdefault((g, m), []).append(o); return o
def rpoly(P, r=.03, n=5):
    """outline with rounded corners: P [(a, b) or (a, b, r)]"""
    out = []
    for i, p in enumerate(P):
        rr = p[2] if len(p) > 2 else r; a = Vector(P[i - 1][:2]); c = Vector(P[(i + 1) % len(P)][:2]); b = Vector(p[:2])
        if rr <= 0: out.append(tuple(b)); continue
        u = (a - b).normalized(); v = (c - b).normalized(); th = math.acos(max(-1, min(1, u.dot(v))))
        if th > 3.1: out.append(tuple(b)); continue
        d = min(rr / math.tan(th / 2), (a - b).length * .49, (c - b).length * .49); p0 = b + u * d; p1 = b + v * d
        for k in range(n + 1): t = k / n; q = p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p1 * t * t; out.append((q.x, q.y))
    return out
def grow(P, d):
    """the outline moved out by d (in by -d)"""
    A = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))); s = 1 if A > 0 else -1; out = []; n = len(P)
    for i in range(n):
        a, b, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n]); u = (b - a); v = (c - b)
        if u.length < 1e-7 or v.length < 1e-7: out.append(P[i]); continue
        u.normalize(); v.normalize(); nu = Vector((u.y, -u.x)) * s; nv = Vector((v.y, -v.x)) * s; m = nu + nv; k = m.length_squared
        m = m * (2 / k) if k > .3 else nu; out.append((b.x + m.x * d, b.y + m.y * d))
    return out
AX = {'z': lambda p, t: (p[0], p[1], t), 'x': lambda p, t: (t, p[1], p[0]), 'y': lambda p, t: (p[0], t, p[1])}      # outlines: z (x,y), x (z,y), y (x,z)
def prism(P, a, b, ax='z', M=None):
    f = AX[ax]; bm = bmesh.new(); X = lambda q: G(*(M @ Vector(q))) if M is not None else G(*q)
    A = [bm.verts.new(X(f(p, a))) for p in P]; B = [bm.verts.new(X(f(p, b))) for p in P]; n = len(P); bm.faces.new(A); bm.faces.new(B[::-1])
    for i in range(n): bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]))
    return link(fixn(bm), 'prism')
def box(x0, x1, y0, y1, z0, z1, r=0, seg=3, M=None):
    bm = bmesh.new(); X = lambda q: G(*(M @ Vector(q))) if M is not None else G(*q)
    v = [bm.verts.new(X((x, y, z))) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([v[i] for i in q])
    o = link(fixn(bm), 'box'); return bevel(o, r, seg, 30) if r else o
def hullo(pts):
    bm = bmesh.new(); [bm.verts.new(G(*p)) for p in pts]; r = bmesh.ops.convex_hull(bm, input=bm.verts); k = {v for f in bm.faces for v in f.verts}
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in k], context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges); return link(fixn(bm), 'hull')
def between(a, b):
    """frame with its y axis from a to b, x kept level"""
    a, b = Vector(a), Vector(b); y = (b - a).normalized(); x = Vector((1, 0, 0)) if abs(y.x) < .9 else Vector((0, 0, 1)); z = x.cross(y).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = a; return M, (b - a).length
def beam(a, b, w, h, r=.006, w2=None, h2=None):
    """box section from a to b: w across, h the other way"""
    M, L = between(a, b); w2 = w if w2 is None else w2; h2 = h if h2 is None else h2
    o = hullo([tuple(M @ Vector((sx * ww / 2, y, sz * hh / 2))) for y, ww, hh in ((0, w, h), (L, w2, h2)) for sx in (1, -1) for sz in (1, -1)]); return bevel(o, r, 3, 30) if r else o
def lathe(prof, n=48, M=None, closed=True):
    """[(along, r)] turned round the y axis of M"""
    bm = bmesh.new(); R = []; M = M or Matrix()
    for k in range(n): a = 2 * PI * k / n; R.append([bm.verts.new(G(*(M @ Vector((r * math.cos(a), y, r * math.sin(a)))))) if r > 1e-6 else None for y, r in prof])
    cen = [bm.verts.new(G(*(M @ Vector((0, y, 0))))) if r <= 1e-6 else None for y, r in prof]; m = len(prof)
    for k in range(n):
        A, B = R[k], R[(k + 1) % n]
        for j in range(m if closed else m - 1):
            i = (j + 1) % m; q = [A[j] or cen[j], B[j] or cen[j], B[i] or cen[i], A[i] or cen[i]]; u = []
            [u.append(v) for v in q if v not in u]
            if len(u) > 2: bm.faces.new(u)
    return link(fixn(bm), 'lathe')
def cyl(a, b, r, r2=None, n=28, c=0):
    M, L = between(a, b); r2 = r if r2 is None else r2; return lathe([(0, 0), (0, r - c), (c, r), (L - c, r2), (L, r2 - c), (L, 0)] if c else [(0, 0), (0, r), (L, r2), (L, 0)], n, M)
def tube(P, r, n=10, smooth=0):
    """round wire along a line of points"""
    if smooth:
        Q = []; K = [P[0]] + list(P) + [P[-1]]
        for i in range(1, len(K) - 2):
            p = [Vector(K[i + j]) for j in (-1, 0, 1, 2)]
            for k in range(smooth): t = k / smooth; Q.append(.5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t ** 3))
        P = Q + [Vector(P[-1])]
    P = [Vector(p) for p in P]; bm = bmesh.new(); R = []; u = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if u is None: u = d.orthogonal().normalized()
        u = (u - d * u.dot(d)).normalized(); w = d.cross(u); R.append([bm.verts.new(G(*(p + (u * math.cos(2 * PI * k / n) + w * math.sin(2 * PI * k / n)) * r))) for k in range(n)])
    for A, B in zip(R, R[1:]):
        for k in range(n): bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); return link(fixn(bm), 'tube')
def ring(c, R, r, axis, n=28, m=8, sx=1.):
    """link of a chain / rim of a wheel: torus round `axis`, stretched by sx along `u`"""
    ax = Vector(axis).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); c = Vector(c); return tube_closed([c + u * math.cos(2 * PI * k / n) * R * sx + w * math.sin(2 * PI * k / n) * R for k in range(n)], ax, r, m)
def tube_closed(P, ax, r, m=8):
    bm = bmesh.new(); n = len(P); R = []
    for i in range(n):
        d = (P[(i + 1) % n] - P[i - 1]).normalized(); w = d.cross(ax).normalized(); R.append([bm.verts.new(G(*(P[i] + (ax * math.cos(2 * PI * k / m) + w * math.sin(2 * PI * k / m)) * r))) for k in range(m)])
    for i in range(n):
        A, B = R[i], R[(i + 1) % n]
        for k in range(m): bm.faces.new((A[k], A[(k + 1) % m], B[(k + 1) % m], B[k]))
    return link(fixn(bm), 'ring')
def mir(o):
    """the same on the other side"""
    q = copy(o)
    for v in q.data.vertices: v.co.x = -v.co.x
    q.data.flip_normals(); return q
def both(g, m, o, **k): q = mir(o); put(g, m, o, **k); put(g + 'L', m, q, **k)

# ---- smooth bodies given by a function: f(x, y, z) < 0 inside, close to a distance ----
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def grad(f, P, e=1e-4):
    g = np.stack([(f(*(P + d).T) - f(*(P - d).T)) / (2 * e) for d in np.eye(3) * e], 1); l = np.linalg.norm(g, axis=1); return g / np.maximum(l, 1e-9)[:, None], l
def iso(f, off, c, half, N=70):
    """closed mesh of the surface f = off, looked at from c; `half`: rough half sizes, they spread the points evenly"""
    c = np.array(c); half = np.array(half); V = {}; pts = []; F = []; t = np.tan(np.linspace(-1, 1, N + 1) * PI / 4)
    t = np.linspace(-1, 1, N + 1)
    for ax in range(3):
        for s in (1, -1):
            a, b = (ax + 1) % 3, (ax + 2) % 3; I = np.empty((N + 1, N + 1), int)
            for i in range(N + 1):
                for j in range(N + 1):
                    p = [0, 0, 0]; p[ax] = s; p[a] = t[i]; p[b] = t[j]; k = tuple(np.round(p, 6))
                    if k not in V: V[k] = len(pts); pts.append(p)
                    I[i, j] = V[k]
            for i in range(N):
                for j in range(N): q = (I[i, j], I[i + 1, j], I[i + 1, j + 1], I[i, j + 1]); F.append(q if s > 0 else q[::-1])
    D = np.array(pts, float) * half; lo = np.zeros(len(D)); hi = np.full(len(D), 2.2)
    def F_(P): v = f(*P.T); _, l = grad(f, P); return v / np.maximum(l, .3)
    for _ in range(26): m = (lo + hi) / 2; inside = F_(c + D * m[:, None]) < off; lo = np.where(inside, m, lo); hi = np.where(inside, hi, m)
    P = c + D * lo[:, None]; me = bpy.data.meshes.new('iso'); me.from_pydata([tuple(G(*p)) for p in P], [], F); o = bpy.data.objects.new('iso', me); SC.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); fixn(bm); bm.to_mesh(me); bm.free(); return o
def puti(g, m, o, f, tol=.9):
    """a piece cut from such a body: corners lying on it take its own exact normals, so no facet and no cut shows"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces)       # no hair-thin triangles from the cuts: they show as dots
    for _ in range(3): bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=6e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=6e-4); bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    me = o.data; me.shade_smooth(); n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); P = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1); g_, _ = grad(f, P); fv = f(*P.T); B = np.stack([g_[:, 0], -g_[:, 2], g_[:, 1]], 1)
    me.set_sharp_from_angle(angle=math.radians(30)); cn = [None] * len(me.loops); base = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get('vector', base); base = base.reshape(-1, 3)
    top, low = fv.max(), fv.min()
    for p in me.polygons:
        vs = list(p.vertices); N_ = np.array(p.normal); L = list(p.loop_indices); d = [float(B[v] @ N_) for v in vs]; flat = max(fv[vs]) - min(fv[vs]) < .004; on = flat and min(abs(x) for x in d) > tol
        if flat and not on and p.area < .02 * max(sum((co[a_] - co[b_]) ** 2) for a_ in vs for b_ in vs):      # a splinter left by a cut: its own direction is chance, that of the surface is right
            m_ = fv[vs].mean(); d = [1 if top - m_ < m_ - low else -1] * len(vs); on = True
        for l, v, x in zip(L, vs, d): cn[l] = tuple(B[v] * (1 if x > 0 else -1)) if on else tuple(N_)
    me.normals_split_custom_set(cn); PARTS.setdefault((g, m), []).append(o); return o
