# Gladion's great blow (V472): a dash up to the other one and through him with burning blades. The right one across, a rush and both back, a low leap twice round with both arms
# stretched right out, both down crossed, and a flight right through him that ends with his back to him.
# python3 ult_blade.py  ->  src/08i3-ult-data.js: per 1/60 s x, z and turn of the place he stands on, hips offset, 15 joints (game Euler)
# Keys are frames. The blades are led by where upper arm and forearm point (out, up, ahead in his own space), on great circles from key to key; the legs are solved on the Blender rig.
import os, sys, math, zlib, base64, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import bpy, rig, bake, duel
from clips import foot
from mathutils import Vector, Euler
from duel import V, unit, Pose, PI
SP = duel.SP; N = 168; duel.LO = V(-3.3, -1.5, -.35, -1.58)     # no elbow folds further than the forearm armour lets it
EZ = {'L': lambda u: u, 'B': lambda u: u * u * (3 - 2 * u), 'I': lambda u: u ** 2.4, 'O': lambda u: 1 - (1 - u) ** 2.6, 'S': lambda u: 1 - (1 - u) ** 4,
      'D': lambda u: 1 - (1 - u ** 1.35) ** 3,                                     # a rush: off at once, runs out
      'F': lambda u: u * u / .36 if u < .2 else (u - .1) / .9,                     # into flight, no stop at the end
      'T': lambda u: u * u / .255 if u < .15 else 1 - (1 - u) ** 2 / .255 if u > .85 else (u - .075) / .85}      # even, soft at both ends


def T_(l, y, z=0, a=.4, b=.3, c=.3): return dict(hips=(l * a, y * .3, 0), waist=(l * b, y * .28, z * .4), chest=(l * c, y * .42, z * .6))


