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
SIDE = psdf(rpoly([(.62, .52), (2.80, .52), (2.80, 1.69, .10), (2.02, 2.46, .22), (1.55, 2.60, .5), (.78, 2.58, .16), (.62, 2.40)], .1, 7))
PLAN = psdf(rpoly([(-1.03, .55, .08), (1.03, .55, .08), (1.04, 2.50, .5), (.86, 2.98, .3), (.40, 3.08, .9), (-.40, 3.08, .9), (-.86, 2.98, .3), (-1.04, 2.50, .5)], .2, 7))
FRONT = psdf(rpoly([(-1.0, .42, .1), (1.0, .42, .1), (1.045, 1.10, .5), (1.04, 1.58, .3), (.93, 2.40, .2), (.72, 2.62, .4), (-.72, 2.62, .4), (-.93, 2.40, .2), (-1.04, 1.58, .3), (-1.045, 1.10, .5)], .15, 7))
def cabf(x, y, z): return smax(smax(SIDE(z, y), PLAN(x, z), .10), FRONT(x, y), .12)
# ---- the bonnet and wings, a long square-shouldered nose like that of an American medium-duty truck: bonnet, its raised middle, wings, run into one another
def smin(a, b, k): return -smax(-a, -b, k)
def symp(P, r): return psdf(rpoly([(-q[0], *q[1:]) for q in P[::-1]] + list(P), r, 7))
N_BS = psdf(rpoly([(2.64, .62), (3.68, .62, .08), (3.74, .80, .10), (3.735, 1.50, .12), (3.64, 1.615, .14), (2.98, 1.670, .5), (2.64, 1.695)], .06, 7)); N_BP = symp([(.86, 2.60), (.80, 2.88, .5), (.70, 3.63, .15), (.62, 3.76, .12)], .1)
N_DS = psdf(rpoly([(2.60, 1.10), (3.48, 1.10), (3.65, 1.55, .12), (3.56, 1.655, .14), (2.98, 1.708, .5), (2.60, 1.730)], .06, 7)); N_DP = symp([(.50, 2.60), (.40, 3.53, .2), (.32, 3.67, .1)], .1)
N_WS = psdf(rpoly([(2.64, .62), (3.60, .62, .08), (3.68, .80, .10), (3.665, 1.37, .12), (3.54, 1.485, .16), (2.90, 1.555, .5), (2.64, 1.610)], .06, 7)); N_WP = symp([(1.045, 2.60), (1.085, 2.90, .9), (1.065, 3.40, .3), (.95, 3.70, .16)], .1)
N_WF = psdf(rpoly([(-1.04, .5), (1.04, .5), (1.085, 1.00, .5), (1.065, 1.41, .2), (.96, 1.86), (-.96, 1.86), (-1.065, 1.41, .2), (-1.085, 1.00, .5)], .05, 7))
def nosef(x, y, z):
    b = smax(N_BS(z, y), N_BP(x, z), .09); d = smax(N_DS(z, y), N_DP(x, z), .07); w = smax(smax(N_WS(z, y), N_WP(x, z), .10), N_WF(x, y), .08); return smin(smin(b, w, .06), d, .05)
NISO = {}
def NS(off):
    if 0 not in NISO:
        NISO[0] = iso(nosef, 0, (0, 1.12, 3.20), (1.08, .60, .58), 72); co = np.array([v.co for v in NISO[0].data.vertices]); P = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1); NISO['P'] = P; NISO['n'] = grad(nosef, P)[0]
    if off not in NISO:
        o = copy(NISO[0]); Q = NISO['P'] + NISO['n'] * off; o.data.vertices.foreach_set('co', np.stack([Q[:, 0], -Q[:, 2], Q[:, 1]], 1).ravel().astype(np.float32)); o.data.update(); NISO[off] = o
    return copy(NISO[off])
def nskin(a, b): return boo(NS(a), NS(b))
def nsurf(axis, p, q, lo, hi):
    for _ in range(40):
        m = (lo + hi) / 2; P = {'x': (m, p, q), 'z': (p, q, m), 'y': (p, m, q)}[axis]
        if nosef(*[np.array([v]) for v in P])[0] < 0: lo = m
        else: hi = m
    return lo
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
DOOR = rpoly([(1.17, .66), (2.30, .66, .05), (2.30, .93, .12), (2.56, 1.19, .12), (2.615, 1.56, .2), (2.02, 2.42, .12), (1.17, 2.42)], .09)
WDOOR = rpoly([(1.27, 1.62), (2.44, 1.62, .1), (1.97, 2.31, .1), (1.27, 2.31)], .1)
WQTR = rpoly([(.74, 1.68), (1.06, 1.68), (1.06, 2.30), (.80, 2.30, .16)], .08)
WIND = rpoly([(-.90, 1.765), (.90, 1.765), (.82, 2.38, .16), (-.82, 2.38, .16)], .12)
WBACK = rpoly([(-.72, 1.80), (.72, 1.80), (.70, 2.28), (-.70, 2.28)], .1)
def mx(P): return [(-a, b) for a, b in P][::-1]
def sidecut(P, s): return prism(P, .45 * s, 1.35 * s, 'x')
def frontcut(P): return prism(P, 1.55, 3.5, 'z')
def archcyl(z, r, a=.42, b=1.4, s=1): return cyl((a * s, .48, z), (b * s, .48, z), r, n=64)
FAZ, RAZ = 2.98, -1.75
def cab():
    shell = skin(0, -.055)
    for s in (1, -1):
        d = boo(boo(copy(shell), sidecut(DOOR, s), 'INTERSECT'), sidecut(grow(WDOOR, .035), s)); boo(d, box(-.815, .815, 0, 3, 0, 4)); boo(d, frontcut(grow(WIND, .042)))      # clear of the roof and of the windscreen's rubber
        puti('door' + ('R' if s > 0 else 'L'), 'white', d, cabf)
    body = copy(shell)
    for s in (1, -1):
        boo(body, prism(grow(DOOR, .011), .80 * s, 1.35 * s, 'x')); boo(body, sidecut(grow(WQTR, .03), s))
    boo(body, frontcut(grow(WIND, .035))); boo(body, prism(grow(WBACK, .03), 0, 1.0, 'z'))
    for s in (1, -1): boo(body, prism(rpoly([(FAZ - .598, .30), (FAZ, .30), (FAZ, 1.105), (FAZ - .398, 1.105, .16), (FAZ - .598, .908, .16)], .02), min(s * .49, s * 1.4), max(s * .49, s * 1.4), 'x'))      # room for the front wheels
    puti('cab', 'white', body, cabf); drop(shell)
    # panes: a black seal and tinted glass, set a little into the body
    def pane(P, cut, name):
        g = boo(skin(-.020, -.032), cut(P), 'INTERSECT'); puti(name, 'glass', g, cabf)
        r = skin(-.006, -.040); boo(r, cut(grow(P, .034)), 'INTERSECT'); boo(r, cut(P)); puti(name, 'black', r, cabf)
    pane(WIND, frontcut, 'wind'); pane(WBACK, lambda P: prism(P, 0, 1.0, 'z'), 'back')
    for s in (1, -1):
        pane(WDOOR, lambda P, s=s: sidecut(P, s), 'door' + ('R' if s > 0 else 'L')); pane(WQTR, lambda P, s=s: sidecut(P, s), 'cab')
    # lower edge of the cab
    for s in (1, -1): put('cab', 'dark', box(min(s * .90, s * 1.03), max(s * .90, s * 1.03), .49, .60, .66, FAZ - .615, .02))
