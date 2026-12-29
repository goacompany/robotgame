# The mass-production robots, change A (V417): the doors swing up like wings, the hands take the ground and lift the front, the feet come down under the
# back, he pushes off the ground, sets one foot after the other under himself in a low crouch and stands up; the doors snap out behind the shoulders.
#   python3 grunt.py g3  (a python with the bpy module)  ->  out/g3-a.json
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tfrig import *
from grunt_car import Car
T = sys.argv[1]; car = Car(T); spec = json.loads(json.dumps(car.spec)); F_ = os.environ.get('TFBEST') or next(f for f in (f'{HERE}/grunt-best-{T}.json', HERE + '/grunt-best.json') if os.path.exists(f)); BEST = json.load(open(F_)) if os.path.exists(F_) else {}
SPAN = {}
def V(name, d, span): SPAN[name] = (d, span); return BEST.get(name, d)
R = Rig(spec); ST = stance('g', T in ('g2', 'g4')); hx, hy, hz = ST['hips']; HE, WE, CE, NE, DE = (ST['E'][k] for k in ('hips', 'waist', 'chest', 'neck', 'head')); G = 1 if HE[1] < 0 else -1      # those two stand the other way round
CLIP = os.environ.get('CLIP', 'A'); exec(open(HERE + '/moves.py').read()) if CLIP != 'A' else 0      # B, C, D: the ways they change at speed
# --- body
R.loc('hips', [(0, 0, .62, -.35), (.05, 0, .60, -.35), (.12, 0, .64, -.35), (.18, 0, .66, -.35), (.235, 0, .82, -.42), (.28, 0, 1.02, -.52), (.38, 0, 1.50, -.76), (.455, 0, 1.46, -.86), (.52, 0, 1.70, -.74),
               (.585, 0, 1.76, -.50), (.645, 0, 1.68, -.32), (.70, 0, 1.62, -.18), (.76, 0, 1.80, -.10), (.84, hx * .4, 2.32, -.03), (.89, hx * .8, 2.70, .02), (.94, hx, hy + .01, hz + .03), (1, hx, hy, hz)])
