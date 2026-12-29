# Chugo, change A (V414): the doors open with the arms behind them, the hands take the ground, the car's back rises on them, the feet come down under it,
# he kneels with one hand on the ground, pushes off and stands up.      python3 chugo.py  (a python with the bpy module)
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tfrig import *
BEST = json.load(open(os.environ.get('TFBEST', HERE + '/chugo-best.json'))) if os.path.exists(os.environ.get('TFBEST', HERE + '/chugo-best.json')) else {}
def V(name, d, span):
    """a value the search for passages without collisions may move by +-span (tune_grunt.py); its best find is in chugo-best.json"""
    SPAN[name] = (d, span); return BEST.get(name, d)
SPAN = {}
spec = json.load(open(HERE + '/chugo-parts.json')); R = Rig(spec); ST = stance('speed'); hx, hy, hz = ST['hips']
CLIP = os.environ.get('CLIP', 'A'); exec(open(HERE + '/moves.py').read()) if CLIP != 'A' else 0      # B, C, D: the ways he changes at speed

R.loc('hips', [(0, 0, .62, -.35), (.05, 0, .60, -.35), (.12, 0, .63, -.35), (.22, 0, .60, -.36), (.30, 0, .86, -.50), (.41, 0, 1.52, -.78), (.48, 0, 1.55, -.72), (.58, 0, 1.50, -.50),
               (.63, 0, 1.47, -.44), (.70, 0, 1.70, -.30), (.79, 0, 2.30, -.05), (.86, hx * .5, 2.76, .02), (.925, hx, hy + .01, hz + .03), (1, hx, hy, hz)])
R.rot('hips', [(0, 90), (.12, 90), (.22, 89), (.32, 90), (.41, 94), (.48, 88), (.565, 46), (.63, 35), (.70, 31), (.79, 24), (.90, 5), (.95, -1), (1, 0)])
R.rot('waist', [(0, 0), (.3, 0), (.41, -3), (.52, 2, 4, 0), (.61, 6, -5, 0), (.72, 6, -4, 0), (.84, 6), (.94, ST['waist'] - 2), (1, ST['waist'])])
R.rot('chest', [(0, 0), (.24, 0), (.36, -8), (.46, -6), (.54, 0, 5, 3), (.62, 4, -7, 0), (.74, 4, -4, 0), (.88, -5), (.95, ST['chest'] - 4), (1, ST['chest'])])
R.rot('neck', [(0, 0), (.38, 0), (.48, -28), (.55, -12), (.66, -20), (.79, -20), (.90, -2), (1, ST['neck'])])
R.rot('head', [(0, 0), (.44, 0), (.52, -14), (.66, -8), (.90, 0), (1, ST['head'])])
W = R.W; C = W['chest']
for S, d in (('R', 0), ('L', .035)):
    ax, ay, az = ST['arm' + S]; fx, fz, fy = ST['ft' + S]
    s = SIDES[S]; L = lambda T: [(min(1, u + d if 0 < u < .9 else u), *r) for u, *r in T]
    R.loc('sh' + S, [(u, C.x + s * x, C.y + y, C.z + z) for u, x, y, z in L([(0, .66, .84, 0), (.02, .62, .84, 0), (.09, *V('sh0', (.56, .22, 0), .08)), (.14, *V('shn', (.62, .02, -.04), .08)), (.20, *V('shm', (1.06, .04, -.10), .10)), (.26, *V('sh1', (1.20, .10, -.16), .12)), (.31, *V('sh1', (1.20, .10, -.16), .12)), (.41, *V('shk', (1.20, .30, -.10), .12)), (.52, *V('sh2', (1.24, .80, -.06), .08)), (.62, *V('sh3', (1.2, .80, 0), .1)), (.76, *V('sh4', (1.2, .72, 0), .08)), (.93, 1.13, .72, 0), (1, 1.02, .72, 0)])])
    R.target('hand', S, L([(0, .66, .6, -.45), (.04, .66, .6, -.45), (.085, *V('hn0', (1.02, .6, -.36), .12)), (.13, *V('hn1', (1.48, .60, .02), .15)), (.18, *V('hn2', (1.70, .55, .46), .15)), (.225, *V('hn3', (1.58, .36, .82), .12)), (.265, 1.45, .17, .98)]))
    off = .515 if S == 'R' else .545        # the hand leaves the ground
    R.air(S, [(0, .1, -1.3, .6, 0), (off, .1, -1.3, .6, 0), (off + .08, .25, -1.35, .55, 1), (off + .16, .28, -1.5, .15, 1), (.82, .38, -1.56, .04, 1), (.90, ax + .06, ay - .04, az - .30, 1), (.95, ax + .05, ay + .06, az + .06, 1), (1, ax, ay, az, 1)])
    R.pole('hand', 'el', S, L([(0, .7, 5, .4), (.04, .7, 5, -1), (.09, *V('pl0', (-2, 3, -3), 1.5)), (.14, *V('pl1', (-1, 4, -3), 1.5)), (.20, *V('pl2', (4, 4, -1), 1.5)), (.3, 5, 2.4, .3), (.55, 5, 2, -1), (.68, 4, 1.2, -3), (.85, 2.5, 3, -5), (1, .3, 3.6, -6)]))
    R.turn('hand', S, L([(0, 90, 0, 0, 0), (.14, 90, 0, 0, 0), (.27, -84, -6, 0, 1)]) + ([(.51, -84, -6, 0, 1), (.59, -40, 10, 0, 0)] if S == 'R' else [(.54, -84, -6, 0, 1), (.62, -40, 10, 0, 0)]))
    R.rot('hand' + S, [(0, 0), (1, 0)])
    if S == 'R':
        R.target('ft', S, [(0, .45, .25, -.72), (.22, .45, .25, -.90), (.35, .54, .148, -1.15), (.49, .54, .148, -1.15), (.555, .62, .36, -.60), (.62, fx, .131, fz), (1, fx, .131, fz)])
        R.turn('ft', S, [(0, 80, 0, 0), (.22, 80, 0, 0), (.35, 0, 10, 0), (.48, 0, 10, 0), (.52, 30, 10, 0), (.58, 6, fy * .7, 0), (.62, 0, fy, 0), (1, 0, fy, 0)])
    else:
        R.target('ft', S, [(0, .45, .25, -.72), (.25, .45, .25, -.90), (.38, .54, .148, -1.20), (.50, .54, .148, -1.20), (.58, .55, .33, -1.10), (.70, .55, .33, -1.10), (.79, .64, .46, -.66), (.86, fx, .131, fz), (1, fx, .131, fz)])
        R.turn('ft', S, [(0, 80, 0, 0), (.25, 80, 0, 0), (.38, 0, 10, 0), (.50, 0, 10, 0), (.58, 46, 9, 0), (.70, 46, 9, 0), (.79, 36, 12, 0), (.86, 0, fy, 0), (1, 0, fy, 0)])
    R.pole('ft', 'kn', S, [(0, *V('kp', (-.6, .6, 5), .8)), (.20, *V('kp', (-.6, .6, 5), .8)), (.3, .9, 1.5, 5), (.45, 1.1, 1.5, 5), (.6, .9, 1.5, 6), (.8, .6, 1.8, 6), (1, .55, 1.9, 6)])
