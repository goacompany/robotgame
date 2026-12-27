# the five mass-production cars are one design in five sizes: places are written for g3 and carried over to the others along the car
import json, os
H = os.path.dirname(os.path.abspath(__file__)); ALL = json.load(open(H + '/grunt-parts.json'))
class Car:
    def __init__(s, t):
        s.t = t; s.spec = ALL[t]; a = s.marks('g3'); b = s.marks(t); s.zs = sorted(zip(a[0], b[0])); s.a, s.b = a[1], b[1]
    def marks(s, t):
        P = ALL[t]['parts']; c = lambda n, i, k: P[n]['cb'][i][k]
        return ([c('tailR', 0, 2), c('quarterR', 0, 2), c('quarterR', 1, 2), c('doorR', 1, 2), c('fenderR', 1, 2), c('nose', 1, 2)],
                dict(hood=c('hoodR', 1, 1), deck=c('trunkR', 1, 1), side=c('doorR', 1, 1), w=c('fenderR', 1, 0), tw=c('tailR', 1, 0), lid=c('trunkR', 1, 2), roof=c('cabin', 1, 1)))
    def z(s, v):                     # place along the car
        Z = s.zs
        if v <= Z[0][0]: return round(v + Z[0][1] - Z[0][0], 4)
        for (a, b), (c, d) in zip(Z, Z[1:]):
            if v <= c: return round(b + (v - a) * (d - b) / (c - a), 4)
        return round(v + Z[-1][1] - Z[-1][0], 4)
    def y(s, v, k): return round(v + s.b[k] - s.a[k], 4)          # height, by what it belongs to
    def x(s, v, k='w'): return round(v * s.b[k] / s.a[k], 4)
    def cuts(s):
        """piece -> (panel, planes [x, y, z, d]: kept where x*X+y*Y+z*Z >= d), closed car, right side"""
        X = (1, 0, 0); Z = (0, 0, 1); ge = lambda a, d: (*a, d); le = lambda a, d: (*(-x for x in a), -d); P = s.spec['parts']
        h0, h1 = P['hoodR']['cb'][0][2], P['hoodR']['cb'][1][2]; m = P['hoodR']['cb'][1][1]; a, b = h0 + (h1 - h0) / 3, h0 + (h1 - h0) * 2 / 3; hx = s.HX = .385
        t0 = P['tailR']['cb'][0][2]; ty = s.b['deck']; DK = (0, 1, 1, ty - .05 + t0 + .10); face = tuple(-q for q in DK); s.TX = (s.x(.38, 'tw'), s.x(.80, 'tw')); x0, x1 = s.TX
        return {'hoodA': ('hood', [ge(X, hx), ge(Z, b)]), 'hoodB': ('hood', [ge(X, hx), ge(Z, a), le(Z, b)]), 'hoodC': ('hood', [ge(X, hx), le(Z, a)]),
                'hoodD': ('hood', [le(X, hx), ge(Z, b)]), 'hoodE': ('hood', [le(X, hx), ge(Z, a), le(Z, b)]), 'hoodF': ('hood', [le(X, hx), le(Z, a)]),
                'tailA': ('tail', [le(X, x0), face]), 'tailB': ('tail', [ge(X, x0), le(X, x1), face]), 'tailC': ('tail', [ge(X, x1)]),
                'tailD': ('tail', [le(X, x0), DK]), 'tailE': ('tail', [ge(X, x0), le(X, x1), DK]),
                'trunkA': ('trunk', [le(X, .39)]), 'trunkB': ('trunk', [ge(X, .39)]),
                'glassA': ('rearWin', [ge(X, 0), ge(Z, s.z(-1.16))]), 'glassB': ('rearWin', [ge(X, 0), le(Z, s.z(-1.16))])}
