# What Slabshot's opened panels show on their inner side while he changes shape: beams, hinges and rams under the roof, two radiator fans behind the grille,
# trim, arm rest and speaker on the doors. Placed on the truck's own skin (mixer-skin.npz) by rays from inside the cab; bare strips and tubes that kit() in
# 19a3-transform-clips.js builds, right side only, mirrored there.      python3 mixer_kit.py  (a python with the bpy module)  ->  src/19a2d-mixer-kit.js
import os, json, zlib, base64
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); SK = np.load(H + '/mixer-skin.npz'); GUN, GRA, STL, CHR, RUB, DRK = 0, 1, 2, 3, 4, 8
out = {}
class Kit:
    def __init__(s, name, *skins):
        s.L = out[name] = []; T = np.concatenate([SK[k] for k in skins]).astype(float) / 4000
        s.bv = BVHTree.FromPolygons([tuple(p) for t in T for p in t], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(T))])
    def hit(s, p, d):
        """depth of the skin seen from inside the cab"""
        q = s.bv.ray_cast(Vector(p), Vector(d))[0]; assert q, p; return q
    def box(s, x0, x1, y0, y1, z0, z1, pal, bev=0, ax='y', sg=-1):
        """a box; bev: its side away from the skin (axis ax, direction sg) is that much smaller"""
        a, b = {'x': (0, (x0, x1)), 'y': (1, (y0, y1)), 'z': (2, (z0, z1))}[ax]; far = max(b) if sg > 0 else min(b)
        lo = [x0, y0, z0]; hi = [x1, y1, z1]
        def P(i, j, k):
            v = [(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]]
            if v[a] == far: v = [c if n == a else c + (bev if c == lo[n] else -bev) for n, c in enumerate(v)]
            return v
        s.L.append((pal, [[P(i, 0, 1), P(i, 0, 0), P(i, 1, 0), P(i, 1, 1)] for i in (0, 1)]))
    def tube(s, a, b, r, pal): s.L.append((pal, (list(a), list(b), r)))
    def ram(s, a, b, r=.024):
        a = np.array(a, float); b = np.array(b, float); m = a + (b - a) * .55; s.tube(a, m, r, GUN); s.tube(m - (m - a) * .08, b, r * .6, CHR)
K = Kit('mroof', 'roof'); y = max(K.hit((x, 2.3, z), (0, 1, 0)).y for x in (.2, .8) for z in (1.4, 2.0, 2.5)) + .004; lo = min(K.hit((x, 2.3, z), (0, 1, 0)).y for x in (.2, .8) for z in (1.4, 2.0, 2.5)); print('roof skin', y, lo)
for z0, z1 in ((1.33, 1.70), (1.80, 2.17), (2.27, 2.62)):
    K.box(.06, .40, lo - .03, y, z0, z1, DRK, .03); K.box(.48, .80, lo - .03, y, z0, z1, DRK, .03)
for z in (1.75, 2.22): K.box(0, .93, lo - .085, y, z - .04, z + .04, GRA, .012)
K.box(0, .93, lo - .06, y, 2.66, 2.74, STL, .015); K.box(0, .93, lo - .06, y, 1.24, 1.30, STL, .012); K.box(.84, .92, lo - .11, y, 1.30, 2.66, GRA, .015); K.box(.405, .475, lo - .07, y, 1.30, 2.66, GUN, .012)
for x in (.14, .38, .62): K.tube((x, lo - .05, 1.262), (x + .18, lo - .05, 1.262), .036, STL if x != .38 else GRA)
K.ram((.78, lo - .10, 1.36), (.78, lo - .10, 2.10)); K.ram((.30, lo - .06, 1.36), (.30, lo - .06, 1.72), .018)
K.tube((.10, lo - .055, 1.32), (.10, lo - .055, 2.64), .014, RUB); K.tube((.14, lo - .055, 1.32), (.14, lo - .055, 2.64), .010, CHR)
K = Kit('mcab', 'cab'); zz = [K.hit((x, yy, 1.8), (0, 0, 1)).z for x in (.15, .4, .65) for yy in (.7, 1.0, 1.4)]; z = min(zz); print('cab skin', min(zz), max(zz))
K.box(.02, .74, .60, .70, z - .13, z + .02, GRA, .015, 'z'); K.box(.02, .74, 1.36, 1.50, z - .13, z + .02, GRA, .02, 'z'); K.box(.04, .72, .69, 1.37, z - .05, z + .01, DRK, 0, 'z')
for i in range(12): x = .07 + i * .056; K.box(x - .006, x + .006, .70, 1.36, z - .075, z - .045, STL, 0, 'z')
c = Vector((.385, 1.03, z)); K.tube(c + Vector((0, 0, -.07)), c + Vector((0, 0, -.14)), .10, GUN); K.tube(c + Vector((0, 0, -.13)), c + Vector((0, 0, -.17)), .05, CHR)
for i in range(8):
    a = i * np.pi / 4; d = Vector((np.cos(a), np.sin(a), 0)); t = Vector((-d.y, d.x, 0)); q = [c + d * .08 + Vector((0, 0, -.10)), c + d * .27 + Vector((0, 0, -.10))]
    K.L.append((GRA, [[list(p + t * -.035 + Vector((0, 0, .015))), list(p + t * -.035 + Vector((0, 0, .003))), list(p + t * .045 + Vector((0, 0, -.022))), list(p + t * .045 + Vector((0, 0, -.010)))] for p in q]))