def nose():
    """bonnet, wings, lamps, grille, bumper"""
    def zcut(P, a=3.48): return prism(P, a, 4.28, 'z')
    def sym(P): return [(-q[0], *q[1:]) for q in P][::-1] + list(P)
    ARCH = rpoly([(FAZ - .58, .30), (FAZ + .58, .30), (FAZ + .58, .90, .16), (FAZ + .39, 1.085, .16), (FAZ - .39, 1.085, .16), (FAZ - .58, .90, .16)], .02)
    GR = rpoly(sym([(.565, .985, .05), (.632, 1.510, .06)]), .05); LR = [(.735, 1.110), (1.30, 1.130), (1.30, 1.375), (.768, 1.375)]
    def LL(s, d): q = rpoly(grow(LR, d), .030 + max(-.012, min(.01, d)), 5); return q if s > 0 else mx(q)              # the headlamp's outline, d wider all round
    body = nskin(0, -.05); boo(body, box(-.74, .74, .3, .72, 2.4, 3.62)); boo(body, S(.009)); boo(body, box(-.71, .71, 1.42, 1.9, 2.4, 2.86, .02))
    for s in (1, -1):
        boo(body, prism(ARCH, min(s * .45, s * 1.4), max(s * .45, s * 1.4), 'x')); boo(body, zcut(LL(s, .010)))
        boo(body, prism([(s * .842, 2.80), (s * .853, 2.80), (s * .826, 2.98), (s * .7215, 3.54), (s * .7105, 3.54), (s * .815, 2.98)], 1.40, 1.9, 'y'))          # shut lines of the bonnet
    boo(body, zcut(GR)); boo(body, zcut(rpoly([(-.715, 1.565), (.715, 1.565), (.715, 1.574), (-.715, 1.574)], 0), 3.38))
    low = boo(copy(body), box(-2, 2, 0, .985, 2, 5), 'INTERSECT'); boo(body, box(-2, 2, 0, .985, 2, 5)); puti('front', 'white', body, nosef); puti('front', 'teal', low, nosef)
    put('front', 'black', box(-.702, .702, 1.56, 1.665, 2.72, 2.87, .006))                                                  # scuttle under the wipers
    for s in (1, -1):
        def X(a, b): return (min(s * a, s * b), max(s * a, s * b))
        # one flare round the whole arch, from the wing on to the cab, its outer side following their plan
        lip = prism(grow(ARCH, .072), *X(.93, 1.3), 'x'); boo(lip, prism(ARCH, *X(.8, 1.5), 'x')); boo(lip, box(-2, 2, 0, .60, 2, 5)); boo(lip, box(-2, 2, 0, .91, 3.535, 5)); boo(lip, box(-1.005, 1.005, 1.02, 1.3, 3.38, 3.8))
        boo(lip, prism([(s * x, z) for x, z in rpoly([(.80, 2.2, 0), (1.070, 2.2, 0), (1.084, 2.50, .5), (1.122, 2.90, .9), (1.108, 3.36, .5), (1.030, 3.66, .3), (1.00, 3.8, 0), (.80, 3.8, 0)], 0, 9)], .3, 1.5, 'y'), 'INTERSECT'); put('front', 'dark', lip, .010, 2)
        w = prism(grow(ARCH, .014), *X(.50, 1.062), 'x'); boo(w, prism(grow(ARCH, -.006), *X(.525, 1.4), 'x')); boo(w, box(-2, 2, 0, .50, 2, 5)); boo(w, box(-2, 2, 0, .60, 2.9, 5)); boo(w, box(-2, 2, 0, .91, 3.535, 5)); boo(w, box(*X(1.034, 1.3), .4, 1.3, 2.2, 2.70)); put('well', 'black', w)
        for k in range(5): z = 2.955 + k * .052; q = nskin(.003, -.012); boo(q, prism(rpoly([(s * .20, z), (s * .37, z), (s * .37, z + .026), (s * .20, z + .026)], .010), 1.55, 1.95, 'y'), 'INTERSECT'); puti('front', 'black', q, nosef)
        x = nsurf('x', 1.335, 2.80, .5, 1.4) * s; put('front', 'amber', box(min(x - .02 * s, x + .016 * s), max(x - .02 * s, x + .016 * s), 1.312, 1.358, 2.73, 2.88, .014))
        # headlamp: bright rim, dark bowl, two square lights, a light strip, the flasher carried round the corner
        g = nskin(-.070, -.086); boo(g, zcut(LL(s, .03), 3.43), 'INTERSECT'); puti('lamp', 'dark', g, nosef)
        q = nskin(.008, -.076); boo(q, zcut(LL(s, .010), 3.475), 'INTERSECT'); boo(q, zcut(LL(s, -.016), 3.495)); puti('lamp', 'chrome', q, nosef)
        q = nskin(-.010, -.050); boo(q, zcut(LL(s, -.013), 3.493), 'INTERSECT'); a_ = copy(q); boo(q, box(*X(.5, .955), 1.0, 1.157, 3, 5), 'INTERSECT'); puti('lamp', 'led', q, nosef)
        boo(a_, box(*X(.970, 1.5), 1.0, 1.5, 3, 5), 'INTERSECT'); puti('lamp', 'amber', a_, nosef)
        for x, r_ in ((.812, .049), (.911, .043)):                                                                    # round projector in a square bright frame
            y = 1.264; z = min(nsurf('z', s * (x + .04), y, 2.68, 4.28), nsurf('z', s * x, y, 2.68, 4.28)) - .074; e = r_ + .006; M = between((s * x, y, z), (s * x, y, z + 1))[0]
            f = box(s * x - e, s * x + e, y - .074, y + .074, z - .015, z + .040, .012); boo(f, box(s * x - e + .008, s * x + e - .008, y - .066, y + .066, z + .006, z + .2, .008)); put('lamp', 'silver', f)
            put('lamp', 'chrome', lathe([(0, 0), (0, r_ - .004), (.034, r_ - .004), (.034, r_ - .012), (.004, r_ - .020), (.004, 0)], 32, M)); put('lamp', 'lens', lathe([(0, 0), (0, r_ - .018), (.012, r_ - .018), (.024, r_ - .026), (.030, 0)], 32, M))
    # grille: one broad bright frame, a bright bar across the middle, dark upright blades behind
    puti('grille', 'black', boo(nskin(-.056, -.070), zcut(grow(GR, .02)), 'INTERSECT'), nosef)
    q = nskin(.030, -.045); boo(q, zcut(grow(GR, .030)), 'INTERSECT'); boo(q, zcut(grow(GR, -.034))); puti('grille', 'chrome', q, nosef)
    q = nskin(.018, -.048); boo(q, zcut([(-.60, 1.215), (.60, 1.215), (.60, 1.280), (-.60, 1.280)]), 'INTERSECT'); boo(q, zcut(grow(GR, -.030)), 'INTERSECT'); puti('grille', 'chrome', q, nosef)
    for y in (1.105, 1.395): q = nskin(-.010, -.052); boo(q, zcut([(-.60, y - .011), (.60, y - .011), (.60, y + .011), (-.60, y + .011)]), 'INTERSECT'); boo(q, zcut(grow(GR, -.030)), 'INTERSECT'); puti('grille', 'silver', q, nosef)
    for k in range(17): x = -.56 + k * .07; q = nskin(-.024, -.060); boo(q, zcut([(x - .008, .9), (x + .008, .9), (x + .008, 1.6), (x - .008, 1.6)]), 'INTERSECT'); boo(q, zcut(grow(GR, -.028)), 'INTERSECT'); puti('grille', 'dark', q, nosef)
    # bumper: one thick bright beam with swept ends, air slot, fog lamps, rubber pushing pads, towing hooks
    OUT_ = [(-1.115, 3.55), (-1.115, 3.70), (-.90, 3.905), (.90, 3.905), (1.115, 3.70), (1.115, 3.55), (1.035, 3.55), (1.025, 3.64), (.86, 3.705), (-.86, 3.705), (-1.025, 3.64), (-1.035, 3.55)]
    b = bevel(prism(OUT_, .52, .895, 'y'), .030, 4, 30); boo(b, prism(rpoly([(-.36, .615), (.36, .615), (.39, .765), (-.39, .765)], .03), 3.78, 4.28, 'z')); boo(b, box(-2, 2, .815, .825, 3.895, 4.28))
    for s in (1, -1): boo(b, prism(rpoly([(s * .60, .625), (s * .82, .625), (s * .82, .755), (s * .60, .755)], .025), 3.81, 4.28, 'z'))
    put('bumper', 'chrome', b, .004, 2); put('bumper', 'black', box(-.40, .40, .60, .78, 3.765, 3.795))
    for y in (.655, .690, .725): put('bumper', 'dark', box(-.375, .375, y - .006, y + .006, 3.79, 3.87))
    put('bumper', 'teal', prism([(-1.06, 3.56), (-1.06, 3.68), (-.88, 3.85), (.88, 3.85), (1.06, 3.68), (1.06, 3.56), (.80, 3.68), (-.80, 3.68)], .445, .525, 'y'), .012, 2)
    for s in (1, -1):
        def X(a, b): return (min(s * a, s * b), max(s * a, s * b))
        put('bumper', 'dark', box(*X(.602, .818), .627, .753, 3.80, 3.830)); put('bumper', 'lens', box(*X(.628, .792), .645, .735, 3.82, 3.876, .015)); put('bumper', 'silver', boo(box(*X(.604, .816), .629, .751, 3.81, 3.892, .010), box(*X(.626, .794), .643, .737, 3.68, 4.18)))
        put('bumper', 'rubber', box(*X(.435, .555), .475, .945, 3.87, 3.980, .028, 4)); put('bumper', 'dark', tube([(s * .24, .50, 3.78), (s * .24, .47, 3.92), (s * .24, .475, 3.965), (s * .19, .475, 3.980), (s * .14, .475, 3.965), (s * .14, .47, 3.92), (s * .14, .50, 3.78)], .016, 10, 5))
        # step under the door on two brackets
        put('step', 'dark', box(*X(.80, 1.075), .335, .385, 1.24, 2.30, .012)); put('step', 'silver', box(*X(.86, 1.055), .383, .392, 1.30, 2.24, .003))
        for z in (1.38, 2.14): put('step', 'dark', box(*X(.80, .86), .34, .56, z - .03, z + .03, .006))
    # five marker lamps along the front of the roof
    for x in (-.62, -.17, 0, .17, .62): y = surf('y', x, 1.80, 1.6, 3.2); put('cab', 'black', box(x - .062, x + .062, y - .03, y + .012, 1.755, 1.845, .006)); put('cab', 'amber', box(x - .052, x + .052, y - .01, y + .040, 1.765, 1.835, .014))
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
    # wipers
    for x0, x1 in ((.62, .02), (-.10, -.70)):
        P = [(x0 + (x1 - x0) * k / 10, 1.79 + .15 * k / 10, 0) for k in range(11)]
        put('wind', 'black', tube([(x, y, surf('z', x, y, 1.6, 3.4) + .016) for x, y, _ in P], .012, 8))
        put('wind', 'black', tube([(x0 - .03, 1.655, surf('z', x0 - .03, 1.73, 1.6, 3.4) + .045), (x0 - .03, 1.745, surf('z', x0 - .03, 1.745, 1.6, 3.4) + .032), ((x0 + x1) / 2, 1.865, surf('z', (x0 + x1) / 2, 1.865, 1.6, 3.4) + .02)], .014, 8))
    # inside: floor, seats, dashboard, wheel
    put('inside', 'inner', box(-.915, .915, .98, 1.06, .68, 2.355)); put('inside', 'inner', box(-.935, .935, .56, 1.0, .695, 1.30))
    for x in (-.50, .50):
        put('inside', 'seat', box(x - .30, x + .30, 1.04, 1.34, .96, 1.56, .08))
        M = Matrix.Translation((x, 1.28, 1.02)) @ Matrix.Rotation(-.18, 4, 'X'); put('inside', 'seat', box(-.29, .29, 0, .68, -.10, .09, .08, M=M)); put('inside', 'seat', box(-.14, .14, .74, .94, -.10, .02, .05, M=M)); put('inside', 'dark', box(-.06, .06, .64, .78, -.07, -.01, M=M))
    put('inside', 'dark', box(-.925, .925, 1.125, 1.60, 2.30, 2.62, .10)); put('inside', 'dark', box(-.12, .12, 1.04, 1.20, 2.10, 2.40, .02))      # its foot on the floor
    put('inside', 'black', ring((.50, 1.60, 2.20), .23, .028, (0, .45, -1))); put('inside', 'black', tube([(.50, 1.34, 2.45), (.50, 1.60, 2.20)], .04, 10))
    for a in (0, 2.1, 4.2):
        ax = Vector((0, .45, -1)).normalized(); u = Vector((1, 0, 0)); w = ax.cross(u); put('inside', 'black', tube([(.50, 1.60, 2.20), tuple(Vector((.50, 1.60, 2.20)) + u * .23 * math.cos(a) + w * .23 * math.sin(a))], .018, 8))
    # light bar on the roof: rail on two feet, two amber lenses, a speaker grille between them
    Z = 1.34; top = surf('y', .55, Z, 1.6, 3.2)
    for x in (-.56, .56): put('bar', 'black', box(x - .06, x + .06, top - .06, top + .07, Z - .11, Z + .11, .02))
    put('bar', 'dark', box(-.84, .84, top + .055, top + .10, Z - .17, Z + .17, .015))
    put('bar', 'silver', box(-.845, .845, top + .085, top + .105, Z - .165, Z + .165, .006))
    for s in (1, -1):
        for a, b, h in ((.222, .432, .272), (.444, .644, .270)): put('bar', 'amber', box(min(s * a, s * b), max(s * a, s * b), top + .10, top + h, Z - .155, Z + .155, .035, 4))
        put('bar', 'amber', hullo([(s * x, top + y, Z + z) for x, y, w in ((.656, .10, .155), (.838, .10, .150), (.656, .262, .115), (.780, .250, .100), (.656, .225, .150), (.822, .195, .140)) for z in (-w, w)]), .014, 3)
        for x in (.438, .650): put('bar', 'dark', box(s * x - .008, s * x + .008, top + .10, top + .255, Z - .148, Z + .148, .03))
        put('bar', 'amber', box(min(s * .30, s * .44), max(s * .30, s * .44), top - .02, top + .058, Z + .10, Z + .16, .015)); put('bar', 'black', box(min(s * .28, s * .46), max(s * .28, s * .46), top - .05, top + .058, Z + .02, Z + .105, .008))
    put('bar', 'silver', box(-.215, .215, top + .09, top + .25, Z - .14, Z + .14, .03))
    for k in range(5):
        for z in (Z - .147, Z + .147): put('bar', 'dark', box(-.17, .17, top + .115 + k * .026, top + .128 + k * .026, z - .006, z + .006))
