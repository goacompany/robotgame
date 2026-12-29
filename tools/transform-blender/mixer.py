# Slabshot, change A (V419): the truck sinks on its springs while the drum makes one last turn, the doors open, the arms come out with the middle wheels on them
# and slam their fists on the road; they press the nose of the whole truck up, the chassis draws in under it as his legs, he turns upright, takes the cab
# with both hands and sets it on his chest, and stands up slowly.      python3 mixer.py  (a python with the bpy module)
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tfrig import *
BF = os.environ.get('TFBEST', HERE + '/mixer-best.json'); BEST = json.load(open(BF)) if os.path.exists(BF) else {}; SPAN = {}
def V(name, d, span):
    """a value the search for passages without collisions may move by +-span (tune_grunt.py); its best find is in mixer-best.json"""
    SPAN[name] = (d, span); return BEST.get(name, d)
spec = json.load(open(HERE + '/mixer-parts.json')); R = Rig(spec); W = R.W; C = W['chest']; ST = stance('mixer')
CLIP = os.environ.get('CLIP', 'A'); exec(open(HERE + '/moves.py').read()) if CLIP != 'A' else 0      # B, C, D: the ways he changes at speed

def mono(T, u):
    """smooth through the keys [(u, value)...], never past one (the game's trk)"""
    if u <= T[0][0]: return T[0][1]
    if u >= T[-1][0]: return T[-1][1]
    i = max(j for j in range(len(T) - 1) if T[j][0] <= u); (a, p), (b, q) = T[i], T[i + 1]; d = b - a; x = (u - a) / d; s = (q - p) / d; m0 = m1 = 0
    if i: r = (p - T[i - 1][1]) / (a - T[i - 1][0]); m0 = 0 if r * s <= 0 else 2 / (1 / r + 1 / s)
    if i + 2 < len(T): r = (T[i + 2][1] - q) / (T[i + 2][0] - b); m1 = 0 if r * s <= 0 else 2 / (1 / r + 1 / s)
    x2 = x * x; x3 = x2 * x; return (2 * x3 - 3 * x2 + 1) * p + (x3 - 2 * x2 + x) * d * m0 + (3 * x2 - 2 * x3) * q + (x3 - x2) * d * m1

