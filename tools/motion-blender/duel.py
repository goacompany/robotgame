# A fight scene of two robots made as one piece: both bodies stand in one world (z: from Gladion to the enemy, x: Gladion's side R, y up; Chugo units), on one clock.
# Keys hold the trunk and where blade, forearm or fist has to be (solved here onto the arm), feet stand in the world and only move when they step.
# python3 duel.py out.json   ->  per 1/60 s and body: x, z, yaw of the place he stands on, hips offset, 15 joints (game Euler)
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import bpy, rig, bake
from clips import foot
FPS = 60; PI = math.pi
SP = ('hips', 'waist', 'chest', 'neck', 'head')


def rot(e):
    x, y, z = e; cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


V = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) or 1)


class Pose:
    """trunk of a body at one moment"""
    def __init__(s, k):
        x, z, yaw = k['at']; s.R = rot((0, yaw, 0)); s.o = V(x, 0, z); M = s.R @ rot(k['hips']); p = s.o + s.R @ V(k['hp'][0], 3.08 + k['hp'][1], k['hp'][2]); s.hip = (M, p)
        p = p + M @ V(0, .26, 0); M = M @ rot(k['waist']); s.waist = (M, p); p = p + M @ V(0, .45, 0); M = M @ rot(k['chest']); s.chest = (M, p); s.arm = {}
    def pt(s, b, *v): M, p = getattr(s, b); return p + M @ V(*v)
    def fk(s, q, S, a):
        M, _ = s.chest; sh = s.pt('chest', q * 1.02, .72, 0); A = M @ rot((a[0], q * a[1], q * a[2])); el = sh + A @ V(0, -.8, 0); F = A @ rot((a[3], 0, 0)); return sh, el, F
    def fore(s, S, k, out=0): el, F = s.arm[S]; return el + F @ V(0, -k, out)


LO, HI = V(-3.3, -1.5, -.35, -2.35), V(1.0, 1.5, 1.75, -.04)


def solve(P, S, g, last):
    """g: ('d', upper, fore) ways in his own space | ('w', point, k, fore way in the world, weight) the point k below the elbow lies there | plain (x, y, z, el)"""
    q = 1 if S == 'R' else -1
    if g[0] == 'd':
        u, f = unit(P.R @ V(q * g[1][0], *g[1][1:])), unit(P.R @ V(q * g[2][0], *g[2][1:]))
        def res(a):
            sh, el, F = P.fk(q, S, a); return np.concatenate([(el - sh) / .8 - u, F @ V(0, -1, 0) - f, .04 * (a - last)])
    elif g[0] == 'w':
        T, k, f, w = V(*g[1]), g[2], unit(g[3]), g[4] if len(g) > 4 else .25
        def res(a):
            sh, el, F = P.fk(q, S, a); return np.concatenate([3 * (el + F @ V(q * .25 if k > 1.2 else 0, -k, 0) - T), w * (F @ V(0, -1, 0) - f), .05 * (a - last)])
    else: a = V(*g); s = P.fk(q, S, a); P.arm[S] = (s[1], s[2]); return a, 0
    best = None
    for st in [last, V(-1.5, 0, .3, -1), V(-2.6, 0, .4, -.8), V(-.6, .5, .6, -1.2), V(-1.4, -.9, .4, -1), V(-.5, 0, 1.2, -.6), V(.4, 0, .4, -1)]:
        a = np.clip(st, LO, HI); lam = 1e-2; r = res(a)
        for _ in range(60):
            J = np.stack([(res(a + np.eye(4)[i] * 1e-4) - r) / 1e-4 for i in range(4)], 1); n = np.clip(a - np.linalg.solve(J.T @ J + lam * np.eye(4), J.T @ r), LO, HI); rn = res(n)
            if rn @ rn < r @ r: a, r, lam = n, rn, max(1e-6, lam * .4)
            else: lam *= 4
        c = r @ r + .004 * float((a - last) @ (a - last))
        if best is None or c < best[0]: best = (c, a)
    a = best[1]; s = P.fk(q, S, a); P.arm[S] = (s[1], s[2]); e = np.linalg.norm(s[1] + s[2] @ V(q * .25 if g[2] > 1.2 else 0, -g[2], 0) - V(*g[1])) if g[0] == 'w' else 0
    return a, e