def wheel(x, z, s, w, face=True):
    """tyre with two grooves, steel rim with five openings"""
    M = between((x - s * w / 2, .48, z), (x + s * w / 2, .48, z))[0]; W = w
    pr = [(.005, .31), (0, .42), (.02, .462), (.05, .48), (W * .28, .482), (W * .30, .466), (W * .34, .466), (W * .36, .482), (W * .64, .482), (W * .66, .466), (W * .70, .466), (W * .72, .482), (W - .05, .48), (W - .02, .462), (W, .42), (W - .005, .31), (W - .03, .295), (.03, .295)]
    put('wheel', 'rubber', lathe(pr, 72, M))
    put('wheel', 'silver', lathe([(.02, .296), (W - .03, .296), (W - .012, .318), (W - .030, .325), (W - .045, .300), (.035, .275), (.02, .275)], 64, M))
    for k in range(38):
        c0 = 2 * PI * k / 38
        for y0, y1, o in ((.012, .058, 0), (W - .058, W - .012, .5)):
            c1 = c0 + o * 2 * PI / 38; put('wheel', 'rubber', hullo([tuple(M @ Vector((rr * math.cos(c1 + e), y, rr * math.sin(c1 + e)))) for e in (-.042, .042) for y, rr in ((y0, .455), (y1, .470), (y0, .468), (y1, .4865))]), smooth=0)
    put('wheel', 'dark', lathe([(W * .4, 0), (W * .4, .29), (W * .5, .29), (W * .5, 0)], 48, M))
    if not face: return
    d = lathe([(W - .11, 0), (W - .11, .298), (W - .075, .298), (W - .035, .20), (W - .030, .11), (W - .015, .09), (W - .015, 0)], 64, M)
    for k in range(6):
        a = 2 * PI * (k + .5) / 6; boo(d, hullo([tuple(M @ Vector((rr * math.cos(a + e), y, rr * math.sin(a + e)))) for y in (0, W + .1) for rr, h in ((.150, .17), (.185, .25), (.262, .27)) for e in (-h, h)]))
    put('wheel', 'silver', d, .006, 2)
    put('wheel', 'dark', lathe([(W - .02, .096), (W - .02, .104), (W - .006, .104), (W - .006, .096)], 40, M))
    put('wheel', 'silver', lathe([(W - .03, 0), (W - .03, .094), (W + .006, .088), (W + .024, .060), (W + .028, 0)], 40, M), .004)