B2 = lambda u, f: dict(R=(u, f), L=(u, f))
GUARD = dict(T_(.25, .2), hp=(0, -.45, 0), R=((.45, -.8, .25), (-.25, .55, .8)), L=((.35, -.6, .6), (-.35, .5, .8)))
OUT = B2((.985, -.15, .03), (.965, -.05, .25))
K = [
    (0, GUARD, 'B'),
    # off: low, the right blade out at his side, the left one before him
    (5, dict(T_(.50, .30), hp=(.02, -.80, .10), R=((.82, -.50, .12), (.74, -.30, .60)), L=((.45, -.48, .75), (-.25, .40, .88))), 'B'),
    (9, dict(T_(.46, .55), hp=(.03, -.72, .08), R=((.88, -.22, .14), (.74, .12, .66)), L=((.50, -.48, .72), (-.10, .42, .90))), 'B'),
    # one: the right one, level, across to his left
    (14, dict(T_(.20, 1.05), hp=(.05, -.62, -.05), R=((.85, .15, .15), (.62, .50, .60)), L=((.55, -.5, .65), (.1, .4, .9))), 'I'),
    (17, dict(T_(.30, .0), hp=(.05, -.85, .15), R=((.55, -.08, .83), (.30, .02, .95)), L=((.8, -.5, .3), (.6, .15, .75))), 'L'),
    (20, dict(T_(.42, -1.05, .05), hp=(-.05, -.98, .28), R=((-.08, -.22, .97), (-.90, -.14, .40)), L=((.90, -.40, -.05), (.88, -.10, .42))), 'O'),
    (24, dict(T_(.44, -1.15, .05), hp=(-.06, -1.0, .28), R=((-.10, -.28, .95), (-.95, -.20, .22))), 'B'),
    # two: both, back across to his right, the left one high, the right one low
    (30, dict(T_(.28, -1.2), hp=(-.08, -.75, .1), R=((-.02, -.50, .86), (-.88, -.34, .33)), L=((.85, .25, .2), (.58, .62, .50))), 'I'),
    (33, dict(T_(.35, 0), hp=(0, -.9, .2), R=((.30, -.68, .66), (.15, -.42, .9)), L=((.38, .02, .92), (.20, .22, .95))), 'L'),
    (36, dict(T_(.42, 1.1, -.05), hp=(.05, -1.0, .28), R=((.90, -.40, -.05), (.92, -.28, .28)), L=((-.06, -.06, .99), (-.88, .05, .45))), 'O'),
    (41, dict(T_(.44, 1.2, -.05), hp=(.06, -1.02, .28), L=((-.08, -.10, .98), (-.94, -.02, .30))), 'B'),
    # a low leap, twice round: upright, both arms stretched right out to the sides, level
    (47, dict(T_(.24, .15), hp=(.02, -.42, .06), **OUT), 'B'),
    (53, dict(T_(.18, .14), hp=(0, .02, .03), **OUT), 'B'),
    (62, dict(T_(.18, .14), hp=(0, .02, .03), **OUT), 'B'),
    (69, dict(T_(.22, .08), hp=(0, -.40, .04), **B2((.975, -.17, .12), (.955, -.04, .28))), 'B'),
    (73, dict(T_(.32, 0), hp=(0, -.84, .08), **B2((.96, -.18, .20), (.95, .04, .28))), 'B'),
    (76, dict(T_(.34, 0), hp=(0, -.88, .08)), 'B'),
    # three: both up, and crossed down through to the knees
    (81, dict(T_(.12, 0), hp=(0, -.45, .15), **B2((.34, .56, .76), (.18, .98, .06))), 'I'),
    (84, dict(T_(.25, 0), hp=(0, -.6, .35), R=((.32, .14, .94), (-.02, .38, .92)), L=((.40, -.04, .91), (.02, .28, .96))), 'L'),
    (87, dict(T_(.74, 0), hp=(0, -.95, .38), R=((.12, -.50, .85), (-.58, -.52, .62)), L=((.34, -.74, .55), (-.62, -.62, .46))), 'O'),
    (91, dict(T_(.78, 0), hp=(0, -.94, .38), R=((.10, -.56, .82), (-.62, -.58, .52)), L=((.36, -.78, .50), (-.66, -.64, .38))), 'B'),
    # drawn back to his right, low, still for a moment
    (101, dict(T_(.46, 1.00), hp=(.04, -.90, -.02), R=((.88, -.20, .12), (.74, .10, .66)), L=((.50, -.48, .72), (-.10, .42, .90))), 'B'),
    (104, dict(T_(.50, 1.12), hp=(.05, -1.0, -.02), R=((.87, -.10, .10), (.70, .22, .68))), 'B'),
    # the last one goes right through him: a level flight, the right blade across to his left, past the other one and out behind him
    (109, dict(T_(.44, 1.08), hp=(.04, -.80, .10), R=((.85, .10, .15), (.62, .42, .66)), L=((.45, -.72, .30), (.12, .02, .99))), 'B'),
    (112, dict(T_(.38, .0), hp=(.03, -.84, .15), R=((.55, -.10, .83), (.30, .0, .95)), L=((.42, -.86, -.10), (.20, -.26, .94))), 'L'),
    (115, dict(T_(.42, -1.05, .05), hp=(-.05, -.92, .26), R=((-.08, -.22, .97), (-.90, -.14, .40)), L=((.42, -.86, -.10), (.20, -.26, .94))), 'O'),
    (128, dict(T_(.46, -1.15, .05), hp=(-.06, -1.05, .28), R=((-.10, -.28, .95), (-.95, -.20, .22))), 'B'),
    # with his back to him: both thrown open, and he stands
    (133, dict(T_(.24, .10), hp=(0, -.94, .22), **B2((.95, -.18, .20), (.95, .0, .28))), 'O'),
    (147, dict(T_(.26, .08), hp=(0, -.98, .22), **B2((.96, -.20, .16), (.96, -.03, .24))), 'B'),
    # upright, the blades down
    (153, dict(T_(.10, 0), hp=(0, -.72, .12), **B2((.84, -.52, .14), (.80, -.50, .34))), 'B'),
    (157, dict(T_(.08, 0), hp=(0, -.66, .08), **B2((.82, -.56, .12), (.78, -.55, .28))), 'B'),
    (167, GUARD, 'B')]

# the way ahead
ROOT = [(0, 0, 'L'), (2, 0, 'D'), (22, 5.5, 'L'), (24, 5.5, 'D'), (38, 9.6, 'L'), (42, 9.6, 'T'), (73, 18.8, 'L'), (76, 18.8, 'D'), (90, 22.4, 'L'), (91, 22.4, 'B'), (104, 22.7, 'F'), (118, 38.2, 'O'), (133, 42.7, 'L'), (167, 42.7, 'L')]
SPIN = (44, 72, 4, 3)      # from, to, getting up to speed, stopping