R.rot('hips', [(0, 90), (.12, 90), (.20, 88), (.28, 88), (.38, 92), (.455, 84), (.52, 60), (.585, 40), (.645, 34), (.70, 32), (.76, 27), (.84, 14, HE[1] * .25, 0), (.92, HE[0] + 3, HE[1] * .85, HE[2] * .8), (.96, HE[0] - 1, *HE[1:]), (1, *HE)])
R.rot('waist', [(0, 0), (.28, 0), (.38, -4), (.47, 2), (.55, 2, 4, 0), (.64, 5, -4, 0), (.72, 6), (.82, 5), (.94, WE[0] - 2, *WE[1:]), (1, *WE)])
R.rot('chest', [(0, 0), (.22, 0), (.34, -10), (.44, -4), (.55, -2, 5, 2), (.64, 3, -5, -2), (.72, 5), (.84, 2), (.93, CE[0] - 2, *CE[1:]), (1, *CE)])
R.rot('neck', [(0, 0), (.36, 0), (.46, -28), (.56, -22), (.645, -18), (.74, -14), (.86, V('nk', -5, 8)), (.91, *V('e_nk', (-.3, G * 7.2, G * -6.3), 8)), (.97, *NE), (1, *NE)])
R.rot('head', [(0, 0), (.42, 0), (.50, -14), (.64, -10), (.84, *V('e_h0', (-4, 0, 0), 9)), (.91, *V('e_hd', (1.8, G * 6.4, G * -4.8), 8)), (.97, *DE), (1, *DE)])
W = R.W; C = W['chest']
# one foot after the other comes forward under the body, low over the ground
(rx, rz, ry), (lx, lz, ly) = ST['ftR'], ST['ftL']
lead = 'R' if rz > lz else 'L'; b0 = (.88, .148, .26); STP = lambda S, a, x, z: [a, (1, x, .148, z)] if S != lead else [(a[0], *b0), (.785, *b0), (.835, (b0[0] + x) / 2, .36, (b0[2] + z) / 2 + .05), (.885, x, .148, z), (1, x, .148, z)]      # low under the body first; as he rises that foot strides out into the stand
STEP_ = {'R': [(.475, .56, .148, -1.18), (.53, .60, .42, -.72), *STP('R', (.59, rx, .148, rz), rx, rz)], 'L': [(.575, .56, .148, -1.18), (.632, .62, .42, -.68), *STP('L', (.69, lx, .148, lz), lx, lz)]}
TOE_ = {'R': [(.455, 0, 9, 0), (.495, 34, 9, 0), (.55, 8, ry * .6, 0), (.585, 0, ry, 0), (1, 0, ry, 0)], 'L': [(.545, 0, 9, 0), (.595, 38, 9, 0), (.655, 8, ly * .6, 0), (.69, 0, ly, 0), (1, 0, ly, 0)]}
TOE_[lead][-1:] = [(.785, 0, dict(R=ry, L=ly)[lead], 0), (.82, 12, dict(R=ry, L=ly)[lead], 0), (.885, 0, dict(R=ry, L=ly)[lead], 0), (1, 0, dict(R=ry, L=ly)[lead], 0)]
for S, d in (('R', 0), ('L', .02)):
    ax, ay, az = ST['arm' + S]
    s = SIDES[S]; L = lambda T: [(min(1, u + d * max(0, 1 - max(0, u - .3) / .15) if 0 < u else u), *r) for u, *r in T]
    R.loc('sh' + S, [(u, C.x + s * x, C.y + y, C.z + z) for u, x, y, z in L([(0, .54, .84, 0), (V('sha', .08, .025), .56, .84, 0), (V('shb', .15, .02), *V('sh0', (1.14, .22, -.05), .12)), (.24, *V('sh1', (1.2, .20, -.12), .14)), (.38, *V('sh1', (1.2, .20, -.12), .14)), (.48, *V('sh2', (1.24, .78, -.04), .08)), (.62, *V('sh3', (1.18, .76, -.04), .1)), (.75, *V('sh4', (1.16, .74, 0), .08)), (.93, ST['sp' + S][0] + .05, *ST['sp' + S][1:]), (1, *ST['sp' + S])])])
    R.target('hand', S, L([(0, .66, .6, -.45), (V('sha', .08, .025), *V('hn0', (.66, .6, -.34), .12)), (V('shb', .15, .02) - .01, *V('hn1', (1.16, .58, -.10), .15)), (.18, 1.36, .50, .42), (.215, 1.44, .50, 1.05), (.25, 1.46, .17, 1.26)]))
    R.air(S, [(0, .1, -1.3, .6, 0), (.47, .1, -1.3, .6, 0), (.55, *(lambda a: (a[0] + .12, a[1], a[2]))(V('a0', (.34, -1.36, .55), .2)), 1), (.63, *(lambda a: (a[0] + .08, a[1], a[2]))(V('a1', (.46, -1.38, .20), .2)), 1), (.68, *(lambda a: (a[0] + .07, a[1] - .02, a[2]))(V('a1', (.46, -1.38, .20), .2)), 1), (.72, *V('a2', (.48, -1.44, .10), .2), 1), (.82, *V('a4', (.40, -1.54, .05), .15), 1), (.91, *(p + q for p, q in zip((ax, ay, az), V('e_a' + 'ol'[S == lead], (.186, .065, -.288) if S == lead else (.134, .025, -.248), .15))), 1), (.96, *(p + q for p, q in zip((ax, ay, az), V('e_b' + 'ol'[S == lead], (.074, .044, .081) if S == lead else (.084, .065, -.005), .12))), 1), (1, ax, ay, az, 1)])
    R.pole('hand', 'el', S, L([(0, *V('pl0', (1.5, 1.2, .4), .6)), (.10, *V('pl1', (4, 2, .4), 1)), (.17, *V('pl2', (4.8, 3, .5), 1)), (.28, 5, 2.4, .3), (.50, 5, 2, -1), (.62, 4.5, 1.6, -2.5), (.75, 4, 1.8, -4), (.86, 2.5, 3, -5), (.97, *(6 * q for q in ST['pa' + S])), (1, *(6 * q for q in ST['pa' + S]))]))
    R.turn('hand', S, L([(0, 90, 0, 0, 0), (.13, 90, 0, 0, 0), (.25, -84, -6, 0, 1), (.47, -84, -6, 0, 1), (.55, -40, 10, 0, 0)]))
    R.rot('hand' + S, [(0, 0), (1, 0)])
    R.target('ft', S, L([(0, .42, .54, -.70), (.05, .42, .52, -.70), (.12, .42, .56, -.70), (.17, .43, .54, -.72), (.235, .44, .70, -.80), (.28, V('ftx', .48, .05), *V('ftz', (.72, -1.00), .12)), (.338, .56, .148, -1.18)]) + STEP_[S])
    R.turn('ft', S, L([(0, 0, 0, 0), (.25, 0, 0, 0), (.335, 0, 9, 0)]) + TOE_[S])
    R.pole('ft', 'kn', S, [(0, .2, -1, 5), (.17, .2, *V('pk', (-1, 5), 1)), (.24, .3, -.5, 5), (.30, V('kx', .9, .4), 1.5, 5), (.45, 1.1, 1.5, 5), (.6, .9, 2.5, 6), (.72, 1.3, 1.5, 6), (.85, .7, 1.8, 6), (.95, *(6 * q for q in ST['pl' + S])), (1, *(6 * q for q in ST['pl' + S]))])