def chassis():
    for s in (1, -1): put('frame', 'frame', box(min(s * .34, s * .46), max(s * .34, s * .46), .55, .76, -2.96, 3.73, .015))
    for z in (-2.8, -2.2, -1.1, -.3, .4, 1.3, 2.30, 3.43): put('frame', 'frame', box(-.36, .36, .58, .70, z - .06, z + .06, .01))
    for z in (FAZ, RAZ):
        put('frame', 'dark', cyl((-.96, .48, z), (.96, .48, z), .07)); put('frame', 'dark', lathe([(-.16, 0), (-.16, .08), (-.06, .17), (.06, .17), (.16, .08), (.16, 0)], 32, between((0, .48, z), (1, .48, z))[0]))
        for s in (1, -1): [put('frame', 'frame', box(min(s * .37, s * .45), max(s * .37, s * .45), .55 - .024 * k, .572 - .024 * k, z - .52 + .10 * k, z + .52 - .10 * k, .004)) for k in range(4)]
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
    put('cableb', 'cable', tube([tuple(c + Vector((0, .125, .02))), tuple(c + Vector((0, .09, -.09))), tuple(c + Vector((0, 0, -.128))), tuple(Hk + Vector((0, .03, -.062)))], .016, 10, 6))
    put('cableb', 'cable', tube([tuple(c + Vector((.075, -.10, -.055))), tuple(Hk + Vector((.022, .03, .062)))], .016, 10)); put('boom', 'dark', cyl(tuple(c + Vector((.052, -.10, -.055))), tuple(c + Vector((.125, -.10, -.055))), .034, c=.006))
    # hook block with pulley and hook
    for x in (-.055, .055): put('hook', 'yellow', prism(rpoly([(Hk[2] - .09, Hk[1] - .02), (Hk[2], Hk[1] - .13), (Hk[2] + .09, Hk[1] - .02), (Hk[2] + .06, Hk[1] + .12), (Hk[2] - .06, Hk[1] + .12)], .04), x - .016, x + .016, 'x'), .006)
    put('hook', 'dark', cyl((-.04, Hk[1], Hk[2]), (.04, Hk[1], Hk[2]), .075, c=.008)); pin(Hk, .09, .028)
    put('hook', 'chrome', cyl((0, Hk[1] - .11, Hk[2]), (0, Hk[1] - .19, Hk[2]), .026))
    put('hook', 'dark', tube([(0, Hk[1] - .18, Hk[2]), (0, Hk[1] - .27, Hk[2] + .045), (0, Hk[1] - .34, Hk[2] + .01), (0, Hk[1] - .32, Hk[2] - .065), (0, Hk[1] - .25, Hk[2] - .06)], .024, 12, 8))
    put('hook', 'chrome', tube([(0, Hk[1] - .20, Hk[2] + .015), (0, Hk[1] - .255, Hk[2] - .062)], .011, 8))
    # chain from the hook down to the tail
    a = Vector((0, Hk[1] - .32, Hk[2] - .01)); b = Vector((0, .99, -3.10)); mid = (a + b) / 2 + Vector((0, -.05, -.19)); n = 0; L = []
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
    put('pole', 'black', box(-.40, .10, 2.40, 2.66, .10, .26, .025))
    for k in range(9): put('pole', 'black', box(-.38 + k * .0575 - .006, -.38 + k * .0575 + .006, 2.42, 2.64, .25, .295))
    put('pole', 'black', box(-.41, .11, 2.655, 2.675, .02, .26, .005)); put('pole', 'silver', box(-.36, .06, 2.44, 2.62, .092, .104, .004))
    put('pole', 'black', tube([(-.02, 2.44, .27), (.05, 2.32, .33), (-.02, 2.16, .36), (-.12, 2.08, .36)], .011, 8, 6))
    for x in (-.255, -.045): put('pole', 'chrome', box(x - .092, x + .092, 2.455, 2.605, .082, .096, .02)); put('pole', 'lens', box(x - .080, x + .080, 2.468, 2.592, .072, .086, .02))
    put('pole', 'white', box(-.62, .30, 2.82, 2.87, .28, .40, .01))
    for x in (-.52, -.34, .02, .20): put('pole', 'black', cyl((x, 2.865, .34), (x, 2.90, .34), .062, c=.006)); put('pole', 'amber', lathe([(0, 0), (0, .066), (.052, .066), (.058, .058), (.064, .058), (.070, .066), (.120, .064), (.130, .050), (.130, 0)], 32, between((x, 2.895, .34), (x, 3.9, .34))[0]))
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
    put('lift', 'frame', box(-.30, .30, .46, .70, -2.82, -2.66, .012)); put('lift', 'white', box(-.10, .10, .485, .655, -3.16, -2.70, .012)); put('lift', 'white', box(-.115, .115, .47, .67, -3.18, -3.12, .010)); put('lift', 'silver', box(-.075, .075, .505, .635, -3.44, -3.10, .008))
    for s in (1, -1):
        put('lift', 'dark', cyl((s * .17, .60, -2.70), (s * .17, .585, -3.02), .042, c=.008)); put('lift', 'chrome', cyl((s * .17, .585, -3.00), (s * .17, .575, -3.24), .024)); put('lift', 'white', box(min(s * .07, s * .20), max(s * .07, s * .20), .545, .605, -3.275, -3.225, .008))
    put('lift', 'dark', cyl((0, .47, -3.46), (0, .69, -3.46), .095, c=.012)); put('lift', 'chrome', cyl((0, .68, -3.46), (0, .72, -3.46), .040, c=.008))
    put('lift', 'yellow', box(-.60, .60, .505, .635, -3.53, -3.40, .015))
    for s in (1, -1):
        def X(a, b): return (min(s * a, s * b), max(s * a, s * b))
        put('lift', 'silver', box(*X(.58, .74), .520, .620, -3.515, -3.415, .008)); put('lift', 'dark', box(*X(.70, .80), .49, .65, -3.545, -3.385, .012))
        for x in (.72, .96): put('lift', 'yellow', tube([(s * x, .56, -3.53), (s * x, .53, -3.60), (s * x, .52, -3.88), (s * x, .62, -3.97)], .024, 10, 5))
        for z, y in ((-3.62, .525), (-3.86, .525), (-3.965, .615)): put('lift', 'yellow', cyl((s * .70, y, z), (s * .98, y, z), .022))
        put('lift', 'yellow', box(*X(.78, .985), .525, .595, -3.555, -3.505, .008))
        put('lift', 'chrome', tube([(s * .75, .64, -3.465), (s * .75, .72, -3.465), (s * .80, .745, -3.465)], .013, 8, 5)); put('lift', 'orange', box(*X(.80, .86), .50, .625, -3.572, -3.488, .010))