def line(T, f):
    for (a, p, e), (b, q, _) in zip(T, T[1:]):
        if f <= b: return p + (q - p) * EZ[e]((f - a) / (b - a))
    return T[-1][1]


def turn(f):
    a, b, u, d = SPIN; g = 4 * PI; L = b - a; w = g / (L - (u + d) / 2); t = f - a
    if f <= a: return 0.
    return w * t * t / 2 / u if t < u else g - w * max(0, L - t) ** 2 / 2 / d if L - t < d else w * (t - u / 2)


root = lambda f: (0., line(ROOT, f), turn(f))
# feet. As they stand in the world: (x, z, turned); ('s', from, to, x, z, turned, lift): a step there; ('r', rows): seen from the place he stands on, frame, out, up, ahead, pitch, turned out
FEET = dict(R=[(.42, .35, .2), ('r', [(8, .42, .25, .55, 0, .12), (13, .44, .15, .95, 0, .12), (17, .46, 0, 1.0, 0, .12)]), ('s', 17, 22, .46, 6.50, .12, 0), ('s', 28, 37, .44, 8.85, .15, .30),
               ('r', [(47, .32, .28, .05, .7, .05), (53, .30, .55, .12, .45, .05), (64, .30, .55, .12, .40, .05), (70, .42, .20, .45, .05, .15), (73, .55, 0, .62, 0, .25)]),
               ('s', 76, 85, .46, 23.15, .15, .40), ('r', [(107, .42, .25, .55, 0, .12), (113, .44, .18, .95, 0, .12), (118, .46, 0, 1.0, 0, .12)]), ('s', 118, 133, .46, 43.7, .15, 0), ('s', 149, 156, .46, 42.95, .2, .12)],
            L=[(-.42, -.40, -.25), ('r', [(8, .50, .22, -.80, .6, .25), (13, .50, .15, -1.10, .7, .35), (17, .56, 0, -1.30, .35, .45)]), ('s', 17, 22, -.56, 4.20, -.45, 0), ('s', 23, 33, -.42, 10.55, -.12, .42),
               ('r', [(46, .44, .10, -.35, .6, .15), (53, .36, .72, -.38, .75, .10), (64, .36, .72, -.38, .75, .10), (70, .50, .25, -.50, .35, .25), (73, .62, 0, -.62, .05, .35)]),
               ('s', 78, 87, -.50, 21.75, -.35, .36), ('r', [(107, .50, .22, -.80, .6, .25), (113, .50, .16, -1.10, .7, .35), (118, .56, 0, -1.30, .35, .45)]), ('s', 118, 133, -.56, 41.4, -.45, 0), ('s', 151, 160, -.44, 42.3, -.25, .14)])


def feet():
    out = {}
    for S, q in (('R', 1), ('L', -1)):
        st = FEET[S][0]; ev = [(*g[:5], g[5] + 4 * PI, *g[6:]) if g[0] == 's' and g[1] >= SPIN[1] else g for g in FEET[S][1:]]; rows = [None] * N; f = 0
        for e in ev + [None]:
            if e is None: a = b = N - 1
            elif e[0] == 's': a, b = e[1], e[2]
            else: a, b = e[1][0][0] - 5, e[1][-1][0]
            while f <= min(a, N - 1): rows[f] = (st[0], 0, st[1], 0, st[2], False); f += 1
            if e is None: break
            if e[0] == 's':
                x, z, w, h = e[3:]
                for f in range(a + 1, b + 1):
                    u = (f - a) / (b - a)
                    if h: s = EZ['B'](u); rows[f] = (st[0] + (x - st[0]) * s, h * math.sin(PI * u ** .85), st[1] + (z - st[1]) * s, .5 * math.sin(PI * u) * (1 - u) * 1.5, st[2] + (w - st[2]) * s, True)
                    else: s = (root(f)[1] - root(a)[1]) / (root(b)[1] - root(a)[1]); rows[f] = (st[0] + (x - st[0]) * s, 0, st[1] + (z - st[1]) * s, 0, st[2] + (w - st[2]) * s, False)     # he skids
            else:
                x, z, yaw = root(a); dx, dz = st[0] - x, st[1] - z; c, s = math.cos(yaw), math.sin(yaw); A = [(a, q * (dx * c - dz * s), 0, dx * s + dz * c, 0, q * (st[2] - yaw))] + e[1]
                for f in range(a + 1, b + 1):
                    k = next(j for j in range(len(A) - 1) if f <= A[j + 1][0]); u = EZ['B']((f - A[k][0]) / (A[k + 1][0] - A[k][0])); v = [i + (j - i) * u for i, j in zip(A[k][1:], A[k + 1][1:])]
                    x, z, yaw = root(f); c, s = math.cos(yaw), math.sin(yaw); rows[f] = (x + q * v[0] * c + v[2] * s, v[1], z - q * v[0] * s + v[2] * c, v[3], yaw + q * v[4], f < b)
            st = (rows[b][0], rows[b][2], rows[b][4]); f = b + 1
        out[S] = rows
    return out