ring = [c + Vector((np.cos(a) * .30, np.sin(a) * .30, -.10)) for a in np.linspace(0, 2 * np.pi, 13)]
for a, b in zip(ring, ring[1:]): K.tube(a, b, .016, STL)
K.tube((.66, .66, z - .10), (.66, 1.42, z - .12), .032, RUB); K.tube((0, 1.55, z - .04), (.74, 1.55, z - .04), .035, STL); K.ram((.74, .62, z - .05), (.74, 1.4, z - .05), .022)
for nm, sk, z0, z1 in (('mdoor', 'doorR', 2.07, 2.70), ('mdoorF', 'doorFR', 1.32, 1.97)):
    K = Kit(nm, sk); xx = [K.hit((.4, yy, zz), (1, 0, 0)).x for yy in (1.3, 1.5, 1.7) for zz in (z0 + .1, (z0 + z1) / 2, z1 - .1)]; x = min(xx); X = max(xx) + .004; print(nm, x, X)
    K.box(x - .028, X, 1.26, 1.82, z0, z1, DRK, .025, 'x'); K.box(x - .085, x - .02, 1.60, 1.665, z0 + .05, z1 - .05, RUB, .015, 'x'); K.box(x - .045, x - .02, 1.70, 1.76, z0 + .08, z1 - .08, GRA, .01, 'x')
    if nm == 'mdoor':
        K.tube((x - .02, 1.42, 2.56), (x - .045, 1.42, 2.56), .10, GUN); K.tube((x - .04, 1.42, 2.56), (x - .052, 1.42, 2.56), .035, STL); K.tube((x - .075, 1.73, 2.14), (x - .075, 1.73, 2.32), .014, CHR)
        for yy in (1.30, 1.74): K.tube((x - .02, yy, 2.735), (x - .02, yy + .14, 2.735), .028, STL)
    else: K.box(x - .06, x - .02, 1.30, 1.50, z0 + .10, z1 - .10, GRA, .015, 'x'); K.tube((x - .03, 1.28, 2.0), (x - .03, 1.80, 2.0), .02, STL)
v = []; spec = {}
for n, L in out.items():
    spec[n] = [[p, len(d) if isinstance(d, list) else 0] for p, d in L]
    for p, d in L: v += [x for r in d for q in r for x in q] if isinstance(d, list) else [*d[0], *d[1], d[2]]
b = np.round(np.array(v) * 4000).astype('<i2').view(np.uint8); b = np.concatenate([b[0::2], b[1::2]]).tobytes(); c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(b) + c.flush()
S = '// what Slabshot\'s opened panels show inside, placed in Blender (tools/transform-blender/mixer_kit.py). Do not edit by hand\nconst MXKIT=' + json.dumps(spec, separators=(',', ':')) + f',MXKIT_D={{w:{len(v)},n:{len(b)},d:"{base64.b64encode(z).decode()}"}};\n'
open(H + '/../../src/19a2d-mixer-kit.js', 'w').write(S); print({k: len(v) for k, v in spec.items()}, len(S), 'bytes')