# --- the truck as one thing: springs, then its nose comes up about the last axle
NOSE = [(0, 0), (.03, -.5), (.09, .5), (.20, 0), (.265, -.2), (.30, -1.3), (.34, 3), (.40, 13), (.455, 22), (.50, 24), (.54, 23), (.62, 14)]
NOSE = R.vary('NOSE', NOSE)
SINK = [(0, 0), (.045, -.07), (.10, .015), (.16, -.02), (.22, 0), (.275, .0), (.30, -.05), (.34, 0)]
AX = Vector((0, .5, -2.5))
def truck(u): return Matrix.Translation(Vector((0, mono(SINK, u), 0)) + AX) @ Matrix.Rotation(-mono(NOSE, u) * DG, 4, 'X') @ Matrix.Translation(-AX)
HIP = Vector((0, .60, .35)); UP0 = .50      # up to here he lies in it, belly down
K = [i / 50 for i in range(26)]; hp = [(u, *(truck(u) @ HIP)) for u in K]
ST = stance('mixer'); hx, hy, hz = ST['hips']; HE, WE, CE, NE, DE = (ST['E'][k] for k in ('hips', 'waist', 'chest', 'neck', 'head'))      # the stand he ends in
R.loc('hips', hp + [(.56, 0, 2.00, -.02), (.62, 0, 2.16, -.06), (.68, 0, 2.06, -.06), (.74, 0, 2.16, -.03), (.83, hx * .4, 3.03, .0), (.88, hx * .8, 3.40, .02), (.935, hx, hy, hz + .02), (1, hx, hy, hz)])
R.rot('hips', [(u, 90 - mono(NOSE, u)) for u in K] + [(.56, 44), (.62, 24), (.68, 20), (.74, 21), (.83, *V('e_p0', (13, HE[1] * .3, 0), 5)), (.91, *V('e_p1', (HE[0] + 3, HE[1] * .85, HE[2] * .8), 4)), (.955, HE[0] - 1, *HE[1:]), (1, *HE)])
R.rot('waist', [(0, 0), (.3, 0), (.42, V('wx', -4, 8)), (.50, V('wy', -2, 8)), (.58, 3), (.66, -4), (.69, 3), (.76, 3), (.86, *V('e_w0', (1, 0, 0), 3)), (.93, *V('e_w', (2, 1, -1), 3)), (1, *WE)])
R.rot('chest', [(0, 0), (.3, 0), (.42, V('cx', -5, 9)), (.50, V('cy', -2, 9)), (.58, 2), (.655, -7), (.69, 4), (.76, 3), (.86, *V('e_c0', (-3, 0, 0), 5)), (.93, *V('e_c', (6, 3, -2), 4)), (1, *CE)])
N0 = W['neck']; R.loc('neck', [(0, 0, N0.y - .5, N0.z + .04), (.76, 0, N0.y - .5, N0.z + .04), (.87, 0, N0.y, N0.z), (1, 0, N0.y, N0.z)]); R.rot('neck', [(0, 0), (.74, 14), (.86, -6), (.91, *V('e_nk', (2, -4, 0), 6)), (.96, *NE), (1, *NE)]); R.rot('head', [(0, 0), (.76, 16), (.89, *V('e_hd', (-8, -4, 0), 6)), (.95, *DE), (1, *DE)])
LEGIN = .74; R.len.update({k: (lambda u: mono([(0, LEGIN), (.29, LEGIN), (.43, 1)], u)) for k in ('kn', 'ft')}); R.len.update({k: (lambda u: mono([(0, .8), (.10, .8), (.22, 1)], u)) for k in ('el', 'hand')})
for S, d in (('R', 0), ('L', .03)):
    ax, ay, az = ST['arm' + S]; sx, sy, sz = ST['at' + S]; fx, fz, fy = ST['ft' + S]
    s = SIDES[S]; L = lambda T, a=.02, b=.49: [(u + d if a < u < b else u, *r) for u, *r in T]
    # the arm lies along the chassis behind the elbow, the middle wheel already on it: it comes out sideways, wheel and all, swings forward and slams its fist down
    R.loc('sh' + S, [(u, C.x + s * x, C.y + y, C.z + z) for u, x, y, z in L([(0, .30, -1.39, .10), (.025, .30, -1.39, .10), (.07, *V('sa', (.98, -1.38, .30), .15)), (.11, *V('sb', (1.35, -1.05, .05), .15)), (.175, *V('sc', (1.45, -.25, -.15), .15)), (.22, *V('sh1', (1.45, .0, -.12), .15)), (.27, *V('sh1', (1.45, .0, -.12), .15)), (.43, *V('sh2', (1.48, -.30, -.25), .2)), (.52, 1.24, .55, 0), (.62, *V('sh3', (1.33, .74, -.02), .08)), (.76, *V('sh3', (1.33, .74, -.02), .08)), (.89, *ST['sp' + S]), (1, *ST['sp' + S])])])
    fist = V('fist', (1.80, .40, .74), .15); T0 = lambda u, x, y, z: tuple(truck(u) @ Vector((x, y, z)))
    R.target('hand', S, L([(0, *T0(0, .30, .50, -1.825)), (.025, *T0(.025, .30, .50, -1.825)), (.07, *V('ha', (.98, .50, -1.83), .12)), (.11, *V('hh', (1.42, .55, -1.40), .15)), (.17, *V('hn2', (1.62, .98, -.45), .2)), (.215, *V('hn3', (1.64, 1.25, -.05), .2)), (.262, *fist), (.27, *fist), (.50, *fist)])
             + [(.54, *V('hb', (1.95, 1.10, .74), .15)), (.585, 1.85, 1.90, .80), (.615, 1.70, 2.20, 1.25), (.645, *V('hg', (1.30, 2.42, 1.62), .12)), (.685, *V('hc', (1.30, 2.34, 1.08), .12)), (.70, 1.33, 2.32, 1.08), (.765, *V('hd', (1.78, 2.20, -.10), .15)), (.83, *V('he', (1.80, 2.45, -.30), .2)), (.90, *(p + q for p, q in zip((sx + ax, sy + ay, sz + az), V('e_a' + S, (.25, -.02, -.15), .25)))), (.955, *(p + q for p, q in zip((sx + ax, sy + ay, sz + az), V('e_b' + S, (.12, .08, .05), .2)))), (1, sx + ax, sy + ay, sz + az)])
    R.pole('hand', 'el', S, L([(0, 0, 5, 0), (.11, 0, 5, 0), (.22, *V('pl1', (.2, 5, -2), 1)), (.30, *V('pl2', (.3, 4, -3), 1)), (.46, *V('pl4', (.4, 3, -4), 2))]) + [(.54, *V('pl5', (.6, 1, -5), 2)), (.60, .9, -1.5, -4), (.65, *V('pl3', (1.2, -3, -3), 1)), (.70, *V('pl3', (1.2, -3, -3), 1)), (.77, 1, -1, -5), (.85, *V('e_p' + S, (.2, 1.5, -6), 1)), (.97, *(6 * q for q in ST['pa' + S])), (1, *(6 * q for q in ST['pa' + S]))])
    R.turn('hand', S, L([(0, 90, 0, 0, 0), (.16, 60, 0, 0, 0), (.25, 0, -14, 0, 1), (.27, 0, -14, 0, 1)]) + [(.50, 0, -14, 0, 1), (.55, 20, -10, 0, 0), (.62, 0, 0, 0, 0), (1, 0, 0, 0, 0)]); R.rot('hand' + S, [(0, 0), (1, 0)])
    if S == 'R': F = [(0, *T0(0, .42, .60, -2.05)), (.29, *T0(.29, .42, .60, -2.05)), (.345, .44, .46, -1.35), (.395, .60, .42, -.40), (.43, .70, .112, V('fzR', -.02, .3)), (.78, .66, .112, V('fzR', -.02, .3)), (.815, .78, .30, -.14), (.85, fx, .112, fz), (1, fx, .112, fz)]; Q = [(0, 80, 0, 0), (.29, 80, 0, 0), (.345, 50, 0, 0), (.395, 6, 8, 0), (.43, 0, 10, 0), (.78, 0, 10, 0), (.85, 0, fy, 0), (1, 0, fy, 0)]
    else: F = [(0, *T0(0, .42, .60, -2.05)), (.29, *T0(.29, .42, .60, -2.05)), (.36, *T0(.36, .42, .60, -2.05)), (.415, .44, .46, -1.35), (.465, .60, .42, -.40), (.50, .70, .112, V('fzL', -.10, .3)), (.70, .67, .112, V('fzL', -.10, .3)), (.735, .78, .30, .08), (.77, fx, .112, fz), (1, fx, .112, fz)]; Q = [(0, 80, 0, 0), (.29, 80, 0, 0), (.36, 70, 0, 0), (.415, 50, 0, 0), (.465, 6, 8, 0), (.50, 0, 10, 0), (.70, 0, 10, 0), (.77, 0, fy, 0), (1, 0, fy, 0)]
    R.target('ft', S, F); R.turn('ft', S, Q); R.pole('ft', 'kn', S, [(0, *V('kp', (.4, -3, .6), .8)), (.28, *V('kp', (.4, -3, .6), .8)), (.36 if S == 'L' else .32, 1.2, .8, 5), (.43 if S == 'L' else .395, *V('ks', (1.7, 1.1, 5), 1.5)), (.53, *V('ks', (2.8, .7, 4.6), 1.5)), (.6, 2.0, 1.5, 5), (.8, *V('e_k0', (1.2, 1.8, 6), 1.5)), (.88, *V('e_k1' + S, tuple(6 * q for q in ST['pl' + S]), 2)), (.95, *(6 * q for q in ST['pl' + S])), (1, *(6 * q for q in ST['pl' + S]))])
