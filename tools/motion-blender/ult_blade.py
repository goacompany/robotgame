# Gladion's great blow (V470): both blades catch fire on one another, four cuts that stop dead, twice round, a leap, both blades into the road, the fire shaken off.
# python3 ult_blade.py  ->  src/08i3-ult-data.js: per 1/60 s x, z and turn of the place he stands on, hips offset, 15 joints (game Euler)
# Keys are frames. The blades are led by where upper arm and forearm point (out, up, ahead in his own space), on great circles from key to key; the legs are solved on the Blender rig.
import os, sys, math, zlib, base64, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import bpy, rig, bake, duel
from clips import foot
from mathutils import Vector, Euler
from duel import V, unit, Pose, PI
SP = duel.SP; N = 181; duel.LO = V(-3.3, -1.5, -.35, -1.58)     # no elbow folds further than the forearm armour lets it
EZ = {'L': lambda u: u, 'B': lambda u: u * u * (3 - 2 * u), 'I': lambda u: u ** 2.4, 'O': lambda u: 1 - (1 - u) ** 2.6, 'S': lambda u: 1 - (1 - u) ** 4}


def T_(l, y, z=0, a=.4, b=.3, c=.3): return dict(hips=(l * a, y * .3, 0), waist=(l * b, y * .28, z * .4), chest=(l * c, y * .42, z * .6))


