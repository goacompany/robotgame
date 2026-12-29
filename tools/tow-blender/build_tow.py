# The tow truck (car form of the new tow-truck robot), a light Korean cab-over wrecker: rounded cab, crane bed, lamps and tackle.
# blender python build_tow.py  -> tow-car.blend ; render.py takes the pictures. Game coordinates: x across, y up, z forward, ground y = 0.
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(D, 'kit_t.py')).read())
def psdf(P):
    P = np.array(P)
    def f(a, b):
        q = np.stack([a, b], 1); d = np.full(len(a), np.inf); inside = np.zeros(len(a), bool)
        for i in range(len(P)):
            p0, p1 = P[i - 1], P[i]; e = p1 - p0; w = q - p0; t = np.clip((w @ e) / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(w - t[:, None] * e, axis=1))
            c = (p0[1] > q[:, 1]) != (p1[1] > q[:, 1]); xs = p0[0] + (q[:, 1] - p0[1]) * e[0] / (e[1] if abs(e[1]) > 1e-12 else 1e-12); inside ^= c & (q[:, 0] < xs)
        return np.where(inside, -d, d)
    return f
# ---- the cab: side outline, plan and front view, blended into one smooth body ----
SIDE = psdf(rpoly([(.62, .52), (2.90, .52), (3.03, .66, .1), (3.04, 1.06, .2), (2.97, 1.34, .3), (2.80, 1.56, .12), (2.02, 2.46, .22), (1.55, 2.60, .5), (.78, 2.58, .16), (.62, 2.40)], .1, 7))
PLAN = psdf(rpoly([(-1.03, .55, .08), (1.03, .55, .08), (1.04, 2.50, .5), (.86, 2.98, .3), (.40, 3.08, .9), (-.40, 3.08, .9), (-.86, 2.98, .3), (-1.04, 2.50, .5)], .2, 7))
FRONT = psdf(rpoly([(-1.0, .42, .1), (1.0, .42, .1), (1.045, 1.10, .5), (1.04, 1.58, .3), (.93, 2.40, .2), (.72, 2.62, .4), (-.72, 2.62, .4), (-.93, 2.40, .2), (-1.04, 1.58, .3), (-1.045, 1.10, .5)], .15, 7))
def cabf(x, y, z): return smax(smax(SIDE(z, y), PLAN(x, z), .10), FRONT(x, y), .12)
ISO = {}
def S(off):
    # the body is found once; the other depths are the same points moved along its normals
    if 0 not in ISO:
        ISO[0] = iso(cabf, 0, (0, 1.5, 1.75), (1.06, 1.12, 1.35), 72); me = ISO[0].data; co = np.array([v.co for v in me.vertices]); P = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1); ISO['P'] = P; ISO['n'] = grad(cabf, P)[0]
    if off not in ISO:
        o = copy(ISO[0]); Q = ISO['P'] + ISO['n'] * off; o.data.vertices.foreach_set('co', np.stack([Q[:, 0], -Q[:, 2], Q[:, 1]], 1).ravel().astype(np.float32)); o.data.update(); ISO[off] = o
    return copy(ISO[off])
def skin(a, b): return boo(S(a), S(b))           # a layer between two depths of the body
def surf(axis, p, q, lo, hi):                    # where the cab's surface is, going out along one axis
    for _ in range(40):
        m = (lo + hi) / 2; P = {'x': (m, p, q), 'z': (p, q, m), 'y': (p, m, q)}[axis]
        if cabf(*[np.array([v]) for v in P])[0] < 0: lo = m
        else: hi = m
    return lo