def links(P, g, m='silver', step=.058, a=.040, b=.024, r=.0095):
    """a chain along a line of points, every other link turned"""
    P = [Vector(p) for p in P]; acc = i = 0
    for p, q in zip(P, P[1:]):
        n = max(1, int((q - p).length / .004))
        for k in range(n):
            acc += (q - p).length / n
            if acc < i * step: continue
            d = (q - p).normalized(); side = d.orthogonal().normalized() if abs(d.x) > .9 else (Vector((1, 0, 0)) - d * d.x).normalized(); ax = side if i % 2 else d.cross(side).normalized(); w = ax.cross(d); o = p + (q - p) * (k + 1) / n
            put(g, m, tube_closed([o + d * math.cos(2 * PI * j / 14) * a + w * math.sin(2 * PI * j / 14) * b for j in range(14)], ax, r, 6)); i += 1
def gear():
    """what a working wrecker carries and is run with"""
    # --- cab: nostrils on the screen pillars, mirror gussets, handle cups, flaps behind the front wheels, a near-side mirror
    for s, n in ((1, 'R'), (-1, 'L')):
        for g, P in (('cab', rpoly([(2.355, 1.985), (2.378, 1.985), (2.262, 2.150), (2.239, 2.150)], .009)), ('door' + n, rpoly([(2.505, 1.605), (2.570, 1.605), (2.275, 2.010), (2.215, 2.010)], .012)), ('door' + n, rpoly([(1.225, 1.395), (1.465, 1.395), (1.465, 1.590), (1.225, 1.590)], .05))):
            q = skin(.004, -.012); puti(g, 'black', boo(q, sidecut(P, s), 'INTERSECT'), cabf)
        put('flap', 'black', box(min(s * .68, s * 1.0), max(s * .68, s * 1.0), .20, .54, FAZ - .640, FAZ - .615, .006))
    x, z = -.93, 3.32; y = nsurf('y', x, z, 1.0, 2.0); put('front', 'black', lathe([(0, 0), (0, .034), (.014, .030), (.022, 0)], 20, between((x, y - .008, z), (x, y + 1, z))[0])); put('front', 'black', tube([(x, y, z), (x - .015, y + .09, z + .01), (x - .035, y + .19, z + .03)], .013, 8, 6))
    M = between((x - .040, y + .215, z + .075), (x - .030, y + .200, z - .03))[0]; put('front', 'black', lathe([(0, 0), (.006, .06), (.03, .090), (.05, .094), (.05, 0)], 32, M)); put('front', 'chrome', lathe([(.045, 0), (.045, .086), (.053, .080), (.060, 0)], 32, M))
    put('inside', 'black', box(-.13, .13, 2.20, 2.275, 2.055, 2.075, .012)); put('inside', 'black', tube([(0, 2.24, 2.065), (0, 2.31, 2.10), (0, 2.34, 2.12)], .010, 8))
    # --- valve blocks behind the cab, on both sides: six levers with black knobs, their pipes, the hoses to the stabilisers
    for s in (1, -1):
        def X(a, b): return (min(s * a, s * b), max(s * a, s * b))
        put('valve', 'white', box(*X(.56, .94), 1.462, 1.50, -.065, .075, .006)); put('valve', 'dark', box(*X(.59, .91), 1.495, 1.575, -.045, .055, .010))
        for k in range(6):
            x = s * (.625 + k * .050); put('valve', 'silver', cyl((x, 1.57, .012), (x, 1.60, .014), .016)); put('valve', 'chrome', cyl((x, 1.59, .013), (x, 1.735, .050 + (.03 if k == 2 else 0)), .0065))
            put('valve', 'red' if k == 5 else 'black', lathe([(0, 0), (0, .012), (.014, .020), (.036, .021), (.050, .012), (.052, 0)], 14, between((x, 1.722, .046 + (.03 if k == 2 else 0)), (x, 1.80, .066 + (.03 if k == 2 else 0)))[0]))
            put('valve', 'silver', tube([(x, 1.50, .052), (x, 1.49, .082), (x, 1.40, .088), (x, .95, .088), (x, .80, .10), (x, .755, .12)], .0075, 8, 3))
        for y in (1.02, 1.32): put('valve', 'dark', box(*X(.60, .90), y - .016, y + .016, -.002, .098, .004))
        for k in range(3): put('valve', 'black', tube([(s * (.905 - .01 * k), 1.535 - .014 * k, .03), (s * (.955 - .01 * k), 1.50, .04 + .012 * k), (s * (.965 - .012 * k), 1.12 - .05 * k, .13 + .02 * k), (s * (.955 - .012 * k), .88 - .05 * k, .20 + .03 * k), (s * (.945 - .010 * k), .98, .28 + .012 * k), (s * (.965 - .006 * k), 1.22, .235 + .01 * k), (s * 1.0, 1.36 - .05 * k, .18)], .0125, 8, 6))
        # the pillar's flange, collar, bracket and warning mark
        put('outr', 'white', box(*X(.97, 1.17), .445, .475, .055, .265, .006)); put('outr', 'dark', box(*X(.985, 1.155), 1.44, 1.46, .075, .245, .004))
        for y, z, h, xx in ((1.215, .16, .030, 1.157),): put('outr', 'black', prism([(z - .036, y), (z + .036, y), (z, y + .064)], s * 1.150, s * (xx + .003), 'x'))
        put('outr', 'black', box(*X(1.150, 1.160), 1.305, 1.325, .122, .198)); put('outr', 'black', box(*X(1.150, 1.160), 1.335, 1.345, .122, .198))
        put('outr', 'white', box(*X(.94, 1.01), 1.25, 1.33, .10, .20, .008))
        # tail posts: flange and mark; the red marker lamp on its stalk
        put('tail', 'white', box(*X(.74, .92), .345, .372, -3.06, -2.90, .005)); put('tail', 'yellow', box(*X(.785, .875), .60, .74, -3.047, -3.036)); put('tail', 'black', prism([(s * .83 - .03, .635), (s * .83 + .03, .635), (s * .83, .690)], -3.051, -3.04, 'z'))
        put('tail', 'dark', cyl((s * 1.01, 1.49, -2.86), (s * 1.01, 1.64, -2.86), .011)); put('tail', 'red', lathe([(0, 0), (0, .022), (.045, .024), (.065, .014), (.068, 0)], 20, between((s * 1.01, 1.63, -2.86), (s * 1.01, 2, -2.86))[0]))
        # reversing lamp, reflecting tail strip
        put('tail', 'black', box(*X(.52, .632), .82, .94, -3.082, -3.05, .006)); put('tail', 'lens', box(*X(.535, .620), .835, .925, -3.094, -3.06, .012))
        for k in range(6): put('tail', 'red' if k % 2 == 0 else 'white', box(*X(.05 + k * .15, .195 + k * .15), .972, 1.012, -2.982, -2.97))
    # --- body sides: the slanted flash at the tail, the socket recess beside the locker, marker lamps, drip rail
    for s, n in ((1, 'R'), (-1, 'L')):
        def X(a, b): return (min(s * a, s * b), max(s * a, s * b))
        g = 'side' + n; put(g, 'teal', prism([(-2.55, 1.098), (-2.994, 1.098), (-2.994, 1.325), (-2.88, 1.325)], s * 1.045, s * 1.060, 'x'))
        put(g, 'dark', frame2x(rpoly([(-1.135, 1.005), (-.955, 1.005), (-.955, 1.165), (-1.135, 1.165)], .03), rpoly([(-1.120, 1.020), (-.970, 1.020), (-.970, 1.150), (-1.120, 1.150)], .02), s * 1.045, s * 1.070)); put(g, 'black', box(*X(1.045, 1.058), 1.018, 1.152, -1.122, -.968))
        put(g, 'silver', cyl((s * 1.05, 1.085, -1.045), (s * 1.066, 1.085, -1.045), .046, c=.004)); put(g, 'chrome', box(*X(1.05, 1.078), 1.076, 1.094, -1.085, -1.005, .004))
        for z in (-.07, -.80): put(g, 'amber', box(*X(1.04, 1.068), .820, .848, z - .045, z + .045, .008))
        for z in (-.82, -.22): put(g, 'dark', box(*X(1.045, 1.068), 1.285, 1.302, z - .045, z + .045, .004))
        put(g, 'frame', box(*X(.94, 1.05), .775, .805, -1.10, -.02, .006))
        put('locker' + n, 'silver', box(*X(.60, 1.00), 1.798, 1.806, -.94, -.12, .003)); put('locker' + n, 'black', tube([(s * .80, 1.80, -.66), (s * .80, 1.845, -.63), (s * .80, 1.845, -.43), (s * .80, 1.80, -.40)], .011, 8, 4))
    # --- behind the cab: a rack with pegs; tow chains hang on one side, straps and an extinguisher on the other
    for s in (1, -1):
        def X(a, b): return (min(s * a, s * b), max(s * a, s * b))
        for x in (.50, .86): put('rack', 'white', box(s * x - .018, s * x + .018, .70, 1.86, .43, .47, .005)); put('rack', 'white', box(s * x - .018, s * x + .018, .70, .74, .24, .47, .005))
        for y in (1.82, 1.42): put('rack', 'white', box(*X(.22, .875), y - .02, y + .02, .395, .435, .005))
    for x in (.56, .66, .76):
        put('rack', 'white', tube([(x, 1.82, .40), (x, 1.82, .29), (x, 1.85, .275)], .013, 8, 4)); e = .035
        for q, y in ((-1, 1.18 + (x - .56) * .5), (1, 1.10 + (x - .56) * .7)): links([(x + q * .008, 1.80 - .012, .335 + q * .012), (x + q * .012, 1.70, .335 + q * .030), (x + q * .012, y, .335 + q * .030)], 'rack'); put('rack', 'dark', tube([(x + q * .012, y + .02, .335 + q * .030), (x + q * .012, y - .03, .335 + q * .030), (x + q * .012, y - .075, .335 + q * .045), (x + q * .012, y - .085, .335 + q * .020), (x + q * .012, y - .06, .335 + q * .006)], .010, 8, 5))
    for k, x in enumerate((-.57, -.67)):
        put('rack', 'white', tube([(x, 1.82, .40), (x, 1.82, .29), (x, 1.85, .275)], .013, 8, 4)); W_ = .036
        put('rack', 'orange' if k else 'yellow', boo(prism(rpoly([(.300, 1.20 + .1 * k), (.372, 1.20 + .1 * k), (.360, 1.836), (.312, 1.836)], .02), x - W_, x + W_, 'x'), prism(rpoly([(.309, 1.21 + .1 * k), (.363, 1.21 + .1 * k), (.351, 1.827), (.321, 1.827)], .016), x - 1, x + 1, 'x'))); put('rack', 'silver', box(x - .044, x + .044, 1.25 + .1 * k, 1.36 + .1 * k, .292, .318, .006))
    x, z = -.775, .335; put('rack', 'red', lathe([(0, 0), (0, .058), (.02, .064), (.36, .064), (.42, .045), (.45, .022), (.45, 0)], 28, between((x, 1.18, z), (x, 2, z))[0])); put('rack', 'dark', cyl((x, 1.62, z), (x, 1.68, z), .022)); put('rack', 'black', box(x - .012, x + .012, 1.67, 1.685, z - .07, z + .02)); put('rack', 'black', tube([(x + .01, 1.645, z), (x + .07, 1.60, z - .02), (x + .078, 1.45, z - .02), (x + .072, 1.30, z - .01)], .010, 8, 5))
    for y in (1.25, 1.42): put('rack', 'dark', box(x - .070, x + .070, y - .012, y + .012, z - .068, z + .100, .004))
    put('rack', 'white', box(-.875, -.70, 1.23, 1.27, .425, .440, .003))
    # --- boom: two pipes in clips along one side, a grab loop, warning marks; the winch's clutch lever and its cable guard
    for k in range(2): put('boom', 'silver', tube([tuple(onboom(t, h - .03 * k) + Vector((-.122 - .001 * k, 0, 0))) for t, h in ((.06, .06), (.30, .06), (.60, .06))], .009, 8))
    for t in (.08, .24, .41, .575): q = onboom(t, .045); put('boom', 'dark', beam(onboom(t - .008, .045) + Vector((-.119, 0, 0)), onboom(t + .008, .045) + Vector((-.119, 0, 0)), .030, .085, .003))
    for s in (1, -1):
        a_ = onboom(.795, .022); b_ = onboom(.795, -.035); put('boom', 'black', hullo([(s * v, y, z) for v in (.080, .0885) for y, z in ((a_[1] + .010, a_[2]), (b_[1], b_[2] - .032), (b_[1], b_[2] + .032))]))
        put('boom', 'white', tube([tuple(onboom(.86, .09) + Vector((s * .07, 0, 0))), tuple(onboom(.865, .16) + Vector((s * .07, 0, 0))), tuple(onboom(.905, .16) + Vector((s * .07, 0, 0))), tuple(onboom(.91, .09) + Vector((s * .07, 0, 0)))], .010, 8, 4))
    put('winch', 'chrome', cyl((.42, 1.73, -.12), (.42, 1.86, -.10), .009)); put('winch', 'red', lathe([(0, 0), (.006, .018), (.03, .024), (.05, .016), (.054, 0)], 16, between((.42, 1.85, -.10), (.42, 2.0, -.08))[0]))
    put('winch', 'silver', box(-.31, .31, 1.355, 1.385, -.335, -.295, .004)); 
    for x in (-.31, .31): put('winch', 'silver', box(x - .012, x + .012, 1.36, 1.44, -.335, -.27, .003))
    # --- on the deck: planks at the tail, the towing dolly in two halves with its small wheels, strapped down
    for k in range(3): put('deck', 'wood', box(-.88, .88, 1.364, 1.408, -2.90 + k * .165, -2.745 + k * .165, .006))
    for x in (-.60, 0, .60): put('deck', 'dark', box(x - .022, x + .022, 1.404, 1.414, -2.905, -2.405, .003))
    for s in (1, -1):
        def X(a, b): return (min(s * a, s * b), max(s * a, s * b))
        put('dolly', 'orange', box(*X(.655, .725), 1.525, 1.595, -2.16, -1.12, .010)); put('dolly', 'silver', box(*X(.662, .718), 1.532, 1.588, -2.25, -1.08, .006))
        for z in (-1.32, -1.95):
            put('dolly', 'orange', box(*X(.645, .735), 1.515, 1.605, z - .055, z + .055, .008)); put('dolly', 'dark', cyl((s * .70, 1.560, z), (s * .925, 1.560, z), .026))
            M = between((s * .765, 1.560, z), (s * .905, 1.560, z))[0]; put('dolly', 'rubber', lathe([(.0, .125), (.0, .178), (.018, .192), (.045, .195), (.05, .187), (.058, .187), (.063, .195), (.077, .195), (.082, .187), (.09, .187), (.095, .195), (.122, .192), (.14, .178), (.14, .125)], 40, M)); put('dolly', 'silver', lathe([(.012, 0), (.012, .127), (.128, .127), (.128, .112), (.095, .085), (.105, .045), (.135, .040), (.135, 0)], 32, M))
        put('dolly', 'black', tube([(s * .60, 1.372, -1.635), (s * .64, 1.50, -1.635), (s * .655, 1.602, -1.635), (s * .73, 1.602, -1.635), (s * .75, 1.50, -1.635), (s * .80, 1.372, -1.635)], .014, 6)); put('dolly', 'dark', box(*X(.65, .73), 1.592, 1.625, -1.67, -1.60, .006))
    # --- under the floor: shaft, oil tank with its cap and pipe, battery straps
    put('frame', 'dark', cyl((0, .50, FAZ - .10), (0, .50, -1.60), .036)); put('tank', 'chrome', cyl((-.70, .79, -.12), (-.70, .835, -.12), .034, c=.006)); put('tank', 'black', tube([(-.52, .78, -.50), (-.50, .86, -.46), (-.42, .84, -.40), (-.38, .72, -.36)], .016, 8, 5))