X = lambda y, k, r, d=.17, z=1.55: dict(R=('w', (0, y, z + d), k, r, .5), L=('w', (0, y, z - d), k, (-r[0], *r[1:]), .5))
B2 = lambda u, f: dict(R=(u, f), L=(u, f))
LOW = .16
K = [
    (0, dict(T_(.25, .2), hp=(0, -.45, 0), R=((.45, -.8, .25), (-.25, .55, .8)), L=((.35, -.6, .6), (-.35, .5, .8))), 'B'),
    # blade on blade before him, and apart: that lights them
    (6, dict(T_(.3, 0), hp=(0, -.95, -.05), **X(4.15, 1.25, (-.62, .7, .35))), 'B'),
    (8, dict(hp=(0, -1.0, -.05), **X(4.10, 1.2, (-.62, .7, .35))), 'I'),
    (11, dict(T_(.15, 0), hp=(0, -.9, 0), **B2((.80, -.30, .52), (-.30, .74, .60))), 'L'),
    (14, dict(T_(.16, 0), hp=(0, -.80, .08), **B2((.84, -.34, .50), (.66, .16, .74))), 'O'),
    (21, dict(T_(.20, 0), hp=(0, -.86, .06), **B2((.84, -.40, .44), (.70, .02, .72))), 'B'),
    # one: the right one, level, across to his left
    (25, dict(T_(.12, 1.05), hp=(.05, -.6, -.15), R=((.85, .15, .15), (.62, .50, .60)), L=((.55, -.5, .65), (.1, .4, .9))), 'I'),
    (28, dict(T_(.3, .0), hp=(.05, -.85, .15), R=((.55, -.08, .83), (.30, .02, .95)), L=((.8, -.5, .3), (.6, .15, .75))), 'L'),
    (31, dict(T_(.42, -1.05, .05), hp=(-.05, -.98, .28), R=((-.08, -.22, .97), (-.90, -.14, .40)), L=((.90, -.40, -.05), (.88, -.10, .42))), 'O'),
    (36, dict(T_(.44, -1.15, .05), hp=(-.06, -1.0, .28), R=((-.10, -.28, .95), (-.95, -.20, .22))), 'B'),
    # two: both, back across to his right, the left one high, the right one low
    (38, dict(T_(.25, -1.2), hp=(-.08, -.85, .1), R=((-.02, -.50, .86), (-.88, -.34, .33)), L=((.85, .25, .2), (.58, .62, .50))), 'I'),
    (41, dict(T_(.35, 0), hp=(0, -.9, .2), R=((.30, -.68, .66), (.15, -.42, .9)), L=((.38, .02, .92), (.20, .22, .95))), 'L'),
    (44, dict(T_(.42, 1.1, -.05), hp=(.05, -1.0, .28), R=((.90, -.40, -.05), (.92, -.28, .28)), L=((-.06, -.06, .99), (-.88, .05, .45))), 'O'),
    (49, dict(T_(.44, 1.2, -.05), hp=(.06, -1.02, .28), L=((-.08, -.10, .98), (-.94, -.02, .30))), 'B'),
    # three: down between his knees and both up before him
    (52, dict(T_(.58, .05), hp=(0, -.92, .05), **B2((.55, -.82, .15), (.16, -.80, .58))), 'I'),
    (55, dict(T_(.25, 0), hp=(0, -.7, .25), **B2((.45, -.10, .88), (.18, .25, .95))), 'L'),
    (58, dict(T_(.06, 0), hp=(0, -.38, .22), R=((.36, .42, .83), (.20, .90, .40)), L=((.36, .42, .83), (.20, .90, .40))), 'O'),
    (62, dict(T_(.06, 0), hp=(0, -.36, .22), **B2((.34, .50, .80), (.18, .95, .26))), 'B'),
    # four: and crossed down again, through to the knees
    (64, dict(T_(.08, 0), hp=(0, -.40, .18), **B2((.34, .56, .76), (.18, .98, .06))), 'I'),
    (67, dict(T_(.25, 0), hp=(0, -.6, .35), R=((.32, .14, .94), (-.02, .38, .92)), L=((.40, -.04, .91), (.02, .28, .96))), 'L'),
    (70, dict(T_(.74, 0), hp=(0, -.95, .38), R=((.12, -.50, .85), (-.58, -.52, .62)), L=((.34, -.74, .55), (-.62, -.62, .46))), 'O'),
    (75, dict(T_(.78, -.25), hp=(0, -.92, .38), R=((.10, -.56, .82), (-.62, -.58, .52)), L=((.36, -.78, .50), (-.66, -.64, .38))), 'I'),
    # twice round: upright over the foot he turns on, both arms stretched right out to the sides, level
    (79, dict(T_(.20, .12), hp=(.02, -.78, .04), **B2((.985, -.15, .03), (.965, -.05, .25))), 'B'),
    (90, dict(T_(.18, .15), hp=(.02, -.76, .03), **B2((.985, -.15, .03), (.965, -.05, .25))), 'B'),
    (101, dict(T_(.20, .12), hp=(.02, -.76, .03), **B2((.985, -.15, .03), (.965, -.05, .25))), 'B'),
    (106, dict(T_(.30, .0), hp=(.0, -.82, .06), **B2((.96, -.18, .20), (.95, -.16, .26))), 'O'),
    (111, dict(T_(.60, 0), hp=(0, -.76, .12), **B2((.50, -.78, .38), (.20, -.52, .83))), 'I'),
    # up, both over his head, and down
    (116, dict(T_(.30, 0), hp=(0, .35, .2), **B2((.42, .10, .90), (.22, .62, .75))), 'L'),
    (122, dict(T_(.14, 0), hp=(0, 1.55, .2), **B2((.36, .62, .70), (.16, .98, .08))), 'O'),
    (125, dict(T_(.16, 0), hp=(0, 1.35, .3), **B2((.36, .66, .66), (.15, .98, .10))), 'I'),
    (128, dict(T_(.50, 0), hp=(0, .15, .45), **B2((.38, .15, .92), (.16, .25, .95))), 'L'),
    (130, dict(T_(.80, 0), hp=(0, -.98, .48), R=('g', 1.50, 2.05), L=('g', .95, 2.15)), 'O'),
    (134, dict(T_(.88, 0), hp=(0, -1.00, .48), R=('g', 1.52, 1.95), L=('g', .97, 2.05)), 'B'),
    (147, dict(T_(.82, 0), hp=(0, -.96, .46), R=('g', 1.52, 1.98), L=('g', .97, 2.08)), 'B'),
    # the fire is thrown off the blades
    (151, dict(T_(.55, 0), hp=(0, -.95, .3), R=((.22, -.60, .76), (-.50, -.30, .80)), L=((.36, -.76, .52), (-.50, -.42, .74))), 'I'),
    (154, dict(T_(.18, 0), hp=(0, -.75, .15), R=((.66, -.60, .46), (.36, -.40, .84)), L=((.66, -.62, .42), (.36, -.44, .82))), 'L'),
    (157, dict(T_(.02, 0), hp=(0, -.62, .08), **B2((.84, -.52, .14), (.80, -.50, .34))), 'O'),
    (167, dict(T_(.04, 0), hp=(0, -.66, .08), **B2((.82, -.56, .12), (.78, -.55, .28))), 'B'),
    (180, dict(T_(.25, .2), hp=(0, -.45, 0), R=((.45, -.8, .25), (-.25, .55, .8)), L=((.35, -.6, .6), (-.35, .5, .8))), 'B')]

