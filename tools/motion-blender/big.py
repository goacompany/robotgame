# The Forces' great blows (V475): kS both fists from above, kR the wide swing from behind, kU from the ground up, kC the leap with the fist ahead, kB the back of the fist to the
# side, kK the kick. All Forces have all six, which one comes depends on where the other one stands (src/18c4-great-blows.js).
# Each is read before it lands: he coils (w: until then he holds, deep and still), then it goes off at full speed; it carries him past his balance and he hangs there (b .. r), open.
# And the dodge of every robot: evF under it and ahead, evS to side R, evB off it. Low, trunk forward, both feet leave the road once and take it again. Here the feet are keyed in the
# world and the way of the body (EW, in the game DDG.w) is taken off them.
import math
from clips import P, foot, heel, clip
from combat import act, world_arms, REST, WIDE_R, WIDE_F

two = lambda ux, uy, uz, fx, fy, fz: dict(wR=((ux, uy, uz), (fx, fy, fz)), wL=((-ux, uy, uz), (-fx, fy, fz)))


def great():
    C = {}
    # the wide swing: turned away until the back shows, the fist far behind; the whole body unwinds after it, it drags him on and down over the leg in front
    c = P(hp=(.14, -.80, -.30), hips=(.02, .34, 0), waist=(.14, .38, -.03), chest=(.30, .70, -.10), wR=((.84, -.42, -.46), (.42, .28, .86)), wL=((-.10, -.30, .95), (.30, .55, .80)))
    C['kR'] = act(1.95, [
        (0, P(REST, hips=(0, .30, 0)), 'O'),
        (.24, P(c, hp=(.12, -.66, -.22), chest=(.26, .62, -.06)), 'B'),
        (.50, c, 'I'),
        (.61, dict(hp=(.02, -.74, .10), hips=(.01, .0, 0), waist=(.14, .04, 0), chest=(.30, .16, -.04), wR=((.92, -.22, .30), (.30, .05, .95)), wL=((-.55, -.60, .55), (.10, .55, .80))), 'L'),
        (.68, P(WIDE_R, hp=(-.08, -.70, .44), hips=(.02, -.34, 0), waist=(.14, -.36, 0), chest=(.34, -.54, .06), wR=((.28, -.02, .96), (-.42, .02, .90)), wL=((-.66, -.72, -.15), (-.20, .45, .87))), 'O'),
        (.82, dict(hp=(-.14, -.92, .52), waist=(.20, -.36, 0), chest=(.46, -.70, .10), wL=((-.80, -.58, .05), (-.36, .42, .83)), wR=((.10, -.36, .93), (-.84, -.14, .52))), 'B'),
        (1.12, dict(hp=(-.12, -1.04, .48), waist=(.24, -.32, 0), chest=(.54, -.64, .08), wR=((.18, -.62, .76), (-.66, -.26, .70)), wL=((-.80, -.56, .15), (-.36, .25, .90))), 'IO'),
        (1.36, dict(hp=(-.10, -.94, .42), chest=(.52, -.60, .06)), 'B'),
        (1.95, P(REST), 'B')],
        [(0, 0, 'L'), (.42, .0, 'I'), (.56, .42, 'L'), (.65, .95, 'O'), (.68, 1, 'O'), (.84, 1.05, 'L')],
        [('F', .06, .22, .70, .40, .16, .10, dict(v=0, c=.2)), ('B', .45, .665, .78, .36, .14, .18, dict(v=1, st=.7))],
        a=.68, b=.84, r=1.40, c=1.42, go=.8, far=.5, w=.50)
    # both fists from above: up on his toes, held there; then all of him comes down, he stays bent over the hole he has made
    C['kS'] = act(2.25, [
        (0, P(REST, hips=(0, .20, 0)), 'O'),
        (.20, P(two(.30, -.55, .78, -.34, .30, .92), hp=(.02, -.78, -.10), hips=(.04, .12, 0), waist=(.16, .04, 0), chest=(.40, .08, 0), neck=(-.14, 0, 0)), 'B'),
        (.46, P(two(.22, .95, .10, -.52, .62, -.60), hp=(0, -.18, -.06), hips=(.02, .04, 0), waist=(-.04, 0, 0), chest=(-.10, .02, 0), neck=(.04, 0, 0)), 'B'),
        (.70, P(two(.22, .94, .02, -.52, .58, -.64), hp=(0, -.12, -.06), chest=(-.13, .02, 0)), 'I'),
        (.79, P(two(.16, .75, .65, -.50, .85, .10), hp=(0, -.30, .24), hips=(.02, 0, 0), waist=(.08, 0, 0), chest=(.10, 0, 0), neck=(-.1, 0, 0)), 'L'),
        (.85, P(two(.16, -.12, .98, -.58, .02, .82), WIDE_F, hp=(0, -.74, .42), hips=(.10, 0, 0), waist=(.26, 0, 0), chest=(.60, 0, 0), neck=(-.20, 0, 0)), 'O'),
        (.93, P(two(.15, -.62, .77, -.58, -.40, .72), hp=(0, -.98, .44), waist=(.32, 0, 0), chest=(.72, 0, 0)), 'B'),
        (1.36, P(two(.15, -.64, .75, -.58, -.38, .74), hp=(0, -1.02, .42), chest=(.72, 0, 0)), 'IO'),
        (1.60, P(two(.16, -.75, .55, -.25, .1, 1), hp=(0, -.76, .28), hips=(.05, .06, 0), waist=(.2, 0, 0), chest=(.50, .06, 0), neck=(-.20, 0, 0)), 'B'),
        (2.25, P(REST), 'B')],
        [(0, 0, 'L'), (.66, .0, 'I'), (.83, .96, 'O'), (.85, 1, 'O'), (1.0, 1.04, 'L')],
        [('F', .04, .20, .56, .42, .16, .08, dict(v=0, c=.2)), ('B', .64, .84, .76, .36, .14, .30, dict(v=1, st=1))],
        lag={'el': .02, 'chest': -.01, 'hp': -.02}, gaze=False, a=.85, b=1.0, r=1.60, c=1.62, go=.75, far=.5, w=.68)
    # from the ground up: down on the leg of its side until the fist is at his shin; the legs push it all the way up through him
    c = dict(hp=(.22, -1.10, -.04), hips=(.05, .34, 0), waist=(.20, .36, -.06), chest=(.52, .50, -.12), wR=((.80, -.68, -.16), (.50, -.58, .64)), wL=((-.28, -.50, .82), (.25, .70, .66)))
    C['kU'] = act(1.80, [
        (0, P(REST, hips=(0, .28, 0)), 'O'),
        (.22, P(c, hp=(.18, -.90, -.02), chest=(.46, .56, -.16)), 'B'),
        (.44, c, 'I'),
        (.55, dict(hp=(.04, -.80, .18), hips=(.0, -.02, 0), waist=(.12, .0, 0), chest=(.26, .06, -.06), wR=((.62, -.62, .48), (-.02, .10, .99)), wL=((-.55, -.70, .45), (.10, .55, .82))), 'L'),
        (.62, P(WIDE_R, hp=(-.08, -.44, .36), hips=(-.02, -.34, 0), waist=(.06, -.34, 0), chest=(.08, -.44, .06), wR=((.34, -.10, .93), (-.20, .88, .42)), wL=((-.55, -.80, -.20), (.05, .50, .86))), 'O'),
        (.74, dict(hp=(-.10, -.20, .40), chest=(.04, -.62, .10), waist=(.02, -.34, 0), wR=((.20, .62, .76), (-.26, .96, .05))), 'O'),
        (.98, dict(hp=(-.10, -.34, .36), chest=(.10, -.60, .08), wR=((.20, .44, .87), (-.30, .94, .14))), 'IO'),
        (1.26, dict(hp=(-.08, -.66, .30), hips=(.02, -.26, 0), waist=(.14, -.22, 0), chest=(.34, -.40, .04), wR=((.34, -.55, .76), (-.30, .45, .84))), 'B'),
        (1.80, P(REST), 'B')],
        [(0, 0, 'L'), (.44, .0, 'I'), (.59, .94, 'O'), (.62, 1, 'O'), (.76, 1.03, 'L')],
        [('F', .05, .20, .68, .42, .16, .08, dict(v=0, c=.2)), ('B', .43, .60, .74, .36, .14, .14, dict(v=1, st=.5))],
        a=.62, b=.78, r=1.28, c=1.30, go=.5, far=.5, w=.44)
    # the leap: a sprinter's crouch, off the leg in front, flat over the road with the fist drawn, down with it on the leg of the other side
    c = dict(hp=(.05, -1.06, -.30), hips=(.16, .24, 0), waist=(.24, .24, 0), chest=(.50, .50, -.04), neck=(-.24, 0, 0), wR=((.60, -.72, -.50), (.25, -.10, .96)), wL=((-.20, -.72, .62), (.20, -.20, .96)))
    K = dict(ikR=0, ikL=0)
    C['kC'] = act(2.0, [
        (0, P(REST, hips=(0, .24, 0)), 'O'),
        (.22, P(c, hp=(.04, -.86, -.20), chest=(.44, .46, -.04)), 'B'),
        (.44, P(c, fR=foot(.36, -.46, yaw=.3), fL=foot(.36, .46, yaw=.2)), 'I'),
        (.55, P(K, hp=(0, -.20, .16), hips=(.20, .20, 0), waist=(.16, .22, 0), chest=(.26, .44, 0), thR=(-1.15, 0, .06), knR=1.35, ftR=.1, thL=(.42, 0, .04), knL=.30, ftL=.5, wR=((.66, .10, -.62), (.20, .55, .80)), wL=((-.20, -.10, .97), (.10, .25, .96))), 'B'),
        (.68, P(K, hp=(0, -.06, .20), hips=(.12, .12, 0), waist=(.10, .14, 0), chest=(.16, .30, 0), thR=(-.50, 0, .06), knR=.95, ftR=.3, thL=(-.95, 0, .04), knL=.95, ftL=-.1, wR=((.72, .28, -.40), (.20, .70, .66)), wL=((-.30, -.15, .93), (.15, .45, .88))), 'L'),
        (.77, P(WIDE_R, dict(ikR=1, ikL=1), hp=(-.08, -.66, .44), hips=(.06, -.32, 0), waist=(.18, -.34, 0), chest=(.42, -.52, .04), neck=(-.14, 0, 0), wR=((.10, -.10, 1), (-.16, -.16, .97)), wL=((-.55, -.78, -.20), (.0, .45, .88))), 'O'),
        (.90, dict(hp=(-.12, -.98, .50), waist=(.24, -.34, 0), chest=(.60, -.62, .06), wR=((.04, -.40, .92), (-.28, -.45, .85))), 'B'),
        (1.20, dict(hp=(-.10, -1.04, .46), chest=(.62, -.60, .05), wR=((.14, -.66, .74), (-.35, -.45, .82))), 'IO'),
        (1.44, dict(hp=(-.08, -.90, .40), chest=(.50, -.50, .04)), 'B'),
        (2.0, P(REST), 'B')],
        [(0, 0, 'L'), (.44, .0, 'I'), (.54, .22, 'L'), (.75, .98, 'O'), (.77, 1, 'O'), (.95, 1.05, 'L')],
        [('B', .44, .70, 0, 0, 0, 0, dict(fk=1)), ('F', .52, .76, 0, 0, 0, 0, dict(fk=1)), ('B', .70, .768, .74, .36, .14, .05, dict(st=1)), ('F', .76, .86, -.72, .32, .35, .05)],
        a=.77, b=.92, r=1.46, c=1.48, go=3.2, far=.3, w=.44)
    # the back of the fist: the arm wound across him, then he comes round to that side and lets it go at full length
    c = dict(hp=(-.16, -.84, -.10), hips=(.02, -.34, 0), waist=(.14, -.34, .02), chest=(.34, -.52, .08), neck=(0, .44, 0), wR=((.20, -.42, .88), (-.86, .22, .46)), wL=((-.80, -.58, -.15), (-.22, .32, .92)))
    C['kB'] = act(1.85, [
        (0, P(REST, hips=(0, -.10, 0)), 'O'),
        (.22, P(c, hp=(-.12, -.68, -.06), chest=(.28, -.46, .06)), 'B'),
        (.46, c, 'I'),
        (.58, dict(hp=(.02, -.70, .14), hips=(.01, -.06, 0), waist=(.12, -.04, 0), chest=(.22, -.14, .02), neck=(0, .10, 0), wR=((.24, -.10, .96), (-.70, .18, .68)), wL=((-.70, -.60, .20), (-.10, .40, .90))), 'L'),
        (.645, P(hp=(.06, -.62, .34), hips=(0, .18, 0), waist=(.10, .14, 0), chest=(.16, .02, -.02), neck=(0, 0, 0), wR=((.56, -.06, .82), (.14, .06, .98)), wL=((-.62, -.72, -.10), (-.05, .35, .92)), fR=foot(.36, .72, yaw=.14), fL=heel(foot(.30, -.74, yaw=.35), .45)), 'O'),
        (.78, dict(hp=(.10, -.74, .36), hips=(0, .32, 0), waist=(.12, .28, 0), chest=(.22, .30, -.06), wR=((.86, -.10, .50), (.58, .0, .81))), 'O'),
        (1.06, dict(hp=(.12, -.86, .32), chest=(.30, .30, -.06), wR=((.92, -.36, .15), (.42, -.08, .90))), 'IO'),
        (1.30, dict(hp=(.08, -.76, .26), hips=(.02, .26, 0), chest=(.28, .28, -.04), wR=((.58, -.75, .30), (.08, .35, .93))), 'B'),
        (1.85, P(REST), 'B')],
        [(0, 0, 'L'), (.44, .0, 'I'), (.62, .94, 'O'), (.65, 1, 'O'), (.80, 1.03, 'L')],
        [('B', .42, .635, .74, .36, .14, .16, dict(st=.6)), ('F', .60, .76, -.70, .34, .35, .06)],
        a=.65, b=.80, r=1.32, c=1.34, go=.8, far=.3, w=.44)
    # the kick: the weight back on one leg, the knee drawn up to the chest and held; then the sole goes out with the hips behind it, and he falls into the step
    k = P(dict(ikR=0), hp=(-.22, -.52, -.14), hips=(-.06, -.02, .04), waist=(.20, .04, 0), chest=(.30, .10, 0), thR=(-1.78, 0, .12), knR=1.95, ftR=-.10, fL=foot(.30, .10, yaw=.45), wR=((.50, -.75, .10), (.0, .35, .90)), wL=((-.45, -.60, .60), (.20, .75, .60)))
    h = P(dict(ikR=0), hp=(-.16, -.32, .34), hips=(-.36, -.30, .05), waist=(.12, .10, 0), chest=(.16, .22, 0), thR=(-1.46, 0, .06), knR=.16, ftR=-.20, wR=((.60, -.75, -.30), (.20, .20, .95)), wL=((-.50, -.50, .70), (.10, .80, .55)))
    C['kK'] = act(1.80, [
        (0, P(REST, hp=(0, -.50, -.04)), 'O'),
        (.12, dict(hp=(-.10, -.66, -.06), hips=(0, .10, 0), waist=(.10, 0, 0), chest=(.26, .10, 0)), 'B'),
        (.30, P(k, hp=(-.20, -.42, -.08)), 'B'),
        (.50, k, 'I'),
        (.60, h, 'O'),
        (.70, P(h, thR=(-1.42, 0, .06), knR=.20), 'L'),
        (.84, P(dict(ikR=0), hp=(-.10, -.50, .30), hips=(-.04, -.16, .02), waist=(.14, 0, 0), chest=(.30, 0, 0), thR=(-.85, 0, .10), knR=.80, ftR=0), 'L'),
        (.94, dict(ikR=1, fR=foot(.36, .66, yaw=.14), hp=(0, -.86, .34), hips=(.06, -.24, 0), waist=(.18, 0, 0), chest=(.46, -.10, 0)), 'O'),
        (1.14, dict(hp=(0, -1.0, .36), chest=(.56, -.12, 0)), 'IO'),
        (1.32, dict(hp=(0, -.80, .28), chest=(.42, -.06, 0)), 'B'),
        (1.80, P(REST, fR=foot(.36, .46, yaw=.2), fL=foot(.36, -.46, yaw=.3)), 'B')],
        [(0, 0, 'L'), (.48, .0, 'I'), (.58, .96, 'O'), (.60, 1, 'O'), (.72, 1.0, 'L'), (.94, 1.45, 'L')],
        [('B', .10, .82, 0, 0, 0, 0, dict(fk=1)), ('B', .82, .94, .62, .34, .14, .06, dict(st=.8))], gaze=False, a=.60, b=.72, r=1.32, c=1.34, go=.5, far=9, w=.50)
    return C