# openings, as outlines: side ones in (z, y), front ones in (x, y)
DOOR = rpoly([(1.17, .80), (2.50, .80), (2.62, 1.56, .2), (2.02, 2.42, .12), (1.17, 2.42)], .09)
WDOOR = rpoly([(1.27, 1.62), (2.44, 1.62, .1), (1.97, 2.31, .1), (1.27, 2.31)], .1)
WQTR = rpoly([(.74, 1.68), (1.06, 1.68), (1.06, 2.30), (.80, 2.30, .16)], .08)
WIND = rpoly([(-.90, 1.62), (.90, 1.62), (.82, 2.38, .16), (-.82, 2.38, .16)], .12)
WBACK = rpoly([(-.72, 1.80), (.72, 1.80), (.70, 2.28), (-.70, 2.28)], .1)
GRILL = rpoly([(-.40, 1.17), (.40, 1.17), (.44, 1.29), (-.44, 1.29)], .05)
LAMP = rpoly([(.55, 1.05, .06), (.93, 1.08, .14), (.99, 1.46, .2), (.62, 1.50, .1)], .08)
def mx(P): return [(-a, b) for a, b in P][::-1]
def sidecut(P, s): return prism(P, .45 * s, 1.35 * s, 'x')
def frontcut(P): return prism(P, 1.55, 3.5, 'z')
def archcyl(z, r, a=.42, b=1.4, s=1): return cyl((a * s, .48, z), (b * s, .48, z), r, n=64)
FAZ, RAZ = 1.95, -1.75
def cab():
    shell = skin(0, -.055)
    for s in (1, -1):
        d = boo(boo(copy(shell), sidecut(DOOR, s), 'INTERSECT'), sidecut(grow(WDOOR, .035), s)); boo(d, archcyl(FAZ, .60, s=s))
        puti('door' + ('R' if s > 0 else 'L'), 'white', d, cabf)
    body = copy(shell)
    for s in (1, -1):
        for P in (grow(DOOR, .011), grow(WQTR, .03)): boo(body, sidecut(P, s))
        boo(body, archcyl(FAZ, .60, s=s))
    boo(body, frontcut(grow(WIND, .035))); boo(body, prism(grow(WBACK, .03), 0, 1.0, 'z')); boo(body, frontcut(GRILL))
    for s in (1, -1): boo(body, frontcut(grow(LAMP if s > 0 else mx(LAMP), .012)))
    boo(body, prism(rpoly([(-.50, .56), (.50, .56), (.55, .78), (-.55, .78)], .05), 2.7, 3.5, 'z'))
    for s in (1, -1):        # shut line of the nose panel, from the lamp up to the windscreen and down to the bumper
        boo(body, prism([(s * a, b) for a, b in ((.655, 1.49), (.665, 1.49), (.785, 1.60), (.775, 1.60))], 2.4, 3.5, 'z'))
    puti('cab', 'white', body, cabf); drop(shell)
    # panes: a black seal and tinted glass, set a little into the body
    def pane(P, cut, name):
        g = boo(skin(-.020, -.032), cut(P), 'INTERSECT'); puti(name, 'glass', g, cabf)
        r = skin(-.006, -.040); boo(r, cut(grow(P, .034)), 'INTERSECT'); boo(r, cut(P)); puti(name, 'black', r, cabf)
    pane(WIND, frontcut, 'wind'); pane(WBACK, lambda P: prism(P, 0, 1.0, 'z'), 'back')
    for s in (1, -1):
        pane(WDOOR, lambda P, s=s: sidecut(P, s), 'door' + ('R' if s > 0 else 'L')); pane(WQTR, lambda P, s=s: sidecut(P, s), 'cab')
    # grille: a dark recess with three bright blades
    puti('grille', 'black', boo(skin(-.045, -.058), frontcut(grow(GRILL, .02)), 'INTERSECT'), cabf)
    for y in (1.195, 1.230, 1.265):
        puti('grille', 'chrome', boo(skin(-.018, -.050), frontcut(rpoly([(-.39, y - .006), (.39, y - .006), (.39, y + .006), (-.39, y + .006)], .004)), 'INTERSECT'), cabf)
    # headlamps: bright housing with two lenses, amber flasher along the top
    for s in (1, -1):
        L = LAMP if s > 0 else mx(LAMP)
        h = boo(skin(-.044, -.062), frontcut(grow(L, .03)), 'INTERSECT'); puti('lamp', 'dark', h, cabf)
        e = boo(skin(-.006, -.040), frontcut(L), 'INTERSECT'); boo(e, frontcut(rpoly([(s * .50, 1.352), (s * 1.2, 1.352), (s * 1.2, 1.372), (s * .50, 1.372)], 0)), 'INTERSECT'); puti('lamp', 'led', e, cabf)
        a = boo(skin(-.004, -.034), frontcut(L), 'INTERSECT'); boo(a, box(-1.2, 1.2, .9, 1.375, 1.6, 3.5)); puti('lamp', 'amber', a, cabf)
        r = skin(.001, -.050); boo(r, frontcut(grow(L, .012)), 'INTERSECT'); boo(r, frontcut(grow(L, -.022))); puti('lamp', 'silver', r, cabf)
        for x, y, rr in ((.755, 1.275, .082), (.80, 1.135, .052)):
            z = surf('z', s * x, y, 1.6, 3.4) - .030
            put('lamp', 'chrome', lathe([(-.03, 0), (-.03, rr), (.022, rr * 1.04), (.030, rr * .86), (.012, rr * .80), (.012, 0)], 40, between((s * x, y, z), (s * x, y, z + 1))[0]))
            put('lamp', 'lens', lathe([(.008, 0), (.008, rr * .80), (.026, rr * .55), (.036, 0)], 40, between((s * x, y, z), (s * x, y, z + 1))[0]))
    # wheel wells, so that nobody looks into the cab from below; a slim dark lip round each arch
    for s in (1, -1):
        w = lathe([(.50, .62), (.99, .62), (.99, .64), (.50, .64)], 72, between((0, .48, FAZ), (s, .48, FAZ))[0]); boo(w, box(-2, 2, -1, .52, 0, 4)); put('well', 'black', w)
        put('well', 'black', box(min(s * .50, s * .53), max(s * .50, s * .53), .52, 1.08, FAZ - .60, FAZ + .60))
        lip = skin(.014, -.02); boo(lip, archcyl(FAZ, .665, .7, 1.4, s), 'INTERSECT'); boo(lip, archcyl(FAZ, .598, .6, 1.5, s)); boo(lip, box(-2, 2, -1, .56, 0, 4)); puti('cab', 'dark', lip, cabf)
    # bumper, bent round the whole nose in one piece, with intake and fog lamps
    def zone(y0, y1, z0): return box(-1.4, 1.4, y0, y1, z0, 3.6)
    b = boo(S(.040), S(-.025)); boo(b, zone(.47, 1.005, 2.56), 'INTERSECT')
    for s in (1, -1): boo(b, archcyl(FAZ, .668, s=s))
    boo(b, prism(rpoly([(-.46, .58), (.46, .58), (.52, .76), (-.52, .76)], .05), 2.8, 3.5, 'z'))
    for s in (1, -1): boo(b, prism([(s * .76 + .099 * math.cos(2 * PI * i / 40), .70 + .099 * math.sin(2 * PI * i / 40)) for i in range(40)], 2.6, 3.5, 'z'))
    puti('bumper', 'teal', b, cabf)
    puti('bumper', 'black', boo(skin(-.050, -.064), prism(rpoly([(-.55, .55), (.55, .55), (.58, .80), (-.58, .80)], .05), 2.7, 3.5, 'z'), 'INTERSECT'), cabf)
    for y in (.63, .70): put('bumper', 'dark', tube([(x, y, surf('z', x, y, 1.6, 3.4) + .006) for x in np.linspace(-.505, .505, 15)], .013, 8))
    for s in (1, -1):
        z = surf('z', s * .76, .70, 1.6, 3.4) + .032
        put('bumper', 'chrome', lathe([(-.09, 0), (-.09, .085), (.012, .096), (.022, .082), (.004, .072), (.004, 0)], 32, between((s * .76, .70, z), (s * .76, .70, z + 1))[0]))
        put('bumper', 'lens', lathe([(0, 0), (0, .074), (.022, .045), (.028, 0)], 32, between((s * .76, .70, z), (s * .76, .70, z + 1))[0]))
    # a teal band carries the bumper's colour back to the doors
    for s in (1, -1):
        st = skin(.006, -.012); boo(st, sidecut(rpoly([(2.56, .97), (3.3, .97), (3.3, 1.0), (2.56, 1.0)], .004), s), 'INTERSECT'); puti('bumper', 'teal', st, cabf)
    # lower edge of the cab
    for s in (1, -1): put('cab', 'dark', box(min(s * .90, s * 1.0), max(s * .90, s * 1.0), .50, .60, .66, 1.34, .02))