# the way ahead
ROOT = [(0, 0, 'L'), (19, 0, 'B'), (30, .60, 'O'), (37, .64, 'B'), (44, 2.35, 'O'), (50, 2.42, 'B'), (58, 3.50, 'O'), (63, 3.55, 'B'), (70, 4.40, 'O'), (75, 4.45, 'B'), (106, 5.5, 'O'), (112, 5.6, 'B'), (130, 7.1, 'O'), (180, 7.15, 'L')]
SPIN = (75, 106, 5, 3)      # from, to, getting up to speed, stopping


def line(T, f):
    for (a, p, e), (b, q, _) in zip(T, T[1:]):
        if f <= b: return p + (q - p) * EZ[e]((f - a) / (b - a))
    return T[-1][1]


def turn(f):
    a, b, u, d = SPIN; w0 = -.18 * EZ['B'](max(0, min(1, (f - 70) / 5)))
    if f <= a: return w0
    g = 4 * PI + .18; L = b - a; w = g / (L - (u + d) / 2); t = f - a
    return w0 + (w * t * t / 2 / u if t < u else g - w * max(0, L - t) ** 2 / 2 / d if L - t < d else w * (t - u / 2))


root = lambda f: (0., line(ROOT, f), turn(f))
# feet, as they stand in the world: (x, z, turned), then steps (from, to, x, z, turned, lift)
FEET = dict(R=[(.42, .35, .2), (22, 29, .42, 1.65, .12, .28), (50, 57, .42, 4.30, .15, .26), (63, 69, .46, 5.15, .15, .14)],
            L=[(-.42, -.40, -.25), (0, 6, -.60, -.85, -.50, .12), (37, 43, -.42, 3.35, -.12, .30), (64, 71, -.50, 3.75, -.35, .08)])
# round and in the air, seen from the place he stands on: frame, out, up, ahead, pitch, turned out
AIR = dict(R=[(77, .10, 0, .05, .25, 0), (104, .10, 0, .05, .25, 0), (108, .55, 0, .50, 0, .25), (112, .55, 0, .50, .25, .25), (115, .42, .55, .05, .9, .15), (122, .42, 2.35, .55, .35, .1), (126, .60, 1.7, .60, .05, .2), (130, .58, 0, .75, 0, .18)],
           L=[(79, .80, .10, -.45, .3, .3), (84, .95, .12, -.35, .25, .35), (100, .92, .12, -.35, .25, .35), (108, .62, 0, -.50, .1, .35), (112, .62, 0, -.50, .5, .35), (115, .45, .55, -.65, 1.0, .2), (122, .42, 1.95, -.85, 1.1, .1), (126, .60, 1.3, -.55, .6, .2), (130, .80, 0, -.55, .1, .4)])
FROM = 75


def feet():
    out = {}
    for S, q in (('R', 1), ('L', -1)):
        st = list(FEET[S][0]); ev = FEET[S][1:]; i = 0; rows = []
        for f in range(FROM + 1):
            while i < len(ev) and f >= ev[i][1]: st = list(ev[i][2:5]); i += 1
            if i < len(ev) and f > ev[i][0]:
                a, b, x, z, w, h = ev[i]; u = (f - a) / (b - a); s = EZ['B'](u); rows.append((st[0] + (x - st[0]) * s, h * math.sin(PI * u ** .85), st[1] + (z - st[1]) * s, .5 * math.sin(PI * u) * (1 - u) * 1.5, st[2] + (w - st[2]) * s, True))
            else: rows.append((st[0], 0, st[1], 0, st[2], False))
        x, z, yaw = root(FROM); w = rows[-1]; dx, dz = w[0] - x, w[2] - z; c, s = math.cos(yaw), math.sin(yaw)
        A = [(FROM, q * (dx * c - dz * s), 0, dx * s + dz * c, 0, q * (w[4] - yaw))] + AIR[S]
        for f in range(FROM + 1, N):
            g = min(f, 130); k = next(j for j in range(len(A) - 1) if g <= A[j + 1][0]); u = EZ['B']((g - A[k][0]) / (A[k + 1][0] - A[k][0])); v = [a + (b - a) * u for a, b in zip(A[k][1:], A[k + 1][1:])]
            x, z, yaw = root(g); c, s = math.cos(yaw), math.sin(yaw); rows.append((x + q * v[0] * c + v[2] * s, v[1], z - q * v[0] * s + v[2] * c, v[3], yaw + q * v[4], f < 130))
        out[S] = rows
    return out