def slerp(a, b, u):
    a, b = unit(a), unit(b); w = math.acos(max(-1, min(1, float(a @ b))))
    return a if w < 1e-5 else (a * math.sin((1 - u) * w) + b * math.sin(u * w)) / math.sin(w)


def body():
    """every frame: trunk eased from key to key, arms on great circles"""
    cur = dict(hp=(0, 0, 0)); full = []; last = dict(R=V(-.9, 0, .3, -1.5), L=V(-.9, 0, .3, -1.5))
    for f, d, e in K:
        cur = dict(cur, **d); k = dict(cur, at=(0, 0, 0))
        full.append((f, k, e))
    out = []; last = dict(R=V(-.9, 0, .3, -1.5), L=V(-.9, 0, .3, -1.5)); big = []; fold = 0
    for f in range(N):
        i = next(j for j in range(len(full) - 1) if f <= full[j + 1][0]); (a, p, e), (b, n, _) = full[i], full[i + 1]; u = EZ[e]((f - a) / (b - a)); k = dict(at=(0, 0, 0))
        for c in ('hp', 'hips', 'waist', 'chest'): k[c] = tuple(x + (y - x) * u for x, y in zip(p[c], n[c]))
        pit = k['hips'][0] + k['waist'][0] + k['chest'][0]; yaw = k['hips'][1] + k['waist'][1] + k['chest'][1]
        k['neck'] = (max(-.30, min(.08, -.40 * pit)), max(-.12, min(.12, -.3 * yaw)), 0); k['head'] = (max(-.24, min(.12, -.3 * pit)), max(-.45, min(.45, -.7 * yaw)), -.3 * (k['chest'][2] + k['waist'][2]))
        P = Pose(k)
        for S in 'RL':
            a_, _ = duel.solve(P, S, ('d', slerp(p[S][0], n[S][0], u), slerp(p[S][1], n[S][1], u)), last[S]); k['q' + S] = a_; j = float(np.abs(a_ - last[S]).max()) if f else 0; last[S] = a_; big = [(round(j, 2), f, S)] + big if j > .7 else big; fold = min(fold, a_[3])
        k['P'] = P; out.append(k)
    print('big steps', big, 'elbow folds', round(fold, 2)); return out


