# The blows of V459 on: whole-body moves that carry their own way over the ground. Gladion's three blows with the fists (gF1-3), his three with the blades (gB1-3) and
# what they do to the one who is hit (vF1, vF2, vB1, vB2, down_ham), made as pairs on one clock.
# Side R strikes, or is the side that is struck. Beside the keys every clip has
#   rt     [(t, z, ease)]  the way of the body (Chugo units). Up to `a` (the blow lands) its shape only: the game scales it to where the enemy stands
#   steps  who (F the foot in front, B the one behind when the move starts), t0, t1, where it comes down (z ahead of the hip, x out), yaw, lift, st: how hard
#          v: 0 = he stands near enough and stays on his feet, 1 = one big step. c: not taken when the foot is that near its place already
#   a hit, b the next blow may follow, r he straightens up again (the game leads into the fighting stand from here), c the stick may take over
# Rules: one step for one blow at most, .2 s or more in the air; planted feet stay; the next blow begins in the pose the last one ends in
import math
from clips import P, both, arm, aim, foot, heel, clip

def mx(e):
    (x, y, z) = e; a, b = math.cos(x), math.sin(x); c, d = math.cos(y), math.sin(y); p, q = math.cos(z), math.sin(z)
    return [[c * p, -c * q, d], [a * q + b * p * d, a * p - b * q * d, -b * c], [b * q - a * p * d, b * p + a * q * d, a * c]]


def mul(A, B): return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def world_arms(keys):
    """wR / wL = (upper arm, forearm): the ways they point as seen from the robot's place (x to side R, y up, z ahead), whatever the trunk is doing: a fist that is to go
    ahead goes ahead. A blade lies in the plane the elbow bends in, so the bend is laid into the plane of the cut and the edge leads. The angles stay near those of the key before"""
    cur = dict(hips=(0, 0, 0), waist=(0, 0, 0), chest=(0, 0, 0)); last = {}; out = []
    for t, ov, e in keys:
        ov = dict(ov); cur.update({k: ov[k] for k in cur if k in ov}); M = mul(mul(mx(cur['hips']), mx(cur['waist'])), mx(cur['chest']))
        for S, q in (('R', 1), ('L', -1)):
            w = ov.pop('w' + S, None)
            if w:
                loc = [[sum(M[i][j] * v[i] for i in range(3)) for j in range(3)] for v in w]
                r = aim(S, *[(q * v[0], v[1], v[2]) for v in loc]); x, y, z = r['sh' + S]; c = [(x, y, z), (x + math.pi, math.pi - y, z + math.pi)]; o = last.get(S, (-1.0, 0, .3))
                c = [tuple(a + 2 * math.pi * round((b - a) / 2 / math.pi) for a, b in zip(k, o)) for k in c]; ov['sh' + S] = min(c, key=lambda k: sum((a - b) ** 2 for a, b in zip(k, o)) + 3 * max(0, abs(k[1]) - 1.3) ** 2); ov['el' + S] = r['el' + S]
            if 'sh' + S in ov: last[S] = ov['sh' + S]
        out.append((t, ov, e))
    return out


def act(dur, keys, rt, steps, lag=None, **kw):
    keys = world_arms(keys)
    c = clip(dur, keys, lag=lag if lag is not None else {'el': .02, 'chest': -.012, 'hips': -.03, 'hp': -.02}, gaze=kw.pop('gaze', True))
    c['rt'] = rt; c['act'] = dict(kw, steps=[dict(zip(('r', 't0', 't1', 'z', 'x', 'yw', 'h'), s[:7]), **(s[7] if len(s) > 7 else {})) for s in steps]); return c


REST = dict(hp=(0, -.40, .02), hips=(0, .28, 0), waist=(.08, .05, 0), chest=(.12, .10, 0), shR=(-.95, 0, .30), elR=-1.75, shL=(-1.15, 0, .22), elL=-1.55,
            fR=foot(.36, -.46, yaw=.3), fL=foot(.36, .46, yaw=.2))
