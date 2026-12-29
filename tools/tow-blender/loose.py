# nothing may float: every piece must touch (or come within 8 mm of) another, all of them in one body
from mathutils.bvhtree import BVHTree
OB = [o for L in PARTS.values() for o in L]; T = []
for o in OB:
    me = o.data; me.calc_loop_triangles(); V = [v.co.copy() for v in me.vertices]; F = [tuple(t.vertices) for t in me.loop_triangles]
    lo = Vector([min(v[i] for v in V) - .01 for i in range(3)]); hi = Vector([max(v[i] for v in V) + .01 for i in range(3)])
    S_ = V + [(V[a] + V[b] + V[c]) / 3 for a, b, c in F]; T.append((BVHTree.FromPolygons(V, F), lo, hi, S_))
par = list(range(len(OB)))
def root(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for i in range(len(OB)):
    for j in range(i + 1, len(OB)):
        A, B = T[i], T[j]
        if root(i) == root(j) or any(A[2][k] < B[1][k] or B[2][k] < A[1][k] for k in range(3)): continue
        hit = bool(A[0].overlap(B[0]))
        if not hit:
            for a, b in ((A, B), (B, A)):
                for v in a[3]:
                    if all(b[1][k] <= v[k] <= b[2][k] for k in range(3)) and b[0].find_nearest(v, .008)[0] is not None: hit = True; break
                if hit: break
        if hit: par[root(i)] = root(j)
G_ = {}
for i, o in enumerate(OB): G_.setdefault(root(i), []).append(o.name)
L_ = sorted(G_.values(), key=len, reverse=True); print('bodies', len(L_), [(len(g), g[:3]) for g in L_[1:12]])