def main():
    B = body(); tr = feet(); ob, sk, W = rig.build('base'); bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT')
    for S in 'RL': ob.data.edit_bones['ikFoot' + S].parent = None
    bpy.ops.object.mode_set(mode='POSE'); P = ob.pose.bones; D = ob.data.bones; sc = bpy.context.scene; rest = {S: Vector(W['ft' + S]) for S in 'RL'}; far = near = 0; rows = []; prev = None
    for S in 'RL': P['th' + S].rotation_euler = rig.basis_euler('th' + S, (-.5, 0, 0)); P['kn' + S].rotation_euler = rig.basis_euler('kn' + S, (.9, 0, 0))
    for f, k in enumerate(B):
        x, z, yaw = root(f); r = P['root']; r.location = (x, 0, z); r.rotation_euler = (0, yaw, 0)
        for b in SP: P[b].rotation_euler = rig.basis_euler(b, k[b])
        for S, q in (('R', 1), ('L', -1)):
            a = k['q' + S]; P['sh' + S].rotation_euler = rig.basis_euler('sh' + S, (a[0], q * a[1], q * a[2])); P['el' + S].rotation_euler = rig.basis_euler('el' + S, (a[3], 0, 0))
        up = 0
        for go in range(40):       # the hips come up until no knee folds further than the wheel on the shin lets it
            P['hips'].location = (k['hp'][0], k['hp'][1] + up, k['hp'][2]); bpy.context.view_layer.update(); M = P['hips'].matrix.copy(); J = {S: M @ (D['hips'].matrix_local.inverted() @ Vector(W['th' + S])) for S in 'RL'}; ok = True; put = {}
            for S, q in (('R', 1), ('L', -1)):
                X_, y, Z, p, w, fly = tr[S][f]; c, s = math.cos(w), math.sin(w); pl = lambda pp: (lambda t: Vector((X_ + s * t[2], .13 + y + t[1], Z + c * t[2])))(foot(0, 0, pp)); A = pl(p); g = p
                bk = (A.x - J[S].x) * math.sin(yaw) + (A.z - J[S].z) * math.cos(yaw) < 0       # only the foot behind rises on its toes to reach
                while (A - J[S]).length > 2.74 and g < 1.05 and (bk or y <= .05): g += .02; A = pl(g)
                l = (A - J[S]).length
                if l > 2.76 and y > .05: A = J[S] + (A - J[S]) * (2.74 / l); l = 2.74
                if l < 1.89:
                    if y > .05: A = J[S] + (A - J[S]) * (1.89 / l)
                    else: ok = False; near = max(near, 1.89 - l)
                (print('  f%d %s %.2f too far' % (f, S, l - 2.79), tr[S][f], [round(c, 2) for c in J[S]], root(f)) if l > 2.80 and go == 0 else 0); far = max(far, l - 2.79); put[S] = (A, g, w)
            if ok: break
            up += .02
        if up > .1: print('  f%d hips up %.2f' % (f, up))
        for S in 'RL':
            A, g, w = put[S]; b = P['ikFoot' + S]; b.location = A - rest[S]; b.rotation_euler = (Euler((0, w, 0)).to_matrix() @ Euler((g, 0, 0)).to_matrix()).to_euler('ZYX', b.rotation_euler)
        # every frame is a key of the rig, so the .blend holds the whole motion
        for b in ['root', 'hips', 'waist', 'chest', 'neck', 'head'] + [n + S for S in 'RL' for n in ('sh', 'el', 'ikFoot')]:
            P[b].keyframe_insert('rotation_euler', frame=f)
            if b in ('root', 'hips') or b[:2] == 'ik': P[b].keyframe_insert('location', frame=f)
    if far > .01: print('  a foot is out of reach by %.2f' % far)
    for f in range(N):
        sc.frame_set(f); r, _ = rig.read_game(ob, bake.GB, prev); prev = r; x, z, yaw = root(f); hipR = P['hips'].matrix.to_3x3() @ D['hips'].matrix_local.to_3x3().inverted(); h = P['hips'].matrix.translation; c, s = math.cos(yaw), math.sin(yaw); dx, dz = h.x - x, h.z - z
        row = [x, z, yaw, dx * c - dz * s, h.y - 3.08, dx * s + dz * c, *(Euler((0, -yaw, 0)).to_matrix() @ hipR).to_euler('ZYX')]
        for b in bake.GB[1:]: row += [*r[b]]
        rows.append([float(v) for v in row])
    w = len(rows[0]); Q = np.round(np.array(rows) * np.array([700] * 3 + [4000] * (w - 3))).astype(int); assert abs(Q).max() < 32768
    v = np.diff(Q, axis=0, prepend=0).T.ravel() & 65535; raw = bytes((v & 255).astype(np.uint8)) + bytes((v >> 8).astype(np.uint8)); z = zlib.compressobj(9, zlib.DEFLATED, -15); b = base64.b64encode(z.compress(raw) + z.flush()).decode()
    o = '''// ---------- Gladion's great blow (generated by tools/motion-blender/ult_blade.py from the Blender rig; do not edit) ----------
// frame by frame (60 a second): x, z, turn, hips x y z, then the angles of hips, waist, chest, neck, head, right arm and leg, left arm and leg
const WHD=(()=>{const n=%d,w=%d,z=SH_INFL(txU8("%s"),new Uint8Array(n*w*2)),h=n*w,f=new Float32Array(n*w);let i=0;
  for(let c=0;c<w;c++)for(let k=0,v=0;k<n;k++,i++){v=(v+(z[i]|z[h+i]<<8))<<16>>16;f[k*w+c]=v/(c<3?700:4000)}return{n,w,f}})();
''' % (N, w, b)
    open(os.path.join(HERE, '..', '..', 'src', '08i3-ult-data.js'), 'w').write(o); print('wrote', len(o), 'rows', N, 'x', w)


main()