R.bake_body(); BM = R.BM
R.ghost('truck', [truck(f / FR) for f in range(FR + 1)])
def mat(T): return Matrix([T[i::4] for i in range(4)])
def fin(n): p = spec['parts'][n]; return Matrix.Translation(Vector(p['p'])) @ Quaternion([p['q'][i] for i in (3, 0, 1, 2)]).to_matrix().to_4x4()
FIX = fin('cab') @ mat(spec['parts']['cab']['car']).inverted()          # the closed car's space as the chest sees it once the cab is on
def between(A, B, w, c, r=None):
    a, b = A.decompose()[1], B.decompose()[1]; q = a.slerp(b if a.dot(b) >= 0 else -b, w if r is None else r).to_matrix().to_4x4(); return Matrix.Translation((A @ c).lerp(B @ c, w)) @ q @ Matrix.Translation(-c)
CC = Vector((0, 1.3, 2.1)); HOLD = Vector(V('hold', (0, .16, .80), .1)); BACK = Vector(V('back', (0, .12, -.40), .15)); cab = []; rear = []
for f in range(FR + 1):
    u = f / FR; B = BM[f]['chest'] @ Matrix.Translation(HOLD * mono([(0, 1), (.635, 1), (.68, 0), (1, 0)], u)) @ FIX; cab.append(between(BM[f]['truck'], B, mono([(.49, 0), (.61, 1)], u), CC, mono([(.52, 0), (.675, 1)], u)))
    B = BM[f]['chest'] @ Matrix.Translation(BACK * mono([(0, 1), (.65, 1), (.69, 0), (1, 0)], u)) @ FIX; rear.append(between(BM[f]['truck'], B, mono([(.47, 0), (.56, 1)], u), Vector((0, 1.3, 1.28))))