R.bake_body()

P = {}; SZ = {}
late = lambda L, k: [(h[0], [(min(1, q[0] + k), *q[1:]) for q in h[1]]) if h[0] == 'slide' else (h[0], h[1], [(min(1, u + k), a) for u, a in h[2]]) for h in L]
def pan(n, d=0, **D):
    """right panel as written, left one d later"""
    for S, k in (('R', 0), ('L', d)):
        E = dict(D); E['hinge'] = [h if h is DIP else late([h], k)[0] for h in D.get('hinge', [])]; E['lock'] = late(D.get('lock', []), k)
        E['way'] = [(min(1, w[0] + k), min(1, w[1] + k), *w[2:]) for w in D['way']]; P[n + S] = R.panel(n + S, E)
def one(n, **D): P[n] = R.panel(n, D)
def carry(n, like=None, d=0, **D):
    """what cut pieces ride on: a panel without a picture, in the space of the closed car; like: takes its last turn from this part of the robot"""
    for S in SIDES: spec['parts'][n + S] = {'car': [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], 'p': [0, 0, 0], 'q': spec['parts'][like if like in spec['parts'] else like + S]['q'] if like else [0, 0, 0, 1]}
    pan(n, d, **D)
    for S in SIDES: P.pop(n + S)
def cut(n, carrier, hinge=(), d=0):
    for S, k in (('R', 0), ('L', d)): P[n + S] = R.piece(n + S, carrier + S, late(hinge, k)); SZ.setdefault(n, {})
def meta(n, **m): SZ[n] = m
CUTS = car.cuts()
exec(open(HERE + '/grunt-panels.py').read())

# --- to the game, as chugo.py does
STEP = 2; out = {'n': FR // STEP + 1, 'bones': {}, 'parts': {}}; par = {'waist': 'hips', 'chest': 'waist', 'neck': 'chest', 'head': 'neck'}
for S in SIDES: par.update({'sh' + S: 'chest', 'el' + S: 'sh' + S, 'hand' + S: 'el' + S, 'th' + S: 'hips', 'kn' + S: 'th' + S, 'ft' + S: 'kn' + S})
PM = {}; fr = list(range(0, FR + 1, STEP))
for f in fr:
    R.sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for n, o in P.items(): PM.setdefault(n, []).append(o.evaluated_get(dg).matrix_world.copy())
def pack(L, pos=True):
    a = []; q0 = None
    for m in L:
        l, q, s = m.decompose()
        if q0 and q0.dot(q) < 0: q = -q
        q0 = q; a.append([round(x, 4) for x in ((*l,) if pos else ()) + (q.x, q.y, q.z, q.w)])
    return a
for n in R.bones: out['bones'][n] = pack([(R.BM[f][par[n]].inverted() @ R.BM[f][n]) if n in par else R.BM[f][n] for f in fr], n in ('hips', 'neck', 'shR', 'shL'))
for n, L in PM.items():
    D = P[n]; host = D['host']; end = D['end'] if D['end'] in R.bones else D['end'] + n[-1]; sw = D['sw']; i = min(len(fr) - 1, int(sw * FR / STEP))
    out['parts'][n] = {'sw': i, 't': [round(x, 3) for x in D['t']], 'op': round(D['op'], 3), 'a': host, 'b': end, 'A': pack([(R.BM[f][host].inverted() if host != 'root' else Matrix()) @ L[j] for j, f in enumerate(fr[:i + 1])]), 'B': pack([R.BM[f][end].inverted() @ L[j + i] for j, f in enumerate(fr[i:])]), **SZ[n if n in SZ else n[:-1]]}
if hasattr(R, 'fl'): out['fling'] = R.flown(fr)
os.makedirs(HERE + '/out', exist_ok=True); json.dump(out, open(os.environ.get('TFOUT', f'{HERE}/out/{T}-{CLIP.lower()}.json'), 'w'), separators=(',', ':'))
if '--blend' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('--blend') + 1]))
json.dump(SPAN, open(os.environ['TFSPAN'], 'w')) if 'TFSPAN' in os.environ else 0
print('baked', T, out['n'], 'reach', {k: (v[0], max(v, key=lambda q: q[1]), v[-1]) for k, v in R.over.items()})