def fit():
    for s, n in ((1, 'R'), (-1, 'L')):
        # door handle, mirror on two arms, amber side lamp
        x = surf('x', 1.50, 1.32, 0, s * 1.3) if s > 0 else -surf('x', 1.50, 1.32, 0, 1.3)
        put('door' + n, 'black', box(min(x - .01 * s, x + .030 * s), max(x - .01 * s, x + .030 * s), 1.455, 1.53, 1.25, 1.44, .018))
        a = (surf('x', 1.70, 2.45, 0, 1.3) - .03) * s; b = (surf('x', 2.10, 2.185, 0, 1.3) - .03) * s
        put('door' + n, 'black', tube([(a, 1.70, 2.45), (s * 1.17, 1.76, 2.55), (s * 1.22, 1.88, 2.56)], .022, 10, 6))
        put('door' + n, 'black', tube([(b, 2.10, 2.185), (s * 1.10, 2.12, 2.36), (s * 1.22, 2.05, 2.56)], .018, 10, 6))
        put('door' + n, 'black', box(min(s * 1.17, s * 1.30), max(s * 1.17, s * 1.30), 1.76, 2.13, 2.47, 2.61, .05))
        put('door' + n, 'chrome', box(min(s * 1.185, s * 1.285), max(s * 1.185, s * 1.285), 1.79, 2.10, 2.458, 2.480, .008))
        x = (surf('x', 1.14, 2.66, 0, 1.3)) * s
        put('cab', 'amber', box(min(x - .02 * s, x + .018 * s), max(x - .02 * s, x + .018 * s), 1.11, 1.16, 2.60, 2.74, .016))
    # wipers
    for x0, x1 in ((.62, .02), (-.10, -.70)):
        P = [(x0 + (x1 - x0) * k / 10, 1.645 + .17 * k / 10, 0) for k in range(11)]
        put('wind', 'black', tube([(x, y, surf('z', x, y, 1.6, 3.4) + .016) for x, y, _ in P], .012, 8))
        put('wind', 'black', tube([(x0 - .03, 1.56, surf('z', x0 - .03, 1.56, 1.6, 3.4) - .01), (x0 - .03, 1.60, surf('z', x0 - .03, 1.60, 1.6, 3.4) + .03), ((x0 + x1) / 2, 1.73, surf('z', (x0 + x1) / 2, 1.73, 1.6, 3.4) + .02)], .014, 8))
    # inside: floor, seats, dashboard, wheel
    put('inside', 'inner', box(-.98, .98, .98, 1.06, .68, 2.62)); put('inside', 'inner', box(-.98, .98, .56, 1.0, .66, 1.30))
    for x in (-.50, .50):
        put('inside', 'seat', box(x - .30, x + .30, 1.04, 1.34, .96, 1.56, .08))
        M = Matrix.Translation((x, 1.28, 1.02)) @ Matrix.Rotation(-.18, 4, 'X'); put('inside', 'seat', box(-.29, .29, 0, .68, -.10, .09, .08, M=M)); put('inside', 'seat', box(-.14, .14, .74, .94, -.10, .02, .05, M=M)); put('inside', 'dark', box(-.06, .06, .64, .78, -.07, -.01, M=M))
    put('inside', 'dark', box(-.97, .97, 1.04, 1.52, 2.34, 2.66, .10))
    put('inside', 'black', ring((.50, 1.60, 2.20), .23, .028, (0, .45, -1))); put('inside', 'black', tube([(.50, 1.34, 2.45), (.50, 1.60, 2.20)], .04, 10))
    for a in (0, 2.1, 4.2):
        ax = Vector((0, .45, -1)).normalized(); u = Vector((1, 0, 0)); w = ax.cross(u); put('inside', 'black', tube([(.50, 1.60, 2.20), tuple(Vector((.50, 1.60, 2.20)) + u * .23 * math.cos(a) + w * .23 * math.sin(a))], .018, 8))
    # light bar on the roof: rail on two feet, two amber lenses, a speaker grille between them
    Z = 1.34; top = surf('y', .55, Z, 1.6, 3.2)
    for x in (-.56, .56): put('bar', 'black', box(x - .06, x + .06, top - .06, top + .07, Z - .11, Z + .11, .02))
    put('bar', 'dark', box(-.84, .84, top + .055, top + .10, Z - .17, Z + .17, .015))
    for s in (1, -1): put('bar', 'amber', box(min(s * .20, s * .82), max(s * .20, s * .82), top + .09, top + .27, Z - .155, Z + .155, .07, 4))
    put('bar', 'silver', box(-.215, .215, top + .09, top + .25, Z - .14, Z + .14, .03))
    for k in range(5):
        for z in (Z - .147, Z + .147): put('bar', 'dark', box(-.17, .17, top + .115 + k * .026, top + .128 + k * .026, z - .006, z + .006))