import time
for f_ in (cab, nose, fit, chassis, bed, crane, legs, gear): t_ = time.time(); f_(); print(f_.__name__, round(time.time() - t_, 1), flush=True)
for k, o in list(ISO.items()) + list(NISO.items()):
    if k not in ('P', 'n'): drop(o)
MATS = dict(white=((.80, .815, .83), 0, .26, 1), teal=((.0, .235, .29), 0, .28, 1), black=((.012, .012, .014), 0, .42, 0), rubber=((.016, .016, .017), 0, .82, 0), chrome=((.78, .80, .82), 1, .12, 0),
    silver=((.46, .48, .50), 1, .34, 0), dark=((.05, .055, .065), .6, .45, 0), frame=((.022, .024, .03), .5, .5, 0), glass=((.035, .055, .068), 0, .03, 1), lens=((.55, .62, .70), 1, .04, 1), led=((.90, .95, 1.0), 0, .2, 0),
    amber=((.95, .33, .0), 0, .16, 1), red=((.45, .006, .006), 0, .14, 1), yellow=((.88, .55, .005), 0, .36, 0), inner=((.028, .03, .035), 0, .7, 0), seat=((.085, .095, .115), 0, .75, 0), orange=((.80, .16, .01), 0, .5, 0), wood=((.20, .095, .04), 0, .7, 0), cable=((.11, .115, .125), .9, .42, 0))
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