R.ghost('cab', cab); R.ghost('rear', rear)       # its front, which he takes in his hands, and its back wall with the roof: they close on the chest from both sides

P = {}; SZ = {}
def meta(n, **m): SZ[n] = m
def late(L, k): return [(h[0], [(min(1, q[0] + k), *q[1:]) for q in h[1]]) if h[0] == 'slide' else (h[0], h[1], [(min(1, u + k), a) for u, a in h[2]]) for h in L]
def pan(n, d=0, **D):
    """right panel as written, left one d later; turn: goes the same way round on both sides"""
    for S, k in (('R', 0), ('L', d)):
        if n + S not in spec['parts']: continue
        if D.get('only', S) != S: continue
        E = dict(D); E.pop('only', 0); g = -1 if S == 'L' else 1; E['hinge'] = [(h[0], h[1], [(u, a * g) for u, a in h[2]]) if D.get('turn') and h[1] == 'z' else h for h in late(D.get('hinge', []), k)]; E['lock'] = late(D.get('lock', []), k)
        E['way'] = [(min(1, w[0] + k), min(1, w[1] + k), *w[2:]) for w in D['way']]; P[n + S] = R.panel(n + S, E)
def one_(n, **D): P[n] = R.panel(n, D)
def carry(n, d=0, **D):
    for S in SIDES: spec['parts'][n + S] = {'car': [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], 'p': [0, 0, 0], 'q': [0, 0, 0, 1]}
    pan(n, d, **D)
    for S in SIDES: P.pop(n + S)
def off(u0, u1, x, y, z): return [('slide', [(0, x, y, z), (u0, x, y, z), (u1, 0, 0, 0)])]     # stands off its place by this much, then sits down
exec(open(HERE + '/mixer-panels.py').read())

# --- to the game: bones as quaternions, panels in the space of the bone that carries them, both sampled FR/2 + 1 times
STEP = 2; fr = list(range(0, FR + 1, STEP)); out = {'n': len(fr), 'bones': {}, 'parts': {}, 'len': {k: [round(R.len[k](f / FR), 4) for f in fr] for k in ('el', 'hand', 'kn', 'ft')}}; par = {'waist': 'hips', 'chest': 'waist', 'neck': 'chest', 'head': 'neck'}
for S in SIDES: par.update({'sh' + S: 'chest', 'el' + S: 'sh' + S, 'hand' + S: 'el' + S, 'th' + S: 'hips', 'kn' + S: 'th' + S, 'ft' + S: 'kn' + S})
PM = {}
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
for n in [*R.bones, *sorted(R.ghosts)]: out['bones'][n] = pack([(BM[f][par[n]].inverted() @ BM[f][n]) if n in par else BM[f][n] for f in fr], n in ('hips', 'neck', 'shR', 'shL', *R.ghosts))
for n, L in PM.items():
    D = P[n]; host = D['host']; end = D['end'] if D['end'] in R.bones else D['end'] + n[-1]; sw = D['sw']; i = min(len(fr) - 1, int(sw * FR / STEP))
    out['parts'][n] = {'sw': i, 't': [round(x, 3) for x in D['t']], 'op': round(D['op'], 3), 'a': host, 'b': end, 'A': pack([(BM[f][host].inverted() if host != 'root' else Matrix()) @ L[j] for j, f in enumerate(fr[:i + 1])]), 'B': pack([BM[f][end].inverted() @ L[j + i] for j, f in enumerate(fr[i:])]), **SZ.get(n, SZ.get(n[:-1], {}))}
if hasattr(R, 'fl'): out['fling'] = R.flown(fr)
json.dump(out, open(os.environ.get('TFOUT', HERE + '/mixer-a.json' if CLIP == 'A' else f'{HERE}/out/mixer-{CLIP.lower()}.json'), 'w'), separators=(',', ':'))
if '--blend' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('--blend') + 1]))
json.dump(SPAN, open(os.environ['TFSPAN'], 'w')) if 'TFSPAN' in os.environ else 0
print('baked', out['n'], 'samples', len(P), 'panels; missing', [n for n in spec['parts'] if n not in P and n not in ('gunR', 'gunL')])
print('out of reach', {k: (v[0], max(v, key=lambda q: q[1]), v[-1]) for k, v in R.over.items()})