def wheel(x, z, s, w, face=True):
    """tyre with two grooves, steel rim with five openings"""
    M = between((x - s * w / 2, .48, z), (x + s * w / 2, .48, z))[0]; W = w
    pr = [(.005, .31), (0, .42), (.02, .462), (.05, .48), (W * .28, .482), (W * .30, .466), (W * .34, .466), (W * .36, .482), (W * .64, .482), (W * .66, .466), (W * .70, .466), (W * .72, .482), (W - .05, .48), (W - .02, .462), (W, .42), (W - .005, .31), (W - .03, .295), (.03, .295)]
    put('wheel', 'rubber', lathe(pr, 72, M))
    put('wheel', 'silver', lathe([(.02, .296), (W - .03, .296), (W - .012, .318), (W - .030, .325), (W - .045, .300), (.035, .275), (.02, .275)], 64, M))
    if not face: put('wheel', 'dark', lathe([(W * .4, 0), (W * .4, .29), (W * .5, .29), (W * .5, 0)], 48, M)); return
    d = lathe([(W - .11, 0), (W - .11, .298), (W - .075, .298), (W - .035, .19), (W - .035, .11), (W - .015, .09), (W - .015, 0)], 64, M)
    for k in range(5):
        a = 2 * PI * (k + .5) / 5; p = M @ Vector((.21 * math.cos(a), 0, .21 * math.sin(a))); q = M @ Vector((.21 * math.cos(a), W + .1, .21 * math.sin(a))); boo(d, cyl(tuple(p), tuple(q), .056, n=24))
    put('wheel', 'silver', d, .006, 2)
    put('wheel', 'chrome', lathe([(W - .03, 0), (W - .03, .10), (W + .01, .09), (W + .035, .055), (W + .042, 0)], 40, M), .004)
    for k in range(5):
        a = 2 * PI * k / 5; put('wheel', 'dark', cyl(tuple(M @ Vector((.135 * math.cos(a), W - .05, .135 * math.sin(a)))), tuple(M @ Vector((.135 * math.cos(a), W - .012, .135 * math.sin(a)))), .022, n=12))