WIDE_R = dict(fR=heel(foot(.30, -.74, yaw=.35), .55), fL=foot(.36, .72, yaw=.14))      # rear leg R drives off its toe
WIDE_F = dict(fR=foot(.36, .72, yaw=.14), fL=heel(foot(.30, -.74, yaw=.35), .55))      # R in front


def attack():
    C = {}
    # ---------------- fists
    # 1 the straight: drawn back from the hip, thrown with the shoulder and the whole trunk behind it; the shoulder ends in front of the chin, he stays in it
    C['gF1'] = act(1.0, [
        (0, P(REST, hips=(0, 0.34, 0)), 'O'),
        (.13, dict(hp=(.12, -.62, -.16), hips=(0, 0.34, 0), waist=(.10, .34, 0), chest=(.24, .52, -.06), wR=((.62, -.85, -.38), (.05, .18, 1)), wL=((-.25, -.45, .85), (.25, .45, .85)), fL=foot(.3, .62, -.1, .12, .05)), 'I'),
        (.215, dict(hips=(0, -0.08, 0), waist=(.12, -.05, 0), chest=(.30, .02, 0), wR=((.45, -.5, .35), (-.05, .15, 1)), wL=((-.5, -.75, .3), (.2, .5, .85))), 'L'),
        (.28, P(WIDE_R, hp=(-.08, -.60, .40), hips=(0, -0.34, 0), waist=(.14, -.36, 0), chest=(.34, -.58, .04), wR=((.02, -.08, 1), (-.10, .02, 1)), wL=((-.45, -.8, -.4), (.05, .45, .85))), 'O'),
        (.42, dict(hp=(-.10, -.68, .48), chest=(.38, -.68, .05), wR=((.0, -.10, 1), (-.10, -.02, 1)), hips=(0, -0.34, 0)), 'IO'),
        (.58, dict(hp=(-.08, -.66, .40), chest=(.36, -.62, .04), wR=((.08, -.28, .95), (-.22, .16, .95))), 'B'),
        (1.0, P(REST), 'B')],
        [(0, 0, 'O'), (.05, .03, 'IO'), (.25, .97, 'O'), (.28, 1, 'O'), (.42, 1.0, 'L')],
        [('F', .04, .25, .74, .36, .14, .10, dict(v=0, c=.2)), ('B', .03, .27, .78, .36, .14, .16, dict(v=1, st=.3))],
        a=.28, b=.47, r=.58, c=.60, go=.45, far=.8)
    # 2 the hook to the body: the arm is already behind him; the weight drops on the leg of its side, the hips turn it in, he stays bent over it
    C['gF2'] = act(1.05, [
        (0, P(REST, hp=(.10, -.60, .10), hips=(0, 0.34, 0), waist=(.12, .26, 0), chest=(.32, .62, -.04), wR=((.5, -.8, -.3), (.0, .4, .9)), wL=((-.02, -.25, .95), (.2, .1, .95))), 'O'),
        (.15, dict(hp=(.20, -.88, -.02), hips=(.02, 0.34, 0), waist=(.16, .38, -.05), chest=(.46, .66, -.18), wR=((.75, -.6, -.5), (.45, -.35, .85)), wL=((-.4, -.6, .7), (.3, .75, .55))), 'I'),
        (.235, dict(hp=(.06, -.84, .16), hips=(0, 0.02, 0), waist=(.16, .02, 0), chest=(.42, .08, -.12), wR=((.75, -.55, .45), (.0, -.05, 1))), 'L'),
        (.30, P(WIDE_R, hp=(-.12, -.68, .34), hips=(0, -0.34, 0), waist=(.14, -.36, .03), chest=(.32, -.48, .10), wR=((.35, -.45, .85), (-.62, .12, .85)), wL=((-.6, -.7, -.3), (.15, .65, .7))), 'O'),
        (.44, dict(hp=(-.16, -.64, .40), hips=(0, -0.34, 0), chest=(.30, -.68, .14), wR=((.12, -.35, .92), (-.88, .2, .55))), 'IO'),
        (.60, dict(hp=(-.12, -.62, .34), chest=(.30, -.62, .10), wR=((.15, -.5, .85), (-.75, .3, .6))), 'B'),
        (1.05, P(REST), 'B')],
        [(0, 0, 'O'), (.04, .02, 'IO'), (.25, .96, 'O'), (.30, 1, 'O'), (.44, 1.0, 'L')],
        [('B', .02, .25, .74, .36, .14, .14, dict(v=1, st=.3))],
        a=.30, b=.50, r=.62, c=.64, go=.12, far=.5)
    # 3 both fists as one hammer: they rise with the step, hang for a moment, and come down with the whole weight; he stays down over it
    two = lambda ux, uy, uz, fx, fy, fz: dict(wR=((ux, uy, uz), (fx, fy, fz)), wL=((-ux, uy, uz), (-fx, fy, fz)))
    C['gF3'] = act(1.45, [
        (0, P(REST, hp=(.06, -.60, .16), hips=(0, 0.34, 0), waist=(.12, .20, 0), chest=(.30, .50, 0), wR=((.4, -.85, .1), (-.1, .5, .85)), wL=((-.1, -.4, .9), (.1, .4, .9))), 'O'),
        (.17, P(two(.24, .30, .9, -.38, .90, .15), hp=(.04, -.34, .05), hips=(-.02, 0.16, 0), waist=(-.02, .06, 0), chest=(-.08, .16, 0), fR=foot(.2, -.1, .3, .1, .22)), 'B'),
        (.33, P(two(.22, .95, .10, -.52, .62, -.60), hp=(0, -.12, .04), hips=(-.06, 0.02, 0), waist=(-.16, 0, 0), chest=(-.36, .02, 0), neck=(.16, 0, 0), fR=foot(.2, .45, .1, .1, .30), fL=heel(foot(.3, -.2, yaw=.3), .25)), 'I'),
        (.40, P(two(.16, .75, .65, -.50, .85, .10), hp=(0, -.30, .24), hips=(.02, 0.00, 0), waist=(.08, 0, 0), chest=(.10, 0, 0), neck=(-.1, 0, 0)), 'L'),
        (.46, P(two(.02, -.12, 1, -.50, .02, .88), WIDE_F, hp=(0, -.74, .42), hips=(.10, 0.00, 0), waist=(.26, 0, 0), chest=(.60, 0, 0), neck=(-.32, 0, 0)), 'O'),
        (.54, P(two(.0, -.62, .78, -.48, -.40, .80), hp=(0, -.96, .44), waist=(.32, 0, 0), chest=(.76, 0, 0)), 'B'),
        (.74, P(two(.0, -.64, .76, -.48, -.38, .80), hp=(0, -.93, .42), chest=(.74, 0, 0)), 'IO'),
        (.92, P(two(.16, -.75, .55, -.25, .1, 1), hp=(0, -.70, .26), hips=(.05, 0.06, 0), waist=(.2, 0, 0), chest=(.46, .06, 0), neck=(-.24, 0, 0)), 'B'),
        (1.45, P(REST), 'B')],
        [(0, 0, 'L'), (.05, .02, 'IO'), (.44, .98, 'O'), (.46, 1, 'O'), (.60, 1.04, 'L')],
        [('B', .06, .45, .76, .36, .14, .34, dict(v=1, st=1))],
        lag={'el': .02, 'chest': -.01, 'hp': -.02}, a=.46, b=.98, r=.86, c=.90, go=.75, far=.5)
    # ---------------- blades: one along each forearm. Both cut the same way, one above the other
    # 1 from over the shoulder of side R down across him
    C['gB1'] = act(1.05, [
        (0, P(REST, hips=(0, 0.34, 0), wR=((.6, -.2, .5), (.2, .8, .5)), wL=((-.2, -.3, .9), (.4, .7, .6))), 'O'),
        (.15, P(dict(wR=((.72, .45, -.35), (.25, .85, -.45)), wL=((.10, .30, .9), (.55, .80, .10))), hp=(.12, -.48, -.14), hips=(0, 0.34, 0), waist=(-.02, .36, 0), chest=(-.04, .64, 0), fL=foot(.3, .62, -.1, .12, .05)), 'I'),
        (.24, P(dict(wR=((.55, .30, .75), (.25, .62, .75)), wL=((-.20, .05, 1), (.30, .40, .85))), hips=(0, -0.04, 0), waist=(.08, 0, 0), chest=(.22, .10, 0), hp=(0, -.56, .16)), 'L'),
        (.30, P(WIDE_R, dict(wR=((.12, -.10, 1), (-.22, -.18, .95)), wL=((-.55, -.25, .8), (-.25, -.08, .95))), hp=(-.08, -.70, .38), hips=(.02, -0.34, 0), waist=(.16, -.36, 0), chest=(.38, -.42, 0)), 'L'),
        (.37, P(dict(wR=((-.22, -.45, .85), (-.72, -.60, .40)), wL=((-.82, -.50, .25), (-.75, -.52, .42))), hp=(-.10, -.80, .46), hips=(.03, -0.34, 0), chest=(.46, -.68, 0)), 'O'),
        (.47, P(dict(wR=((-.28, -.50, .80), (-.80, -.60, .28)), wL=((-.88, -.50, .08), (-.85, -.48, .22))), hp=(-.10, -.80, .46), chest=(.46, -.74, 0)), 'IO'),
        (.60, P(dict(wR=((-.15, -.55, .80), (-.70, -.35, .55)), wL=((-.80, -.60, .15), (-.65, -.35, .55))), hp=(-.08, -.74, .38), chest=(.40, -.64, 0)), 'B'),
        (1.05, P(REST), 'B')],
        [(0, 0, 'O'), (.05, .03, 'IO'), (.26, .97, 'O'), (.30, 1, 'O'), (.45, 1.0, 'L')],
        [('F', .04, .26, .74, .36, .14, .10, dict(v=0, c=.2)), ('B', .03, .28, .78, .36, .14, .16, dict(v=1, st=.3))],
        a=.29, b=.49, r=.62, c=.64, go=.5, far=.8)
    # 2 the way back: from low beside the leg of side R up across him, the body rises with it
    C['gB2'] = act(1.10, [
        (0, P(REST, dict(wR=((.88, -.50, .10), (.80, -.50, .30)), wL=((.24, -.48, .82), (.76, -.58, .34))), hp=(.10, -.78, .20), hips=(.02, 0.34, 0), waist=(.16, .26, 0), chest=(.46, .66, 0)), 'O'),
        (.15, P(dict(wR=((.86, -.55, -.25), (.70, -.70, -.05)), wL=((.30, -.60, .72), (.74, -.66, .10))), hp=(.18, -.94, .02), hips=(.03, 0.34, 0), waist=(.18, .38, 0), chest=(.50, .72, 0)), 'I'),
        (.245, P(dict(wR=((.70, -.35, .65), (.40, -.28, .88)), wL=((-.10, -.30, .95), (.35, -.22, .92))), hp=(.02, -.74, .16), hips=(0, 0.02, 0), waist=(.08, .02, 0), chest=(.26, .10, 0)), 'L'),
        (.30, P(WIDE_R, dict(wR=((.25, .05, .97), (-.18, .22, .95)), wL=((-.52, .05, .85), (-.20, .18, .95))), hp=(-.08, -.46, .34), hips=(-.02, -0.34, 0), waist=(.02, -.24, 0), chest=(.06, -.38, 0)), 'L'),
        (.38, P(dict(wR=((-.10, .55, .82), (-.60, .78, .20)), wL=((-.80, .50, .30), (-.62, .75, .25))), hp=(-.10, -.34, .42), hips=(-.03, -0.34, 0), waist=(-.04, -.36, 0), chest=(-.12, -.60, 0)), 'O'),
        (.49, P(dict(wR=((-.14, .62, .76), (-.62, .78, .02)), wL=((-.82, .54, .18), (-.64, .76, .08))), hp=(-.10, -.34, .42), chest=(-.14, -.66, 0)), 'IO'),
        (.62, P(dict(wR=((.02, .35, .92), (-.45, .85, .25)), wL=((-.75, .30, .50), (-.45, .82, .30))), hp=(-.06, -.42, .32), chest=(-.04, -.54, 0), waist=(.02, -.20, 0)), 'B'),
        (1.10, P(REST), 'B')],
        [(0, 0, 'O'), (.04, .02, 'IO'), (.25, .96, 'O'), (.30, 1, 'O'), (.44, 1.0, 'L')],
        [('B', .02, .26, .74, .36, .14, .14, dict(v=1, st=.3))],
        a=.30, b=.52, r=.64, c=.66, go=.12, far=.5)
    # 3 both blades high, one big step, both torn down through him and out to the sides
    C['gB3'] = act(1.50, [
        (0, P(REST, dict(wR=((.70, .35, .55), (.55, .80, .20)), wL=((.0, .45, .85), (.40, .85, .10))), hp=(.06, -.40, .16), hips=(0, 0.34, 0), waist=(0, .20, 0), chest=(0, .46, 0)), 'O'),
        (.18, P(two(.40, .65, .60, .12, .98, .05), hp=(.03, -.32, .04), hips=(-.02, 0.12, 0), waist=(-.06, .04, 0), chest=(-.16, .12, 0), fR=foot(.2, -.1, .3, .1, .22)), 'B'),
        (.34, P(two(.34, .92, .10, .10, .75, -.65), hp=(0, -.10, .04), hips=(-.06, 0.00, 0), waist=(-.16, 0, 0), chest=(-.40, 0, 0), neck=(.18, 0, 0), fR=foot(.2, .45, .1, .1, .30), fL=heel(foot(.3, -.2, yaw=.3), .25)), 'I'),
        (.41, P(two(.30, .75, .60, .10, .97, .20), hp=(0, -.28, .24), hips=(.02, 0.00, 0), waist=(.06, 0, 0), chest=(.10, 0, 0), neck=(-.1, 0, 0)), 'L'),
        (.47, P(two(.26, -.02, .97, .10, .16, .98), WIDE_F, hp=(0, -.72, .40), hips=(.08, 0.00, 0), waist=(.24, 0, 0), chest=(.54, 0, 0), neck=(-.30, 0, 0)), 'L'),
        (.55, P(two(.55, -.62, .55, .42, -.42, .80), hp=(0, -.94, .42), waist=(.30, 0, 0), chest=(.70, 0, 0)), 'O'),
        (.63, P(two(.66, -.70, .28, .58, -.52, .62), hp=(0, -.96, .42), chest=(.72, 0, 0)), 'IO'),
        (.80, P(two(.66, -.70, .26, .58, -.50, .64), hp=(0, -.92, .40), chest=(.68, 0, 0)), 'IO'),
        (.98, P(two(.60, -.76, .18, .42, -.35, .82), hp=(0, -.70, .24), hips=(.04, 0.06, 0), waist=(.18, 0, 0), chest=(.42, .06, 0), neck=(-.22, 0, 0)), 'B'),
        (1.50, P(REST), 'B')],
        [(0, 0, 'L'), (.05, .02, 'IO'), (.45, .98, 'O'), (.47, 1, 'O'), (.62, 1.04, 'L')],
        [('B', .06, .46, .76, .36, .14, .34, dict(v=1, st=1))],
        lag={'el': .02, 'chest': -.01, 'hp': -.02}, a=.47, b=1.02, r=.92, c=.95, go=.8, far=.5)
    return C