R.bake_body()

P = {}
def pan(n, d=0, **D):
    """right panel as written, left one d later"""
    def late(x, k): return min(1, x + k)
    for S, k in (('R', 0), ('L', d)):
        E = dict(D); E['hinge'] = [(h[0], [(late(q[0], k), *q[1:]) for q in h[1]] if h is not DIP else h[1]) if h[0] == 'slide' else (h[0], h[1], [(late(u, k), a) for u, a in h[2]]) for h in D.get('hinge', [])]
        E['lock'] = [(h[0], [(late(q[0], k), *q[1:]) for q in h[1]]) if h[0] == 'slide' else (h[0], h[1], [(late(u, k), a) for u, a in h[2]]) for h in D.get('lock', [])]
        E['way'] = [(late(w[0], k), late(w[1], k), *w[2:]) for w in D['way']]
        P[n + S] = R.panel(n + S, E)
def late(L, k): return [(h[0], [(min(1, q[0] + k), *q[1:]) for q in h[1]]) if h[0] == 'slide' else (h[0], h[1], [(min(1, u + k), a) for u, a in h[2]]) for h in L]
def carry(n, like=None, d=0, **D):
    """what cut pieces ride on: a panel without a picture, in the space of the closed car; like: takes its last turn from this part of the robot"""
    for S in SIDES: spec['parts'][n + S] = {'car': [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], 'p': [0, 0, 0], 'q': spec['parts'][like if like in spec['parts'] else like + S]['q'] if like else [0, 0, 0, 1]}
    pan(n, d, **D)
    for S in SIDES: P.pop(n + S)
def cut(n, carrier, hinge, d=0):
    for S, k in (('R', 0), ('L', d)): P[n + S] = R.piece(n + S, carrier + S, late(hinge, k)); SZ.setdefault(n, {})
exec(open(HERE + '/chugo-panels.py').read())

# --- to the game: bones as quaternions, panels in the space of the bone that carries them, both sampled FR/2 + 1 times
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
out['feet'] = {S: [[round(x, 3) for x in R.BM[f]['ft' + S].translation] for f in fr] for S in SIDES}
json.dump(out, open(os.environ.get('TFOUT', f'{HERE}/chugo-{CLIP.lower()}.json' if CLIP == 'A' else f'{HERE}/out/speed-{CLIP.lower()}.json'), 'w'), separators=(',', ':'))
if '--blend' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('--blend') + 1]))
json.dump(SPAN, open(os.environ['TFSPAN'], 'w')) if 'TFSPAN' in os.environ else 0
print('baked', out['n'], 'samples', 'samples')
print('out of reach', {k: (v[0], max(v, key=lambda q: q[1]), v[-1]) for k, v in R.over.items()})
