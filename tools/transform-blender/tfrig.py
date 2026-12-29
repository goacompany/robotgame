# Rig for car -> robot clips in Blender: the robot's skeleton with IK arms and legs, the car's panels as objects that hang on hinges and are handed
# from the closed car to their place on the robot. Game space (Y up, the robot faces +Z), so matrices go to the game as they are.
import bpy, json, math, os
from mathutils import Matrix, Vector, Euler, Quaternion

DG = math.pi / 180
FR = 120                      # frames for u = 0..1
SIDES = {'R': 1, 'L': -1}


def eul(v): return Euler((v[0] * DG, v[1] * DG, v[2] * DG), 'ZYX')   # three.js 'XYZ' == Blender 'ZYX'


def one(u): return 1


def stance(body, mirror=False):
    """the stand the change ends in (stance.js, from the clip `idle`); the feet come down where they stay"""
    s = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/stance.json'))[body]
    if mirror: s = dict(s, hips=[-s['hips'][0], *s['hips'][1:]], ftR=s['ftL'], ftL=s['ftR'], armR=s['armL'], armL=s['armR'], **{k + a: s[k + b] for k in ('at', 'sp', 'pa', 'pl') for a, b in ('RL', 'LR')}, E={k: [a, -b, -c] for k, (a, b, c) in s['E'].items()})
    return s


def fcurves(ob):
    a = ob.animation_data.action
    if hasattr(a, 'fcurves'):
        try: return list(a.fcurves)
        except Exception: pass
    return [f for L in a.layers for st in L.strips for cb in st.channelbags for f in cb.fcurves]


def smooth(ob):
    if not ob.animation_data or not ob.animation_data.action: return
    for fc in fcurves(ob):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()