EW = [(0, 0), (.05, .03), (.10, .17), (.16, .42), (.22, .66), (.28, .84), (.34, .95), (.40, .995), (.46, 1)]      # how much of the way is behind him; the game moves the body by it


def ew(t):
    for (a, u), (b, v) in zip(EW, EW[1:]):
        if t <= b: return u + (v - u) * (t - a) / (b - a)
    return 1.0


def dodge(hv):
    C = {}; D = 2.9 if hv else 3.7; m = .8 if hv else 1.0
    G = dict(shR=(-.45, 0, .28), elR=-.9, shL=(-.45, 0, .28), elL=-.9) if hv else dict(wR=((.42, -.72, .55), (-.15, .60, .80)), wL=((-.42, -.72, .55), (.15, .60, .80)))
    def W(ov): return ov if not hv else {k: ((min(.24 if k == 'chest' else .12, max(v[0], .03)), v[1] * .5, v[2] * .45) if k in ('waist', 'chest') else v) for k, v in ov.items() if k[0] != 'w' or k == 'waist'}
    def mk(ax, sg, keys):
        """keys: t, pose, (R: world place along the way, other axis, lift, pitch, yaw), L. ax: 0 to the side (x), 1 along z"""
        out = []
        for t, ov, r, l, e in keys:
            o = W(ov)
            for S, q, f in (('R', 1, r), ('L', -1, l)):
                a, b, y, p, yw = f; a -= sg * ew(t) * D
                o['f' + S] = foot(q * a, b, p, yw, y) if ax == 0 else foot(b, a, p, yw, y)
            out.append((t, o, e))
        return out
    K = lambda dur, keys: clip(dur, world_arms(keys), hold=True, gaze=True, lag={'el': .02, 'chest': -.01})
    # to side R: pushed off by the other leg, the trunk low over the way he goes, slipping under; the leg in front takes him, the other one is drawn after
    C['evS'] = K(.46, mk(0, 1, [
        (0, P(G, hp=(0, -.50, .02), hips=(0, 0, 0), waist=(.08, 0, 0), chest=(.18, 0, 0)), (.38, .30, 0, 0, .2), (-.38, -.30, 0, 0, .2), 'O'),
        (.07, P(G, hp=(.14, -.86, .02), hips=(.04, 0, -.06), waist=(.16, 0, -.08), chest=(.34, 0, -.12)), (.85, .30, .16, 0, .2), (-.38, -.30, 0, .15, .2), 'B'),
        (.13, P(G, hp=(.14, -.80, .02), chest=(.36, 0, -.12)), (.30 + .52 * D, .28, .24, 0, .2), (-.30 + .05 * D, -.30, .05, .5, .2), 'B'),
        (.22, P(G, hp=(0, -.84, .02), hips=(.04, 0, 0), waist=(.16, 0, 0), chest=(.38, 0, 0)), (.55 + D, .26, .05, 0, .2), (-.48 + .55 * D, -.28, .22, .3, .2), 'B'),
        (.27, P(G, hp=(-.04, -.94, .02), hips=(.04, 0, .05), waist=(.14, 0, .05), chest=(.34, 0, .08)), (.55 + D, .26, 0, 0, .2), (-.44 + .80 * D, -.28, .14, .15, .2), 'B'),
        (.35, P(G, hp=(.04, -.90, .02), chest=(.30, 0, .05)), (.55 + D, .26, 0, 0, .2), (-.45 + D, -.30, 0, 0, .2), 'B'),
        (.46, P(G, hp=(.06, -.62, .02), hips=(0, 0, 0), waist=(.08, 0, 0), chest=(.20, 0, 0)), (.55 + D, .26, 0, 0, .2), (-.45 + D, -.30, 0, 0, .2), 'B')]))
    # ahead: under it, the chest down on the thigh, one long flat stride off the leg behind
    C['evF'] = K(.46, mk(1, 1, [
        (0, P(G, hp=(0, -.50, .02), hips=(0, 0, 0), waist=(.08, 0, 0), chest=(.18, 0, 0)), (.36, .36, 0, 0, .15), (-.36, .36, 0, .2, .2), 'O'),
        (.07, P(G, hp=(0, -.92, .14), hips=(.16, 0, 0), waist=(.24, 0, 0), chest=(.50, 0, 0), neck=(-.2, 0, 0)), (.75, .36, .18, 0, .1), (-.36, .36, 0, .6, .2), 'B'),
        (.13, P(G, hp=(0, -.92, .14), hips=(.20, 0, 0), chest=(.58, 0, 0)), (.45 + .55 * D, .36, .22, -.1, .1), (-.38 + .06 * D, .36, .06, .8, .2), 'B'),
        (.22, P(G, hp=(0, -1.02, .10), hips=(.20, 0, 0), waist=(.24, 0, 0), chest=(.60, 0, 0)), (.64 + D, .36, .04, -.05, .1), (-.95 + .66 * D, .34, .18, .7, .2), 'B'),
        (.27, P(G, hp=(0, -1.06, .06), hips=(.14, 0, 0), chest=(.54, 0, 0)), (.64 + D, .36, 0, 0, .1), (-.75 + .82 * D, .34, .10, .6, .2), 'B'),
        (.35, P(G, hp=(0, -.98, .06), hips=(.08, 0, 0), waist=(.18, 0, 0), chest=(.42, 0, 0)), (.64 + D, .36, 0, 0, .1), (-.58 + D, .36, 0, .4, .2), 'B'),
        (.46, P(G, hp=(0, -.66, .06), hips=(0, 0, 0), waist=(.10, 0, 0), chest=(.24, 0, 0), neck=(-.05, 0, 0)), (.64 + D, .36, 0, 0, .1), (-.58 + D, .36, 0, .3, .2), 'B')]))
    # off it: a flat hop away, folded forward over the knees, eyes on him
    C['evB'] = K(.46, mk(1, -1, [
        (0, P(G, hp=(0, -.50, .02), hips=(0, 0, 0), waist=(.08, 0, 0), chest=(.18, 0, 0)), (.36, .36, 0, 0, .15), (-.36, .36, 0, .2, .2), 'O'),
        (.07, P(G, hp=(0, -.90, -.06), hips=(.12, 0, 0), waist=(.18, 0, 0), chest=(.40, 0, 0), neck=(-.15, 0, 0)), (.36, .36, 0, .1, .15), (-.75, .36, .14, .3, .2), 'B'),
        (.13, P(G, hp=(0, -.72, -.06), hips=(.16, 0, 0), chest=(.46, 0, 0)), (.30 - .06 * D, .36, .08, .5, .15), (-.55 - .52 * D, .36, .20, .4, .2), 'B'),
        (.22, P(G, hp=(0, -.80, -.02), hips=(.16, 0, 0), waist=(.20, 0, 0), chest=(.48, 0, 0)), (.82 - .68 * D, .36, .18, .2, .15), (-.66 - D, .36, .05, .5, .25), 'B'),
        (.27, P(G, hp=(0, -.96, .02), chest=(.48, 0, 0)), (.72 - .84 * D, .36, .08, .05, .15), (-.66 - D, .36, 0, .45, .25), 'B'),
        (.35, P(G, hp=(0, -.94, .02), hips=(.10, 0, 0), waist=(.16, 0, 0), chest=(.38, 0, 0)), (.50 - D, .36, 0, 0, .15), (-.66 - D, .36, 0, .35, .25), 'B'),
        (.46, P(G, hp=(0, -.64, .02), hips=(0, 0, 0), waist=(.10, 0, 0), chest=(.22, 0, 0), neck=(-.05, 0, 0)), (.50 - D, .36, 0, 0, .15), (-.66 - D, .36, 0, .3, .25), 'B')]))
    return C