def chassis():
    for s in (1, -1): put('frame', 'frame', box(min(s * .34, s * .46), max(s * .34, s * .46), .55, .76, -2.96, 2.55, .015))
    for z in (-2.8, -2.2, -1.1, -.3, .4, 1.3, 2.45): put('frame', 'frame', box(-.36, .36, .58, .70, z - .06, z + .06, .01))
    for z in (FAZ, RAZ):
        put('frame', 'dark', cyl((-.96, .48, z), (.96, .48, z), .07)); put('frame', 'dark', lathe([(-.16, 0), (-.16, .08), (-.06, .17), (.06, .17), (.16, .08), (.16, 0)], 32, between((0, .48, z), (1, .48, z))[0]))
        for s in (1, -1): put('frame', 'frame', box(min(s * .36, s * .46), max(s * .36, s * .46), .47, .57, z - .30, z + .30, .012))
    for s in (1, -1):
        wheel(s * .90, FAZ, s, .28); wheel(s * .93, RAZ, s, .21); wheel(s * .70, RAZ, s, .21, False)
    put('tank', 'dark', box(.46, .96, .42, .80, -.62, .06, .09, 4)); put('tank', 'chrome', cyl((.96, .66, -.28), (1.0, .66, -.28), .05))
    for z in (-.52, -.04): put('tank', 'frame', box(.44, .975, .40, .815, z - .02, z + .02, .005))
    put('tank', 'frame', box(-.96, -.46, .46, .80, -.62, .06, .04))
    for y in (.56, .66): put('tank', 'dark', box(-.975, -.955, y, y + .03, -.54, -.02))
    put('tank', 'silver', tube([(-.30, .52, 1.4), (-.30, .46, -.6), (-.56, .50, -2.3), (-.62, .50, -3.0)], .055, 14, 6))
    for s in (1, -1):
        put('flap', 'black', box(min(s * .66, s * 1.03), max(s * .66, s * 1.03), .24, .80, RAZ - .66, RAZ - .63, .008)); put('flap', 'black', box(min(s * .44, s * .70), max(s * .44, s * .70), .76, .80, RAZ - .66, RAZ - .63))
def bed():
    side = rpoly([(-3.0, .80), (.0, .80), (.0, 1.47), (-2.92, 1.47), (-3.0, 1.38)], .06)
    for s, n in ((1, 'R'), (-1, 'L')):
        def X(a, b): return (min(s * a, s * b), max(s * a, s * b))
        p = prism(side, s * .96, s * 1.055, 'x'); boo(p, archcyl(RAZ, .60, .5, 1.4, s))
        low = boo(copy(p), box(-2, 2, 0, 1.10, -4, 1), 'INTERSECT'); put('side' + n, 'teal', low, .016, 2)
        boo(p, box(-2, 2, 0, 1.10, -4, 1)); put('side' + n, 'white', p, .016, 2)
        for y0, y1 in ((1.335, 1.375), (1.393, 1.405)): put('side' + n, 'teal', box(*X(1.045, 1.062), y0, y1, -2.90, -.04))
        put('side' + n, 'silver', box(*X(.95, 1.072), 1.462, 1.50, -2.93, -.02, .012))
        # chrome edge round the wheel arch, locker door with latch, marker lamps, reflective tags
        put('side' + n, 'chrome', tube([(s * 1.055, .48 + .615 * math.cos(a), RAZ + .615 * math.sin(a)) for a in np.linspace(-1.0, 1.0, 40)], .024, 12))
        door = rpoly([(-.90, .86), (-.14, .86), (-.14, 1.29), (-.90, 1.29)], .05)
        f = frame2x(grow(door, .012), door, s * 1.045, s * 1.060); put('side' + n, 'dark', f)
        put('side' + n, 'chrome', box(*X(1.045, 1.075), 1.04, 1.15, -.36, -.22, .012)); put('side' + n, 'black', box(*X(1.06, 1.084), 1.075, 1.115, -.31, -.27, .006))
        put('side' + n, 'amber', box(*X(1.04, 1.07), 1.16, 1.22, -2.62, -2.48, .012)); put('side' + n, 'yellow', box(*X(1.05, 1.060), .90, 1.02, -2.90, -2.78))
        w = lathe([(.0, .0), (.0, .66), (.44, .66), (.44, .606), (.03, .606), (.03, .0)], 72, between((s * .53, .48, RAZ), (s, .48, RAZ))[0]); boo(w, box(-2, 2, -1, .74, -4, 1)); put('side' + n, 'black', w)
        # side lockers on top, with lid seam and latches
        put('locker' + n, 'white', box(*X(.56, 1.04), 1.44, 1.80, -.98, -.08, .045, 3))
        put('locker' + n, 'dark', box(*X(.555, 1.045), 1.715, 1.727, -.985, -.075, .02))
        for z in (-.78, -.30): put('locker' + n, 'chrome', box(*X(1.02, 1.062), 1.66, 1.74, z - .04, z + .04, .012))
    put('bed', 'white', box(-.97, .97, .80, 1.47, -.06, .0, .012))
    put('bed', 'silver', box(-.97, .97, 1.30, 1.37, -2.96, -.04, .006))
    for k in range(17):                    # raised treads on the deck
        for x in (-.70, -.42, -.14, .14, .42, .70):
            z = -2.80 + k * .16; M = Matrix.Translation((x, 1.372, z)) @ Matrix.Rotation(.6 if (k + round(x / .28)) % 2 else -.6, 4, 'Y'); put('bed', 'silver', box(-.07, .07, -.004, .010, -.012, .012, M=M), smooth=0)
    put('bed', 'white', box(-1.04, 1.04, .80, .96, -3.08, -2.95, .03)); put('bed', 'teal', box(-.97, .97, .94, 1.31, -2.975, -2.945, .006))
    for s in (1, -1):
        for a, b, m in ((.66, .84, 'red'), (.85, .97, 'amber')): put('tail', m, box(min(s * a, s * b), max(s * a, s * b), .835, .925, -3.096, -3.06, .012))
        put('tail', 'black', box(min(s * .63, s * 1.0), max(s * .63, s * 1.0), .82, .94, -3.082, -3.05, .006))