def slerp(a, b, u):
    a, b = unit(a), unit(b); w = math.acos(max(-1, min(1, float(a @ b))))
    return a if w < 1e-5 else (a * math.sin((1 - u) * w) + b * math.sin(u * w)) / math.sin(w)


def body():
    """every frame: trunk eased from key to key, arms on great circles"""
    cur = dict(hp=(0, 0, 0)); full = []; last = dict(R=V(-.9, 0, .3, -1.5), L=V(-.9, 0, .3, -1.5))
    for f, d, e in K:
        cur = dict(cur, **d); k = dict(cur, at=(0, 0, 0)); P = Pose(dict(k, neck=(0, 0, 0), head=(0, 0, 0)))
        for S, q in (('R', 1), ('L', -1)):
            g = k[S]
            if g[0] in ('w', 'g'):      # a point on the blade lies there; 'g': the tip in the road, so far out and ahead
                h = g if g[0] == 'w' else ('w', (q * g[1], LOW, g[2]), 2.42, (0, -.7, .7), .1)
                a, err = duel.solve(P, S, h, last[S]); el, F = P.arm[S]; sh = P.pt('chest', q * 1.02, .72, 0); u, v = unit(el - sh), F @ V(0, -1, 0); k[S] = ((q * u[0], u[1], u[2]), (q * v[0], v[1], v[2])); last[S] = a
                if err > .05: print('  f%d %s misses by %.2f' % (f, S, err))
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
                while (A - J[S]).length > 2.74 and g < 1.05: g += .02; A = pl(g)
                l = (A - J[S]).length
                if l > 2.76 and y > .05: A = J[S] + (A - J[S]) * (2.74 / l); l = 2.74
                if l < 1.89:
                    if y > .05: A = J[S] + (A - J[S]) * (1.89 / l)
                    else: ok = False; near = max(near, 1.89 - l)
                far = max(far, l - 2.79); put[S] = (A, g, w)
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
    w = len(rows[0]); Q = np.round(np.array(rows) * np.array([2000] * 3 + [4000] * (w - 3))).astype(int); assert abs(Q).max() < 32768
    v = np.diff(Q, axis=0, prepend=0).T.ravel() & 65535; raw = bytes((v & 255).astype(np.uint8)) + bytes((v >> 8).astype(np.uint8)); z = zlib.compressobj(9, zlib.DEFLATED, -15); b = base64.b64encode(z.compress(raw) + z.flush()).decode()
    o = '''// ---------- Gladion's great blow (generated by tools/motion-blender/ult_blade.py from the Blender rig; do not edit) ----------
// frame by frame (60 a second): x, z, turn, hips x y z, then the angles of hips, waist, chest, neck, head, right arm and leg, left arm and leg
const WHD=(()=>{const n=%d,w=%d,z=SH_INFL(txU8("%s"),new Uint8Array(n*w*2)),h=n*w,f=new Float32Array(n*w);let i=0;
  for(let c=0;c<w;c++)for(let k=0,v=0;k<n;k++,i++){v=(v+(z[i]|z[h+i]<<8))<<16>>16;f[k*w+c]=v/(c<3?2000:4000)}return{n,w,f}})();
''' % (N, w, b)
    open(os.path.join(HERE, '..', '..', 'src', '08i3-ult-data.js'), 'w').write(o); print('wrote', len(o), 'rows', N, 'x', w)


main()