def victim(hv):
    """side R is struck. rt: backwards (minus). hurt until the next blow is due and a little longer"""
    C = {}; q = .55 if hv else 1.0; k = 'heavy' if hv else ''
    S = dict(hp=(0, -.30, 0), hips=(0, .1, 0), waist=(.05, .02, 0), chest=(.14, .05, 0), shR=(-.9, 0, .35), elR=-1.5, shL=(-.9, 0, .35), elL=-1.5, fR=foot(.4, .46, yaw=.25), fL=foot(.4, -.42, yaw=.2))
    if hv: S.update(shR=(-.5, 0, .4), elR=-.9, shL=(-.5, 0, .4), elL=-.9)
    y = lambda v: v * q
    n = lambda v: .05 if hv else v     # the heavy one has his chute behind the waist: bent back and turned at once his roof would meet it, he goes back from the hips
    m = lambda v: v - .10 if hv else v
    z = lambda v: v * (.4 if hv else 1)
    def A(keys):     # his arms stay clear of the chute behind the shoulders
        f = lambda ov: {b: (min(v[0], -.22), v[1], v[2] + .08) if b[:2] == 'sh' and ov is not S else v for b, v in ov.items()}
        return [(t, f(ov), e) for t, ov, e in keys] if hv else keys
    # the straight: the shoulder of the struck side is thrown back, head and arms come after it, one step behind him catches the weight
    C['vF1'] = act(.95, A([
        (0, S, 'O'),
        (.055, dict(hp=(-.04, -.24, -.20), hips=(m(0), y(.34), 0), waist=(-.10, y(.22), 0), chest=(n(-.30), y(.66), -.05), neck=(-.42, y(.36), 0), shR=(.35, 0, .62), elR=-.7, shL=(-1.0, 0, .62), elL=-.8), 'O'),
        (.17, dict(hp=(-.06, -.44, -.30), chest=(n(-.18), y(.80), -.06), waist=(-.04, y(.26), 0), neck=(-.20, y(.44), .05), shR=(.45, 0, .55), elR=-.45, shL=(-.75, 0, .72), elL=-.5), 'B'),
        (.34, dict(hp=(-.04, -.62, -.22), hips=(.02, y(.30), 0), waist=(.10, y(.16), 0), chest=(.18, y(.52), -.06), neck=(.05, y(.20), 0), shR=(-.05, 0, .52), elR=-.8, shL=(-.55, 0, .55), elL=-.9), 'IO'),
        (.60, dict(hp=(-.02, -.52, -.12), chest=(.20, y(.36), -.02), waist=(.10, y(.10), 0)), 'B'),
        (.95, S, 'B')]),
        [(0, 0, 'O'), (.30, -.52, 'B'), (.45, -.55, 'L')],
        [('B', .04, .26, -.62, .34, .38, .10)], lag={'el': .03, 'neck': .02, 'sh': .015}, gaze=False, r=.62)
    # the hook: folded over the fist, hips thrown back, the arms fall to the place that hurts, the knees give; he hangs there
    C['vF2'] = act(1.15, A([
        (0, S, 'O'),
        (.06, dict(hp=(-.08, -.42, -.34), hips=(.10, y(-.10), -.04), waist=(.34, y(-.08), 0), chest=(.58, y(-.16), -.08), neck=(.22, 0, 0), shR=(-.95, 0, .30), elR=-1.2, shL=(-1.05, 0, .34), elL=-1.1), 'O'),
        (.20, dict(hp=(-.06, -.70, -.44), hips=(.12, y(-.14), -.05), waist=(.38, y(-.08), 0), chest=(.68, y(-.20), -.08), neck=(.10, .0, 0), shR=(-.72, 0, .20), elR=-1.65, shL=(-.72, 0, .24), elL=-1.65), 'B'),
        (.50, dict(hp=(-.02, -.84, -.42), chest=(.66, y(-.10), -.04), neck=(.02, 0, 0)), 'IO'),
        (.75, dict(hp=(0, -.80, -.34), chest=(.58, 0, 0)), 'B'),
        (1.15, S, 'B')]),
        [(0, 0, 'O'), (.22, -.38, 'B'), (.5, -.42, 'L')],
        [('B', .03, .24, -.60, .36, .36, .08)], lag={'el': .03, 'neck': .03}, gaze=False, r=.8)
    # the cut from above: the shoulder is driven down and round, he buckles to that side
    C['vB1'] = act(1.0, A([
        (0, S, 'O'),
        (.06, dict(hp=(.06, -.46, -.16), hips=(.02, y(.26), -.05), waist=(.14, y(.18), -.06), chest=(.32, y(.60), z(-.20)), neck=(.10, y(.26), -.10), shR=(.10, 0, .30), elR=-.5, shL=(-.9, 0, .80), elL=-.6), 'O'),
        (.18, dict(hp=(.10, -.72, -.22), chest=(.42, y(.78), z(-.24)), waist=(.20, y(.24), -.08), shR=(.05, 0, .26), elR=-.35, shL=(-.6, 0, .95), elL=-.4), 'B'),
        (.40, dict(hp=(.08, -.74, -.20), chest=(.40, y(.62), z(-.18)), waist=(.18, y(.18), -.05), neck=(.0, y(.10), 0), shR=(-.15, 0, .34), elR=-.7, shL=(-.6, 0, .7), elL=-.8), 'IO'),
        (.64, dict(hp=(.04, -.58, -.12), chest=(.28, y(.34), -.06), waist=(.12, y(.08), 0)), 'B'),
        (1.0, S, 'B')]),
        [(0, 0, 'O'), (.28, -.42, 'B'), (.45, -.45, 'L')],
        [('B', .04, .26, -.60, .36, .38, .10)], lag={'el': .03, 'neck': .02, 'sh': .015}, gaze=False, r=.66)
    # the cut from below: torn open, chest and chin up, arms flung wide, back on his heels
    C['vB2'] = act(1.15, A([
        (0, S, 'O'),
        (.07, dict(hp=(-.04, -.16, -.30), hips=(m(-.08), y(.12), .04), waist=(-.16, y(.08), .04), chest=(.10 if hv else -.40, y(.30), z(.12)), neck=(-.40, y(.10), 0), shR=(-.6, 0, 1.05), elR=-.6, shL=(-.2, 0, 1.0), elL=-.6), 'O'),
        (.22, dict(hp=(-.02, -.26, -.42), chest=(.08 if hv else -.44, y(.36), z(.12)), neck=(-.24, y(.10), 0), shR=(-.35, 0, 1.15), elR=-.35, shL=(.05, 0, 1.1), elL=-.35), 'B'),
        (.52, dict(hp=(0, -.42, -.36), hips=(m(-.04), y(.10), 0), waist=(-.08, y(.05), 0), chest=(.13 if hv else -.26, y(.24), .05), neck=(-.05, 0, 0), shR=(-.3, 0, .85), elR=-.6, shL=(-.1, 0, .85), elL=-.6), 'IO'),
        (.76, dict(hp=(0, -.40, -.2), chest=(.17 if hv else -.06, y(.14), 0), waist=(0, 0, 0), **(dict(shR=(-.5, 0, .36), shL=(-.5, 0, .36)) if hv else {})), 'B'),
        (1.15, S, 'B')]),
        [(0, 0, 'O'), (.26, -.42, 'B'), (.5, -.44, 'L')],
        [('B', .03, .26, -.64, .36, .38, .10)], lag={'el': .03, 'neck': .025, 'sh': .015}, gaze=False, r=.8)
    # both fists or both blades from above: the knees go first, then he is flat on his back (the game tips the body over)
    fr = dict(ikR=0, ikL=0, _nog=1)
    C['down_ham'] = clip(.5, [
        (0, P(both(-.7, .6, -.8), fr, hp=(0, -.45, 0), thR=(-1.0, 0, .2), knR=1.45, ftR=.0, thL=(-.95, 0, .2), knL=1.4, ftL=0, waist=(.2, 0, 0), chest=(.45, 0, 0), neck=(.3, 0, 0)), 'O'),
        (.12, P(both(-.5, 1.0, -.6), fr, hp=(0, -.75, 0), thR=(-1.15, 0, .26), knR=1.55, thL=(-1.1, 0, .26), knL=1.55, waist=(.12, 0, 0), chest=(.25, 0, 0), neck=(.2, 0, 0)), 'B'),
        (.3, P(both(-.3, 1.3, -.3), fr, hp=(0, -.1, 0), thR=(-.7, 0, .28), knR=1.1, thL=(-.55, 0, .28), knL=.8, waist=(0, 0, 0), chest=(-.05, 0, 0), neck=(.1, 0, 0)), 'O'),
        (.5, P(both(-.35, 1.35, -.2), fr, hp=(0, 0, 0), thR=(-.25, 0, .3), knR=.7, ftR=.2, thL=(-.25, 0, .3), knL=.4, ftL=.2, neck=(.3, 0, 0)), 'B')],
        hold=True, mirror=False, gaze=False, head=False)
    return C