class Rig:
    def __init__(self, spec):
        self.spec = spec; B = spec['bones']; self.var = {}; self.made = {}; self.len = {}     # len: bone -> f(u), limbs that slide out of themselves
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.sc = bpy.context.scene; self.sc.frame_start = 0; self.sc.frame_end = FR
        W = {}; add = lambda a, b: tuple(x + y for x, y in zip(a, b))
        W['hips'] = tuple(B['hips'])
        for a, b in (('waist', 'hips'), ('chest', 'waist'), ('neck', 'chest'), ('head', 'neck')): W[a] = add(W[b], B[a])
        for S in SIDES:
            for a, b in (('sh', 'chest'), ('th', 'hips')): W[a + S] = add(W[b], B[a + S])
            for a, b in (('el', 'sh'), ('hand', 'el'), ('kn', 'th'), ('ft', 'kn')): W[a + S] = add(W[b + S], B[a + S])
        self.W = W = {k: Vector(v) for k, v in W.items()}
        arm = bpy.data.armatures.new('robot'); ob = self.ob = bpy.data.objects.new('robot', arm); self.sc.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT'); E = arm.edit_bones; up = Vector((0, .25, 0))
        def bone(n, h, t, p=None):
            b = E.new(n); b.head = h; b.tail = t; b.roll = 0
            if p: b.parent = E[p]; b.use_connect = False
        bone('root', (0, 0, 0), (0, .3, 0))
        for a, p in (('hips', 'root'), ('waist', 'hips'), ('chest', 'waist'), ('neck', 'chest'), ('head', 'neck')): bone(a, W[a], W[a] + up, p)
        for S in SIDES:
            for a, b, c, p in (('sh', 'el', 'hand', 'chest'), ('th', 'kn', 'ft', 'hips')):
                bone(a + S, W[a + S], W[b + S], p); bone(b + S, W[b + S], W[c + S], a + S); bone(c + S, W[c + S], W[c + S] + up, b + S)
                bone('ik' + c + S, W[c + S], W[c + S] + up, 'root'); bone('pole' + c + S, W[b + S], W[b + S] + up, 'root')
        bpy.ops.object.mode_set(mode='POSE'); P = self.P = ob.pose.bones
        for b in P: b.rotation_mode = 'ZYX'
        for S in SIDES:
            for c in ('hand', 'ft'): self.P['ik' + c + S]['hold'] = 1.0      # 1: turned by its target, 0: goes with the limb

    # keys: [(u, values...)]
    def vary(self, n, keys):
        """the other ways of changing (moves.py) take over some tracks for a while: {name: (from, to, keys)}"""
        v = self.var.get(n)
        if not v: return keys
        a, b, K = v; return [k for k in keys if k[0] < a - 1e-6] + list(K) + [k for k in keys if k[0] > b + 1e-6]

    def loc(self, b, keys, rest=None):
        keys = self.vary('loc.' + b, keys)
        p = self.P[b]; w = self.W.get(b); down = b[:2] in ('sh', 'el', 'th', 'kn')
        for k in keys:
            d = Vector(k[1:4]) - (rest or w); p.location = (-d.x, -d.y, d.z) if down else d; p.keyframe_insert('location', frame=k[0] * FR)

    def rot(self, b, keys):
        keys = self.vary('rot.' + b, keys)
        p = self.P[b]; down = b[:2] in ('sh', 'el', 'th', 'kn')
        for k in keys:
            e = list(k[1:]) + [0] * (4 - len(k)); e = [x * DG for x in e]; p.rotation_euler = (-e[0], -e[1], e[2]) if down else e; p.keyframe_insert('rotation_euler', frame=k[0] * FR)

    def target(self, n, S, keys):       # hand / foot in the robot's own space, x outward
        keys = self.vary('target.' + n + S, keys)
        for k in keys:
            p = self.P['ik' + n + S]; p.location = Vector((k[1] * SIDES[S], k[2], k[3])) - self.W[n + S]; p.keyframe_insert('location', frame=k[0] * FR)

    def air(self, S, keys):             # hand off the ground: place from the shoulder joint (x outward), weight of it
        keys = self.vary('air.' + S, keys)
        p = self.P['polehand' + S]
        for k in keys:
            p['air'] = [float(k[1] * SIDES[S]), float(k[2]), float(k[3])]; p['airw'] = float(k[4]); p.keyframe_insert('["air"]', frame=k[0] * FR); p.keyframe_insert('["airw"]', frame=k[0] * FR)

    def own(self, n, S, keys):          # hand / foot off the ground in the space of the chest / the hips: (u, x outward, y, z from the joint, weight[, direction of the elbow / knee])
        p = self.P['pole' + n + S]; s = SIDES[S]
        for k in keys:
            d = k[5:8] if len(k) > 5 else ((.5, -.4, -1) if n == 'hand' else (.12, .1, 1))
            p['own'] = [float(k[1] * s), float(k[2]), float(k[3])]; p['ownw'] = float(k[4]); p['ownp'] = [float(d[0] * s), float(d[1]), float(d[2])]
            for q in ('own', 'ownw', 'ownp'): p.keyframe_insert(f'["{q}"]', frame=k[0] * FR)

    def fling(self, keys, air=(), on=(0, 1), com=(), sky=None):
        """the whole body thrown about its middle, as one piece, so nothing in it can meet: (u, forward, round to the left, over to the left) in degrees; air: (from, to, height)
        it flies there, elsewhere between `on` it lies on the road with whatever is lowest (fling.py); com: (u, height of the middle over the road) where that is given by hand;
        sky: (from, to), the game itself has him up there, no height of the clip's own"""
        e = self.fl = self.empty('fling'); e.rotation_mode = 'ZXY'
        for k in keys: e.rotation_euler = [x * DG for x in (*k[1:4], 0, 0)[:3]]; e.keyframe_insert('rotation_euler', frame=k[0] * FR)
        smooth(e); self.fli = dict(air=[list(a) for a in air], on=list(on), com=[list(c) for c in com], **({'sky': list(sky)} if sky else {}))

    def flown(self, fr):
        """middle of the body and its turn at these frames"""
        o = dict(self.fli, c=[], q=[]); q0 = None
        for f in fr:
            self.sc.frame_set(f); q = self.fl.matrix_world.to_quaternion(); c = self.BM[f]['hips'].translation * .5 + self.BM[f]['chest'].translation * .5
            if q0 and q0.dot(q) < 0: q = -q
            q0 = q; o['c'].append([round(x, 4) for x in c]); o['q'].append([round(x, 5) for x in (q.x, q.y, q.z, q.w)])
        return o

    def pole(self, n, mid, S, keys):    # direction the elbow / knee stands out to
        keys = self.vary('pole.' + n + S, keys)
        for k in keys:
            p = self.P['pole' + n + S]; p.location = Vector((k[1] * SIDES[S], k[2], k[3])) - self.W[mid + S]; p.keyframe_insert('location', frame=k[0] * FR)

    def turn(self, n, S, keys):         # world turn of hand / foot: (u, pitch, yaw, roll, weight)
        keys = self.vary('turn.' + n + S, keys)
        p = self.P['ik' + n + S]; s = SIDES[S]
        for k in keys:
            p.rotation_euler = (k[1] * DG, k[2] * s * DG, k[3] * s * DG); p.keyframe_insert('rotation_euler', frame=k[0] * FR)
            p['hold'] = float(k[4] if len(k) > 4 else 1); p.keyframe_insert('["hold"]', frame=k[0] * FR)

    @staticmethod
    def limb(a, t, pole, l0, l1, sg):
        """two bones from a to t, the middle joint towards the pole; sg +1 knee, -1 elbow. Blender's own IK loses its way when a limb is folded right up"""
        d = t - a; L = min(l0 + l1 - .004, max(abs(l0 - l1) + .02, d.length)); d.normalize(); v = pole - d * pole.dot(d); v.normalize()
        c = (l0 * l0 + L * L - l1 * l1) / (2 * l0 * L); s = math.sqrt(max(0, 1 - c * c)); up = d * c + v * s; f = (v * c - d * s) * sg
        y = -up; z = (f - y * f.dot(y)).normalized(); q = Matrix((y.cross(z), y, z)).transposed()
        k = math.acos(max(-1, min(1, (l0 * l0 + l1 * l1 - L * L) / (2 * l0 * l1))))
        return q, q @ Matrix.Rotation(sg * (math.pi - k), 3, 'X'), (t - a).length - l0 - l1

    def bake_body(self):
        smooth(self.ob); self.bones = names = list(self.W); self.BM = []; self.over = {}; A = self.ob.data.bones; W = self.W
        at = lambda q, p: Matrix.Translation(p) @ q.to_4x4()
        for f in range(FR + 1):
            self.sc.frame_set(f); m = {}; P = self.P
            for n in ('hips', 'waist', 'chest', 'neck', 'head', 'shR', 'shL', 'thR', 'thL'):
                m[n] = at(P[n].matrix.to_3x3() @ A[n].matrix_local.to_3x3().inverted(), P[n].matrix.translation)
            for S in SIDES:
                for a, b, c, sg in (('sh', 'el', 'hand', -1), ('th', 'kn', 'ft', 1)):
                    l0 = (W[b + S] - W[a + S]).length * self.len.get(b, one)(f / FR); l1 = (W[c + S] - W[b + S]).length * self.len.get(c, one)(f / FR); j = m[a + S].translation; ik = P['ik' + c + S]
                    t = ik.matrix.translation.copy(); pb = P['pole' + c + S]
                    if 'airw' in pb: t = t.lerp(j + Vector(pb['air']), max(0, min(1, pb['airw'])))
                    pl = P['pole' + c + S].location + W[b + S]
                    if 'ownw' in pb:
                        w = max(0, min(1, pb['ownw'])); B = m['chest' if a == 'sh' else 'hips'].to_3x3(); t = t.lerp(j + B @ Vector(pb['own']), w); pl = pl.normalized().lerp((B @ Vector(pb['ownp'])).normalized(), w)
                    q0, q1, over = self.limb(j, t, pl, l0, l1, sg)
                    if over > 0: self.over.setdefault(c + S, []).append((round(f / FR, 3), round(over, 2)))
                    m[a + S] = at(q0, j); m[b + S] = at(q1, j - q0.col[1] * l0); e = m[b + S].translation - q1.col[1] * l1
                    free = q1 @ P[c + S].matrix_basis.to_3x3(); w = max(0, min(1, ik['hold']))
                    m[c + S] = at(free.to_quaternion().slerp(ik.matrix.to_quaternion(), w).to_matrix(), e)
            self.BM.append(m)
        self.H = {}
        for n in names: self.H[n] = self.empty('b_' + n, [(f, self.BM[f][n]) for f in range(FR + 1)])
        return self.BM

    def ghost(self, n, mats):
        """a carrier that is no bone (the whole truck, its cab): panels may hang on it; the game gets them in the robot's own space"""
        self.H[n] = self.empty('b_' + n, list(enumerate(mats))); self.ghosts = getattr(self, 'ghosts', set()) | {n}
        for f, m in enumerate(mats): self.BM[f][n] = m

    def empty(self, n, mats=None, parent=None):
        e = bpy.data.objects.new(n, None); self.sc.collection.objects.link(e); e.rotation_mode = 'QUATERNION'; e.parent = parent
        if mats:
            q0 = None
            for f, m in mats:
                l, q, s = m.decompose()
                if q0 and q0.dot(q) < 0: q = -q
                q0 = q; e.location = l; e.rotation_quaternion = q; e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_quaternion', frame=f)
            for fc in fcurves(e):
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        return e

    def chain(self, name, s, par, L, tag):
        ax = {'x': 0, 'y': 1, 'z': 2}
        for i, h in enumerate(L or []):
            if h[0] == 'slide':
                e = self.empty(f'{name}_{tag}{i}', None, par)
                for k in h[1]: e.location = (k[1] * s, k[2], k[3]); e.keyframe_insert('location', frame=k[0] * FR)
                smooth(e); par = e
            else:
                pt, a, keys = h; pt = Vector((pt[0] * s, pt[1], pt[2])); g = 1 if a == 'x' else s
                e = self.empty(f'{name}_{tag}{i}', None, par); e.location = pt; e.rotation_mode = 'XYZ'
                for u, d in keys:
                    r = [0, 0, 0]; r[ax[a]] = d * DG * g; e.rotation_euler = r; e.keyframe_insert('rotation_euler', frame=u * FR)
                smooth(e); o = self.empty(f'{name}_{tag}{i}b', None, e); o.location = -pt; par = o
        return par

    def panel(self, name, D):
        """D: host = bone that carries the closed panel; hinge = [(point in the car, axis, [(u, degrees)...]) or ('slide', [(u, x, y, z)...])], outermost first;
        way = [(u0, u1, bone, position, euler)...] places it is handed to, last one is its place on the robot; lock = same as hinge, in the bone's space"""
        S = name[-1] if name[-1] in SIDES and name != 'noseL' else ('L' if name == 'noseL' else 'R'); s = SIDES[S]; T = self.spec['parts'][name]
        chain = lambda par, L, tag: self.chain(name, s, par, L, tag)
        host = D.get('host', 'hips'); car = Matrix([T['car'][i::4] for i in range(4)])
        if host == 'root': base = self.empty(name + '_car')
        else: base = self.empty(name + '_car', None, self.H[host]); base.matrix_basis = self.BM[0][host].inverted()
        par = chain(base, D.get('hinge'), 'h'); c = self.empty(name + '_shut', None, par); c.matrix_basis = car
        fin = lambda n: Matrix.Translation(Vector(self.spec['parts'][n]['p'])) @ Quaternion([self.spec['parts'][n]['q'][i] for i in (3, 0, 1, 2)]).to_matrix().to_4x4()
        shut = lambda n: Matrix([self.spec['parts'][n]['car'][i::4] for i in range(4)])
        if 'tow' in D: c.parent = self.made[D['tow'] + S]; c.matrix_basis = shut(D['tow'] + S).inverted() @ car      # goes along with another panel until its own way begins
        if 'ride' in D:                 # carried by another panel all the way, only the place on it changes
            r = D['ride'] + S; rider = self.made[r]; c.parent = rider; c.matrix_basis = shut(r).inverted() @ car
            def aside(e, a, b):         # out of the arch sideways and back in
                l = e.location.copy()
                for u, x in ((a, 0), (a + .045, 1)) if b else ((a, 1), (a + .07, 0)): e.location = l + Vector((D['out'] * s * x, 0, 0)); e.keyframe_insert('location', frame=u * FR)
                smooth(e)
            aside(c, D['way'][0][0] - .045, 1)
        P = self.made[name] = self.empty(name); P.rotation_mode = 'QUATERNION'
        k = P.constraints.new('COPY_TRANSFORMS'); k.target = c
        for i, w in enumerate(D['way']):
            u0, u1, b = w[:3]; b = b if b in self.H else b + S
            if len(w) > 3: M = Matrix.Translation(Vector((w[3][0] * s, w[3][1], w[3][2]))) @ (Quaternion([T['q'][i] for i in (3, 0, 1, 2)]) if w[4] == 'q' else Euler((w[4][0] * DG, w[4][1] * s * DG, w[4][2] * s * DG), 'ZYX')).to_matrix().to_4x4() @ Matrix.Translation(Vector((-w[5][0] * s, -w[5][1], -w[5][2])) if len(w) > 5 else Vector())
            else:
                q = T['q']; M = Matrix.Translation(Vector(T['p'])) @ Quaternion((q[3], q[0], q[1], q[2])).to_matrix().to_4x4()
                if D.get('swap'): o = self.spec['parts'][name[:-1] + ('L' if S == 'R' else 'R')]; M = Matrix.Translation(Vector(o['p']))
            base = chain(self.H[b], D.get('lock') if w is D['way'][-1] else None, 'k'); t = self.empty(f'{name}_to{i}', None, base); t.matrix_basis = M
            if 'ride' in D: t.parent = rider; t.matrix_basis = fin(r).inverted() @ M; aside(t, w[1], 0)
            k = P.constraints.new('COPY_TRANSFORMS'); k.target = t
            k.influence = 0; k.keyframe_insert('influence', frame=u0 * FR); k.influence = 1; k.keyframe_insert('influence', frame=u1 * FR)
        smooth(P); w = D['way'][-1]; P['end'] = w[2]; P['host'] = host; P['sw'] = (w[0] + w[1]) / 2; P['t'] = [min(x[0] for x in D['way']), w[1]]; P['op'] = min([P['t'][0]] + [h[-1][i][0] for h in (D.get('hinge') or [] if host != 'root' else []) for i in range(len(h[-1]) - 1) if h[-1][i][1:] != h[-1][i + 1][1:]]); return P

    def piece(self, name, carrier, hinge):
        """a cut piece of a panel: rides on its carrier and folds against it; its matrices take the closed car's space to the world"""
        s = SIDES[name[-1]]; P = self.made[name] = self.chain(name, s, self.made[carrier], hinge, 'f'); c = self.made[carrier]
        if P is c: P = self.made[name] = self.empty(name, None, c)
        for k in ('end', 'host', 'sw', 't', 'op'): P[k] = c[k]
        return P