def fill(keys, name):
    """keys: (t, dict, ease) with only what changes -> full keys with the arms solved. An arm given as a function is asked when the other body is there"""
    cur = dict(at=(0, 0, 0), hp=(0, 0, 0), hips=(0, 0, 0), waist=(0, 0, 0), chest=(0, 0, 0), neck=None, head=None, R=None, L=None); out = []
    for t, d, e in keys:
        t = round(t * FPS) / FPS; cur = dict(cur, **d); k = dict(cur)
        if 'neck' not in d:
            pit = k['hips'][0] + k['waist'][0] + k['chest'][0]; yaw = k['hips'][1] + k['waist'][1] + k['chest'][1]
            k['neck'] = (max(-.45, min(.3, -.45 * pit)), max(-.12, min(.12, -.3 * yaw)), 0); k['head'] = (max(-.35, min(.35, -.3 * pit)), max(-.45, min(.45, -.7 * yaw)), -.3 * (k['chest'][2] + k['waist'][2]))
            cur['neck'] = None
        elif k['head'] is None: k['head'] = (0, 0, 0)
        out.append([t, k, e, Pose(k)])
    return out


def stand(keys, st, T, name, dmin):
    """no deeper than the knee goes: the wheel on the shin must not press into the thigh -> the hips of a key come up until both legs are long enough"""
    tr = feet_track(st, T); up = {}; cur = None; out = []
    for t, k, e, P in fill(keys, name):
        i = min(len(tr['R']) - 1, int(round(t * FPS))); y = 0
        while y < 1.2:
            P = Pose(dict(k, hp=(k['hp'][0], k['hp'][1] + y, k['hp'][2]))); M, p = P.hip
            if min(np.linalg.norm(p + M @ V(q * .40, -.16, 0) - V(tr[S][i][0], .13 + tr[S][i][1], tr[S][i][2])) for S, q in (('R', 1), ('L', -1))) >= dmin: break
            y += .02
        up[t] = y
        if y > .02: print('   %s t%.2f hips up %.2f' % (name, t, y))
    y0 = 0
    for t, d, e in keys:
        if 'hp' in d: cur = d['hp']
        out.append((t, dict(d, hp=(cur[0], cur[1] + up[round(t * FPS) / FPS], cur[2])), e))
    return out


def arms(K, name, S, last=V(-.9, 0, .3, -1.5)):
    for t, k, e, P in K:
        g = k[S]; g = g(t) if callable(g) else g; a, err = solve(P, S, g, last); last = a; k['q' + S] = a
        if err > .06: print('   %s %s t%.2f misses by %.2f' % (name, S, t, err))


def at(K, t): return min(K, key=lambda k: abs(k[0] - t))[3]


def feet_track(st, T):
    """st: {S: [(x, z, yaw_out)], steps: (t0, t1, x, z, yaw, lift[, pitch in the air]) world}. -> per frame (x, y, z, pitch, yaw), y over the standing ankle"""
    out = {}
    for S in 'RL':
        p = list(st[S][0]); rows = []; ev = [(round(v[0] * FPS) / FPS, round(v[1] * FPS) / FPS, *v[2:]) for v in st[S][1:]]; i = 0
        for f in range(int(round(T * FPS)) + 1):
            t = f / FPS
            while i < len(ev) and t >= ev[i][1] - 1e-6: p = [ev[i][2], ev[i][3], ev[i][4]]; i += 1
            if i < len(ev) and t > ev[i][0]:
                a, b, x, z, w, h = ev[i][:6]; u = (t - a) / (b - a); s = u * u * (3 - 2 * u); y = h * math.sin(PI * min(1, u ** .85)) ; pit = (ev[i][6] if len(ev[i]) > 6 else .45) * math.sin(PI * u) * (1 - u) * 1.5 if h > .01 else 0
                bx, bz = ev[i][7] if len(ev[i]) > 7 else (0, 0); r = 4 * s * (1 - s)     # round something: how far to the side of the straight way
                rows.append((p[0] + (x - p[0]) * s + bx * r, y, p[1] + (z - p[1]) * s + bz * r, pit, p[2] + (w - p[2]) * s, h > .01))
            else: rows.append((p[0], 0, p[1], 0, p[2], False))
        out[S] = rows
    return out