def frame2x(P, Q, a, b):
    bm = bmesh.new(); n = len(P); R = [[bm.verts.new(G(t, p[1], p[0])) for p in L] for L, t in ((P, a), (P, b), (Q, b), (Q, a))]
    for A, B in zip(R, R[1:] + R[:1]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    return link(fixn(bm), 'frame2x')
P0, P1 = Vector((0, 1.86, .22)), Vector((0, 2.62, -2.74))
def onboom(t, h=0):
    d = (P1 - P0).normalized(); up = Vector((0, 1, 0)); up = (up - d * up.dot(d)).normalized(); return P0 + (P1 - P0) * t + up * h
def pin(p, w, r=.05): put('crane', 'chrome', cyl((-w, p[1], p[2]), (w, p[1], p[2]), r, c=.012))
def crane():
    # post behind the cab: two uprights, braces, the pivot of the boom
    for x in (-.24, .24): put('crane', 'white', box(x - .06, x + .06, .70, 2.04, .24, .40, .015)); put('crane', 'white', box(x - .05, x + .05, 1.76, 2.00, .12, .28, .012))
    for y in (.86, 1.40, 1.66): put('crane', 'white', box(-.20, .20, y - .04, y + .04, .28, .36, .008))
    put('crane', 'white', beam((-.20, .90, .32), (.20, 1.38, .32), .05, .05)); pin(P0, .32, .055)
    # the boom: outer box, a collar, the inner box run out of it, the head with its pulley
    put('boom', 'white', beam(P0 + (P0 - P1).normalized() * .10, onboom(.66), .22, .27, .022))
    put('boom', 'white', beam(onboom(.62), onboom(.70), .26, .31, .014))
    put('boom', 'white', beam(onboom(.68), onboom(.975), .16, .20, .014))
    put('boom', 'silver', beam(onboom(.45, .142), onboom(.60, .142), .12, .018))
    for x in (-.105, .105): put('boom', 'white', hullo([tuple(onboom(t, h) + Vector((x + q, 0, 0))) for t, h in ((.93, .09), (1.0, .11), (1.045, -.01), (1.0, -.14), (.94, -.09)) for q in (-.018, .018)]))
    c = onboom(1.0, -.02); put('boom', 'dark', lathe([(-.045, 0), (-.045, .125), (-.022, .13), (0, .10), (.022, .13), (.045, .125), (.045, 0)], 48, between((c[0], c[1], c[2]), (c[0] + 1, c[1], c[2]))[0])); pin(c, .15, .035)
    for s in (1, -1):
        p = onboom(.80, 0); put('boom', 'yellow', box(min(s * .078, s * .085), max(s * .078, s * .085), p[1] - .05, p[1] + .05, p[2] - .06, p[2] + .06))
    # the ram under the boom
    A = Vector((0, 1.46, -.56)); B = onboom(.44, -.21); d = (B - A)
    for x in (-.10, .10): put('crane', 'white', hullo([(x + q, y, z) for q in (-.022, .022) for y, z in ((1.33, -.76), (1.33, -.36), (A[1] + .07, A[2] - .05), (A[1] + .07, A[2] + .06))]))
    put('crane', 'white', cyl(tuple(A), tuple(A + d * .62), .088, c=.015)); put('crane', 'dark', cyl(tuple(A + d * .60), tuple(A + d * .67), .098, c=.012)); put('crane', 'chrome', cyl(tuple(A + d * .64), tuple(B), .052))
    pin(A, .15, .045); pin(B, .13, .045)
    for x in (-.075, .075): put('boom', 'white', hullo([tuple(v + Vector((x + q, 0, 0))) for q in (-.018, .018) for v in (onboom(.39, -.11), onboom(.50, -.11), B + Vector((0, -.055, 0)), B + Vector((0, .02, -.06)), B + Vector((0, .02, .06)))]))
    for s in (1, -1): put('crane', 'black', tube([(s * .09, 1.44, -.40), (s * .17, 1.60, -.62), (s * .13, 1.66, -.90), tuple(A + d * .55 + Vector((s * .085, 0, 0)))], .016, 8, 8))
    # rest for the boom: two A-shaped legs from the deck to a saddle under it
    z = -1.78; t = (z - P0[2]) / (P1[2] - P0[2]); top = onboom(t, -.14)[1] - .04
    for s in (1, -1):
        for dz in (-.36, .36): put('rest', 'white', beam((s * .50, 1.36, z + dz), (s * .14, top, z + dz * .18), .085, .085, .012)); put('rest', 'silver', box(s * .50 - .08, s * .50 + .08, 1.365, 1.385, z + dz - .08, z + dz + .08))
        put('rest', 'white', beam((s * .36, 1.72, z - .22), (s * .36, 1.72, z + .22), .05, .05))
    put('rest', 'white', box(-.19, .19, top - .05, top + .05, z - .14, z + .14, .015)); put('rest', 'black', box(-.15, .15, top + .045, top + .085, z - .12, z + .12, .012))
    # winch: drum with wound cable between the lockers, in two cheek plates, driven from one side
    W = (0, 1.62, -.12)
    put('winch', 'silver', cyl((-.34, W[1], W[2]), (.34, W[1], W[2]), .115)); 
    for k in range(20): put('winch', 'cable', ring((-.19 + k * .02, W[1], W[2]), .128, .0105, (1, 0, 0), 36, 6))
    for s in (1, -1):
        put('winch', 'dark', cyl((s * .205, W[1], W[2]), (s * .235, W[1], W[2]), .19, c=.008))
        put('winch', 'white', prism(rpoly([(W[2] - .20, 1.34), (W[2] + .20, 1.34), (W[2] + .10, 1.72), (W[2] - .10, 1.72)], .05), s * .30, s * .345, 'x'), .006)
    put('winch', 'dark', box(.34, .50, 1.50, 1.74, -.24, .0, .03)); put('winch', 'chrome', cyl((-.40, W[1], W[2]), (-.345, W[1], W[2]), .06, c=.012))
    # cable: off the drum, over a guide roller, along the boom, over the head pulley, down to the block
    g = onboom(.10, .185); put('winch', 'chrome', cyl((-.08, g[1], g[2]), (.08, g[1], g[2]), .045, c=.008))
    for x in (-.09, .09): put('winch', 'white', hullo([tuple(v + Vector((x + q, 0, 0))) for q in (-.012, .012) for v in (onboom(.05, .12), onboom(.16, .12), onboom(.10, .215))]))
    put('cableb', 'cable', tube([(0, W[1] + .13, W[2]), tuple(onboom(.10, .242)), tuple(onboom(.93, .165)), tuple(c + Vector((0, .125, .02)))], .016, 10))
    Hk = Vector((0, 1.90, c[2] - .14))
    put('cableb', 'cable', tube([tuple(c + Vector((0, .125, .02))), tuple(c + Vector((0, .09, -.09))), tuple(c + Vector((0, 0, -.128))), tuple(Hk + Vector((0, .065, 0)))], .016, 10, 6))
    # hook block with pulley and hook
    for x in (-.055, .055): put('hook', 'yellow', prism(rpoly([(Hk[2] - .09, Hk[1] - .02), (Hk[2], Hk[1] - .13), (Hk[2] + .09, Hk[1] - .02), (Hk[2] + .06, Hk[1] + .12), (Hk[2] - .06, Hk[1] + .12)], .04), x - .016, x + .016, 'x'), .006)
    put('hook', 'dark', cyl((-.04, Hk[1], Hk[2]), (.04, Hk[1], Hk[2]), .075, c=.008)); pin(Hk, .09, .028)
    put('hook', 'chrome', cyl((0, Hk[1] - .11, Hk[2]), (0, Hk[1] - .19, Hk[2]), .026))
    put('hook', 'dark', tube([(0, Hk[1] - .18, Hk[2]), (0, Hk[1] - .27, Hk[2] + .045), (0, Hk[1] - .34, Hk[2] + .01), (0, Hk[1] - .32, Hk[2] - .065), (0, Hk[1] - .25, Hk[2] - .06)], .024, 12, 8))
    # chain from the hook down to the tail
    a = Vector((0, Hk[1] - .32, Hk[2] - .01)); b = Vector((0, .99, -3.10)); mid = (a + b) / 2 + Vector((0, -.07, -.05)); n = 0; L = []
    for k in range(101): u = k / 100; L.append(a * (1 - u) ** 2 + mid * 2 * u * (1 - u) + b * u * u)
    tot = sum((q - p).length for p, q in zip(L, L[1:])); step = .072; acc = 0; i = 0
    for p, q in zip(L, L[1:]):
        acc += (q - p).length
        if acc >= i * step:
            d = (q - p).normalized(); side = Vector((1, 0, 0)); ax = side if i % 2 else d.cross(side).normalized()
            u_ = d; w = ax.cross(u_); put('chain', 'silver', tube_closed([q + u_ * math.cos(2 * PI * k / 20) * .052 + w * math.sin(2 * PI * k / 20) * .030 for k in range(20)], ax, .0125, 8)); i += 1
    put('chain', 'dark', ring((0, .985, -3.09), .045, .016, (1, 0, 0), 20, 8)); put('chain', 'dark', box(-.05, .05, .90, .97, -3.11, -3.06, .01))
    # work lamp and beacons on a pole above the post
    put('pole', 'white', cyl((-.16, 1.98, .34), (-.16, 2.86, .34), .045, c=.008)); put('pole', 'white', box(-.20, .24, 1.96, 2.04, .28, .40, .01))
    put('pole', 'black', box(-.36, .06, 2.42, 2.64, .10, .30, .035)); 
    for x in (-.25, -.06): put('pole', 'silver', cyl((x, 2.53, .11), (x, 2.53, .085), .075, c=.008)); put('pole', 'lens', cyl((x, 2.53, .09), (x, 2.53, .075), .058, r2=.035))
    put('pole', 'white', box(-.62, .30, 2.82, 2.87, .28, .40, .01))
    for x in (-.52, -.34, .02, .20): put('pole', 'black', cyl((x, 2.865, .34), (x, 2.90, .34), .062, c=.006)); put('pole', 'amber', lathe([(0, 0), (0, .058), (.075, .052), (.105, .03), (.112, 0)], 32, between((x, 2.895, .34), (x, 3.9, .34))[0]))
def legs():
    # stabilisers behind the cab and at the tail, and the rear lift arm
    put('outr', 'white', box(-1.02, 1.02, .60, .76, .08, .26, .015))
    for s in (1, -1):
        def X(a, b): return (min(s * a, s * b), max(s * a, s * b))
        put('outr', 'white', box(*X(.99, 1.15), .46, 1.62, .08, .24, .018)); put('outr', 'dark', box(*X(.985, 1.155), 1.60, 1.66, .075, .245, .012))
        put('outr', 'chrome', cyl((s * 1.07, .37, .16), (s * 1.07, .50, .16), .045)); put('outr', 'dark', lathe([(0, 0), (0, .12), (.025, .12), (.05, .06), (.05, 0)], 32, between((s * 1.07, .345, .16), (s * 1.07, 1.2, .16))[0]), .004)
        put('outr', 'yellow', box(*X(1.149, 1.156), 1.18, 1.36, .10, .22))
        put('outr', 'black', tube([(s * 1.0, 1.30, .24), (s * .86, 1.02, .38), (s * .70, .86, .26), (s * .44, .84, .20)], .018, 8, 8))
        put('tail', 'white', box(*X(.76, .90), .36, .84, -3.04, -2.92, .014)); put('tail', 'chrome', cyl((s * .83, .31, -2.98), (s * .83, .38, -2.98), .035)); put('tail', 'dark', cyl((s * .83, .295, -2.98), (s * .83, .33, -2.98), .09, c=.006))
    put('lift', 'dark', box(-.09, .09, .50, .64, -3.42, -2.70, .012)); put('lift', 'frame', box(-.30, .30, .46, .68, -2.82, -2.66, .012))
    put('lift', 'yellow', box(-.72, .72, .50, .63, -3.52, -3.40, .015)); pin((0, .57, -3.38), .14, .04)
    for s in (1, -1):
        put('lift', 'dark', box(min(s * .66, s * .80), max(s * .66, s * .80), .49, .64, -3.64, -3.40, .012)); put('lift', 'dark', box(min(s * .68, s * .78), max(s * .68, s * .78), .62, .76, -3.64, -3.585, .01))
import time
for f_ in (cab, fit, chassis, bed, crane, legs): t_ = time.time(); f_(); print(f_.__name__, round(time.time() - t_, 1), flush=True)
for k, o in list(ISO.items()):
    if k not in ('P', 'n'): drop(o)
MATS = dict(white=((.80, .815, .83), 0, .26, 1), teal=((.0, .235, .29), 0, .28, 1), black=((.012, .012, .014), 0, .42, 0), rubber=((.016, .016, .017), 0, .82, 0), chrome=((.78, .80, .82), 1, .12, 0),
    silver=((.46, .48, .50), 1, .34, 0), dark=((.05, .055, .065), .6, .45, 0), frame=((.022, .024, .03), .5, .5, 0), glass=((.035, .055, .068), 0, .03, 1), lens=((.55, .62, .70), 1, .04, 1), led=((.90, .95, 1.0), 0, .2, 0),
    amber=((.95, .33, .0), 0, .16, 1), red=((.45, .006, .006), 0, .14, 1), yellow=((.88, .55, .005), 0, .36, 0), inner=((.028, .03, .035), 0, .7, 0), seat=((.085, .095, .115), 0, .75, 0), cable=((.11, .115, .125), .9, .42, 0))
def mat(n):
    col, met, rough, coat = MATS[n]; m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = (*col, 1); I['Metallic'].default_value = met; I['Roughness'].default_value = rough
    if coat: I['Coat Weight'].default_value = .7; I['Coat Roughness'].default_value = .04
    if n == 'glass': I['Transmission Weight'].default_value = 1; I['Base Color'].default_value = (.60, .72, .74, 1); I['IOR'].default_value = 1.18; I['Coat Weight'].default_value = 1; I['Coat Roughness'].default_value = 0
    if n in ('amber', 'red'): I['Emission Color'].default_value = (*col, 1); I['Emission Strength'].default_value = .10; I['Transmission Weight'].default_value = .35
    if n == 'led': I['Emission Color'].default_value = (.85, .93, 1, 1); I['Emission Strength'].default_value = 3
    return m
MT = {n: mat(n) for n in MATS}
for (g, m), L in PARTS.items():
    for i, o in enumerate(L): o.name = '%s_%s_%03d' % (g, m, i); o.data.materials.clear(); o.data.materials.append(MT[m])
print('objects', sum(len(L) for L in PARTS.values()), 'tris', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for L in PARTS.values() for o in L))