def bake_body(name, K, st, T, air=None, dmin=1.89):
    ob, sk, W = rig.build('base'); bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT')
    for S in 'RL': ob.data.edit_bones['ikFoot' + S].parent = None        # the feet stand in the world, not on the body
    bpy.ops.object.mode_set(mode='POSE'); P = ob.pose.bones; FK = 100.
    ease = {}
    for t, k, e, _ in K:
        f = t * FK; ease[round(f, 1)] = e; r = P['root']; r.location = (k['at'][0], 0, k['at'][1]); r.rotation_euler = (0, k['at'][2], 0); r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)
        for b in SP: P[b].rotation_euler = rig.basis_euler(b, k[b]); P[b].keyframe_insert('rotation_euler', frame=f)
        P['hips'].location = k['hp']; P['hips'].keyframe_insert('location', frame=f)
        for S, q in (('R', 1), ('L', -1)):
            a = k['q' + S]; P['sh' + S].rotation_euler = rig.basis_euler('sh' + S, (a[0], q * a[1], q * a[2])); P['el' + S].rotation_euler = rig.basis_euler('el' + S, (a[3], 0, 0))
            for b in ('sh', 'el'): P[b + S].keyframe_insert('rotation_euler', frame=f)
    for fc in bake.fcurves(ob):
        for kp in fc.keyframe_points:
            it, es = bake.EASE[ease[round(kp.co[0], 1)]]; kp.interpolation = it
            if it == 'BEZIER': kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
            if es: kp.easing = es
        fc.update()
    for S in 'RL':       # bent a little to begin with: a straight leg does not know which way its knee goes
        P['th' + S].rotation_euler = rig.basis_euler('th' + S, (-.5, 0, 0)); P['kn' + S].rotation_euler = rig.basis_euler('kn' + S, (.9, 0, 0))
    n = int(round(T * FPS)) + 1; sc = bpy.context.scene; tr = feet_track(st, T); hipj = []
    def go(i): f = i / FPS * FK; sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for i in range(n): go(i); M = P['hips'].matrix; hipj.append((M.copy(), P['root'].matrix.copy()))
    # a leg that would be too short goes up on its toe; the ankle turns with the foot
    from mathutils import Vector, Euler
    D = ob.data.bones; rest = {S: Vector(W['ft' + S]) for S in 'RL'}; low = 0
    for S, q in (('R', 1), ('L', -1)):
        pv = 0
        for i in range(n):
            x, y, z, p, w, fly = tr[S][i]; M, R0 = hipj[i]; J = M @ (D['hips'].matrix_local.inverted() @ Vector(W['th' + S])); fr = air(name, S, i / FPS) if air else None
            if fr: loc = M @ (D['hips'].matrix_local.inverted() @ Vector((q * fr[0], fr[1] + 3.08, fr[2]))); fl = fr[5] if len(fr) > 5 else 1
            def place(pp):
                c, s_ = math.cos(w), math.sin(w); _, ay, az, _, _ = foot(0, 0, pp); return Vector((x + s_ * az, .13 + y + ay, z + c * az))
            A = place(p)
            if not fr:
                while fly and y > .02 and (A - J).length < dmin: y -= .02; A = place(p)
                g = p
                while (A - J).length > 2.765 and g < 1.05: g += .02; A = place(g)
                if g - p < 1e-6 and (A - J).length > 2.7: pass
                pv = max(g, pv - .09) if g > p else max(p, pv - .09) if pv > p else p
                if pv > g: A = place(pv)
                g = pv; low = max(low, (A - J).length - 2.79)
                rq = Euler((g, w, 0), 'XYZ').to_matrix() if False else (Euler((0, w, 0)).to_matrix() @ Euler((g, 0, 0)).to_matrix())
            else:
                rq = (M @ D['hips'].matrix_local.inverted()).to_3x3() @ Euler((fr[3], q * fr[4], 0)).to_matrix(); gA, gq = place(p), Euler((0, w, 0)).to_matrix(); A = gA.lerp(loc, fl); rq = gq.to_quaternion().slerp(rq.to_quaternion(), fl).to_matrix()
                A.y = max(A.y, .2)
            b = P['ikFoot' + S]; b.location = A - rest[S]; b.rotation_euler = rq.to_euler('ZYX', b.rotation_euler); f = i / FPS * FK
            b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)
    if low > .01: print('   %s a foot is out of reach by %.2f' % (name, low))
    rows = []; prev = None
    for i in range(n):
        go(i); r, _ = rig.read_game(ob, bake.GB, prev); prev = r; R = P['root'].matrix; hipR = P['hips'].matrix.to_3x3() @ D['hips'].matrix_local.to_3x3().inverted()
        yaw = P['root'].rotation_euler[1]; loc = P['root'].location; h = P['hips'].matrix.translation; c, s = math.cos(yaw), math.sin(yaw); dx, dz = h.x - loc.x, h.z - loc.z
        e = (Euler((0, -yaw, 0)).to_matrix() @ hipR).to_euler('ZYX')
        row = [loc.x, loc.z, yaw, dx * c - dz * s, h.y - 3.08, dx * s + dz * c, *e]
        for b in bake.GB[1:]: row += [*r[b]]
        rows.append([round(float(v), 4) for v in row])
    return rows


def bake_free(keys, T):
    """a piece that has come off: keys (t, moved, turned, ease) -> per 1/60 s moved xyz and a quaternion xyzw, both against where it was"""
    ob = bpy.data.objects.new('piece', None); bpy.context.collection.objects.link(ob); ob.rotation_mode = 'YXZ'; ease = {}
    for t, p, r, e in keys: ob.location = p; ob.rotation_euler = r; ease[round(t * 100, 1)] = e; ob.keyframe_insert('location', frame=t * 100); ob.keyframe_insert('rotation_euler', frame=t * 100)
    for fc in bake.fcurves(ob):
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'VECTOR' if ease[round(kp.co[0], 1)] == 'I' and fc.data_path == 'location' and fc.array_index == 1 else 'AUTO_CLAMPED'
        fc.update()
    out = []
    for i in range(int(T * FPS) + 1): f = i / FPS * 100; bpy.context.scene.frame_set(int(f), subframe=f - int(f)); q = ob.matrix_world.to_quaternion(); out.append([round(float(v), 4) for v in (*ob.matrix_world.translation, q.x, q.y, q.z, q.w)])
    return out


if __name__ == '__main__':
    import importlib
    m = importlib.import_module(sys.argv[2] if len(sys.argv) > 2 else 'duel_blade'); A, E, FA, FE, T, EV = m.scene(); DM = getattr(m, 'DMIN', (1.89, 1.70)); late = getattr(m, 'DOWN', 99)
    A = stand(A, FA, T, 'A', DM[0]); E = stand([k for k in E if k[0] < late], FE, T, 'E', DM[1]) + [k for k in E if k[0] >= late]; KA, KE = fill(A, 'A'), fill(E, 'E'); m.link(KA, KE)
    for K, n, S in m.ORDER(KA, KE): arms(K, n, S)
    o = dict(fps=FPS, T=T, ev=EV(KA, KE), A=bake_body('A', KA, FA, T, getattr(m, 'air', None), DM[0]), E=bake_body('E', KE, FE, T, getattr(m, 'air', None), DM[1]))
    o['stepA'], o['stepE'] = [[[v[1], v[2], v[3], int(v[5] > .3)] for S in 'RL' for v in F[S][1:]] for F in (FA, FE)]
    if hasattr(m, 'SPLIT'): sp = m.SPLIT; o['split'] = dict(who=sp[0], bone=sp[1], t=sp[2], tr=bake_free(sp[3], T - sp[2]))
    json.dump(o, open(sys.argv[1], 'w'), separators=(',', ':')); print('baked', len(o['A']))
