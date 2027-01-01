# What a robot does about a blow (V467): one set per body, NOT per pair of robots. An attack only says from which side it comes and how (side, dn, up, push, low: src/18c3-answers.js);
# every robot that is hit, guards or strikes back takes the clip of its own body. A new robot brings its own blows with those tags and uses these, or brings a set of its own.
# Side R is the one that is struck. rt = way of the body (minus: back), steps as in combat.py.
#   rS cut from the side   rP kick into the chest   rL leg swept from under him   (rD from above and rU from below are vB1 and vB2 of combat.py)
#   bS guard to the side   bU guard against a blow from below, Slabshot only   (.16 s: the blow lands)   vBk own blade thrown back by a guard
#   cA, cB the strikes back: a Force hooks with the other arm or kicks him off, Slabshot shoves with both shields (cM)
import math
from clips import P, foot, heel
from combat import act, REST, WIDE_R


def answers(hv):
    C = {}; q = .6 if hv else 1.0; Z = .45 if hv else 1.0
    y = lambda v: v * q
    S = dict(hp=(0, -.34, 0), hips=(0, .1, 0), waist=(.06, .02, 0), chest=(.14, .05, 0), shR=(-.9, 0, .35), elR=-1.5, shL=(-.9, 0, .35), elL=-1.5, fR=foot(.4, .46, yaw=.25), fL=foot(.4, -.42, yaw=.2))
    if hv: S.update(shR=(-.5, 0, .30), elR=-.9, shL=(-.5, 0, .30), elL=-.9)
    def A(keys):     # Slabshot: the arms clear of the chute behind the shoulders and of the cab before them, the back never hollow
        def f(ov):
            o = {}
            for b, v in ov.items():
                if b[:2] == 'sh': v = (max(-.85, min(v[0], -.24)), v[1] * .5, max(.16, min(v[2], .34)))
                elif b[:2] == 'el': v = max(v, -1.0)
                elif b in ('waist', 'chest'): v = (max(v[0], .03), v[1], v[2] * Z)
                o[b] = v
            return o
        return [(t, f(ov), e) for t, ov, e in keys] if hv else keys
    # the cut goes through him from side R to side L: the trunk is torn round and over the other leg, the head comes late, the near arm is left behind, then both hang; the foot behind goes out wide and catches him
    C['rS'] = act(.86, A([
        (0, S, 'O'),
        (.05, dict(hp=(-.12, -.34, -.10), hips=(0, y(-.06), .03), waist=(.04, y(-.18), .07), chest=(.08, y(-.50), .17), neck=(.02, y(.36), -.16), shR=(.10, 0, .55), elR=-1.15, shL=(.10, 0, .55), elL=-.9), 'O'),
        (.15, dict(hp=(-.28, -.60, -.20), hips=(.02, y(-.24), .05), waist=(.12, y(-.26), .10), chest=(.28, y(-.70), .18), neck=(.18, y(-.10), .10), shR=(.05, 0, .50), elR=-1.25, shL=(.25, 0, .62), elL=-.75), 'B'),
        (.31, dict(hp=(-.22, -.76, -.20), hips=(.03, y(-.20), .03), waist=(.18, y(-.18), .05), chest=(.42, y(-.50), .08), neck=(.14, y(-.06), .04), shR=(-.45, 0, .38), elR=-1.3, shL=(-.10, 0, .46), elL=-1.05), 'IO'),
        (.52, dict(hp=(-.08, -.58, -.10), hips=(.01, y(-.02), 0), waist=(.12, y(-.04), 0), chest=(.28, y(-.14), .02), neck=(.0, 0, 0), shR=(-.9, 0, .32), elR=-1.3, shL=(-.6, 0, .38), elL=-1.3), 'B'),
        (.86, S, 'B')]),
        [(0, 0, 'O'), (.26, -.50, 'B'), (.40, -.54, 'L')],
        [('B', .03, .22, -.62, .52, .44, .10, dict(st=.3))], lag={'el': .03, 'sh': .012}, gaze=False, r=.50)
    # the foot in his chest: he folds round it, arms and head fly forward; then he is upright, off balance, two steps back, and catches himself deep
    C['rP'] = act(1.02, A([
        (0, S, 'O'),
        (.05, dict(hp=(0, -.38, -.40), hips=(.12, y(.04), 0), waist=(.28, 0, 0), chest=(.42, y(.06), 0), neck=(-.10, 0, 0), shR=(-1.25, 0, .30), elR=-.45, shL=(-1.35, 0, .26), elL=-.40), 'O'),
        (.15, dict(hp=(0, -.46, -.52), hips=(.06, y(.06), 0), waist=(.16, 0, 0), chest=(.26, y(.10), .03), neck=(.16, 0, 0), shR=(-1.05, 0, .62), elR=-.35, shL=(-.95, 0, .70), elL=-.45), 'B'),
        (.30, dict(hp=(0, -.38, -.34), hips=(-.05, y(.12), .03), waist=(-.04, y(.06), 0), chest=(-.08, y(.18), .05), neck=(-.04, 0, 0), shR=(-.45, 0, 1.0), elR=-.6, shL=(-.55, 0, .9), elL=-.7), 'IO'),
        (.47, dict(hp=(0, -.80, -.14), hips=(.05, y(.10), 0), waist=(.18, 0, 0), chest=(.40, y(.12), 0), neck=(-.10, 0, 0), shR=(-.55, 0, .62), elR=-1.0, shL=(-.70, 0, .58), elL=-1.1), 'O'),
        (.66, dict(hp=(0, -.66, -.06), chest=(.32, y(.08), 0), waist=(.14, 0, 0), shR=(-.8, 0, .42), elR=-1.3, shL=(-.85, 0, .42), elL=-1.35), 'B'),
        (1.02, S, 'B')]),
        [(0, 0, 'O'), (.22, -.95, 'L'), (.46, -1.55, 'O'), (.6, -1.6, 'L')],
        [('B', .02, .18, -.62, .36, .30, .12, dict(st=.3)), ('F', .17, .36, -.58, .40, .36, .16, dict(st=.5)), ('B', .36, .50, .48, .34, .16, .08)], lag={'el': .03, 'sh': .012}, gaze=False, r=.62)
    # the leg of side R is swept from under him: the pelvis drops to that side, the trunk comes forward over it, one arm reaches down, the other flies up; he gets the foot back under him
    C['rL'] = act(1.0, A([
        (0, S, 'O'),
        (.06, dict(hp=(.06, -.52, .02), hips=(.05, y(.14), -.07), waist=(.12, y(.10), -.06), chest=(.26, y(.18), -.10), neck=(-.12, 0, .08), shR=(-.7, 0, .7), elR=-.8, shL=(-.5, 0, .95), elL=-.7), 'O'),
        (.20, dict(hp=(.14, -1.02 if not hv else -.70, .06), hips=(.12, y(.20), -.12 * Z), waist=(.24, y(.12), -.08), chest=(.50, y(.20), -.14), neck=(-.24, 0, .10), shR=(-.85, 0, .50), elR=-.45, shL=(-.35, 0, 1.20), elL=-.55), 'B'),
        (.38, dict(hp=(.10, -1.0 if not hv else -.68, .02), chest=(.50, y(.14), -.08), shL=(-.45, 0, .95), elL=-.8), 'IO'),
        (.60, dict(hp=(.02, -.66, 0), hips=(.03, y(.10), 0), waist=(.12, y(.04), 0), chest=(.30, y(.08), 0), neck=(-.10, 0, 0), shR=(-.85, 0, .38), elR=-1.2, shL=(-.75, 0, .45), elL=-1.2), 'B'),
        (1.0, S, 'B')]),
        [(0, 0, 'O'), (.22, -.14, 'B'), (.44, -.30, 'L')],
        [('F', .0, .15, .02, .10, .10, .20), ('F', .27, .44, .50, .36, .20, .12, dict(st=.3))], lag={'el': .03, 'sh': .012}, gaze=False, r=.60)
    # guards. The arm of the struck side goes up before him, the other hand holds it; the blow drives him back on both soles, the knees and the elbows give
    if hv:
        g = dict(shR=(-.51, .035, .16), elR=-1.0, shL=(-.51, .035, .16), elL=-1.0)
        lo = dict(fR=foot(.50, .62, yaw=.24), fL=foot(.50, -.62, yaw=.34))
        C['bS'] = act(.72, [(0, P(S, g), 'O'),
            (.13, P(g, lo, hp=(.06, -.52, .04), hips=(.02, -.14, 0), waist=(.06, -.10, 0), chest=(.10, -.20, -.03)), 'I'),
            (.16, dict(hp=(.06, -.52, .04)), 'O'),
            (.21, dict(hp=(-.08, -.70, -.18), hips=(.01, .02, .02), waist=(.10, .04, .02), chest=(.26, .04, .04)), 'B'),
            (.38, dict(hp=(-.06, -.66, -.16), chest=(.24, .0, .02)), 'IO'), (.72, P(S, g), 'B')],
            [(0, 0, 'L'), (.16, 0, 'O'), (.38, -.42, 'L')], [('B', .01, .13, -.66, .40, .36, .05, dict(st=.3))], gaze=False, r=.50, slide=[.16, .40])
        C['bU'] = act(.72, [(0, P(S, g), 'O'),
            (.13, P(g, lo, hp=(0, -.80, .12), hips=(.08, 0, 0), waist=(.16, 0, 0), chest=(.34, 0, 0)), 'I'),
            (.16, dict(hp=(0, -.80, .12)), 'O'),
            (.22, dict(hp=(0, -.34, -.22), hips=(0, 0, 0), waist=(.04, 0, 0), chest=(.06, 0, 0)), 'B'),
            (.42, dict(hp=(0, -.60, -.14), waist=(.10, 0, 0), chest=(.22, 0, 0)), 'B'), (.72, P(S, g), 'B')],
            [(0, 0, 'L'), (.16, 0, 'O'), (.38, -.42, 'L')], [('B', .01, .13, -.66, .40, .36, .05, dict(st=.3))], gaze=False, r=.50, slide=[.16, .40])
    else:
        lo = dict(fR=foot(.40, .62, yaw=.16), fL=foot(.42, -.66, yaw=.36))
        C['bS'] = act(.74, [(0, S, 'O'),
            (.13, P(lo, hp=(.06, -.58, .16), hips=(.03, -.16, 0), waist=(.08, -.14, 0), chest=(.16, -.26, -.03), neck=(.06, .10, 0), wR=((.20, -.38, .90), (.04, .97, .22)), wL=((-.10, -.52, .85), (.62, .74, .25))), 'I'),
            (.16, dict(hp=(.06, -.58, .16)), 'O'),
            (.21, dict(hp=(-.12, -.82, -.20), hips=(.01, .06, .02), waist=(.12, .06, .03), chest=(.28, .10, .05), neck=(.08, -.06, 0), wR=((.22, -.52, .82), (-.16, .97, -.02)), wL=((-.12, -.62, .78), (.66, .74, .05))), 'B'),
            (.38, dict(hp=(-.10, -.76, -.16), chest=(.26, .06, .03)), 'IO'), (.74, S, 'B')],
            [(0, 0, 'L'), (.16, 0, 'O'), (.38, -.52, 'L')], [('B', .01, .13, -.70, .42, .36, .05, dict(st=.3))], gaze=False, r=.52, slide=[.16, .40])
        # his own blade comes back at him: arms thrown up and out, the shoulder after them, one step back to stand again
        C['vBk'] = act(.90, [(0, S, 'O'),
            (.06, dict(hp=(.02, -.34, -.20), hips=(-.02, .14, 0), waist=(-.04, .18, 0), chest=(-.06, .42, -.04), neck=(.10, -.24, 0), shR=(-.95, 0, 1.02), elR=-.95, shL=(.10, 0, .60), elL=-1.2), 'O'),
            (.17, dict(hp=(.02, -.50, -.28), chest=(.04, .50, -.05), waist=(.04, .22, 0), shR=(-.45, 0, 1.15), elR=-.80, shL=(.28, 0, .55), elL=-1.35), 'B'),
            (.40, dict(hp=(0, -.66, -.22), hips=(.02, .16, 0), waist=(.12, .10, 0), chest=(.24, .24, 0), neck=(0, -.10, 0), shR=(-.20, 0, 1.0), elR=-1.0, shL=(.28, 0, .52), elL=-1.45), 'IO'),
            (.56, dict(hp=(0, -.62, -.16), chest=(.22, .18, 0), shR=(-.35, 0, .80), elR=-1.2, shL=(.05, 0, .48), elL=-1.45), 'L'),
            (.90, S, 'B')],
            [(0, 0, 'O'), (.24, -.60, 'B'), (.36, -.64, 'L')],
            [('B', .03, .22, -.62, .40, .38, .12, dict(st=.3))], lag={'el': .03, 'sh': .012}, gaze=False, r=.58)
    # the strikes back
    if hv:
        g = lambda x, z, e: dict(shR=(x, 0, z), elR=e, shL=(x, 0, z), elL=e)
        R = P(S, g(-.5, .2, -1.0))
        C['cM'] = act(1.15, [(0, P(R, hp=(-.04, -.62, -.14), waist=(.10, 0, 0), chest=(.24, 0, 0)), 'O'),
            (.16, P(g(-.42, .18, -1.05), hp=(0, -.84, -.34), hips=(.04, .16, 0), waist=(.08, .08, 0), chest=(.16, .10, 0)), 'I'),
            (.30, P(g(-.92, .18, -.52), hp=(0, -.60, .46), hips=(.10, -.10, 0), waist=(.16, -.06, 0), chest=(.26, -.06, 0), fR=foot(.50, -.74, .0, .35), fL=foot(.50, .74, yaw=.16)), 'O'),
            (.46, dict(hp=(0, -.70, .52), chest=(.30, -.08, 0)), 'IO'),
            (.66, P(g(-.7, .2, -.8), hp=(0, -.60, .30), hips=(.04, .02, 0), waist=(.10, 0, 0)), 'B'), (1.15, R, 'B')],
            [(0, 0, 'O'), (.07, .02, 'IO'), (.28, .97, 'O'), (.30, 1, 'O'), (.44, 1.04, 'L')],
            [('F', .07, .28, .74, .42, .16, .16, dict(v=0, st=.6)), ('B', .05, .29, .78, .42, .16, .20, dict(v=1, st=.6))], gaze=False, a=.30, b=.54, r=.66, c=.66, go=.5, far=.8)
    else:
        C['cA'] = act(1.02, [(0, P(REST, hp=(.02, -.74, -.10), hips=(0, .14, 0), waist=(.10, .10, 0), chest=(.24, .14, 0), wR=((.30, -.75, .55), (.05, .75, .65)), wL=((-.15, -.40, .9), (.10, .95, .2))), 'O'),
            (.14, dict(hp=(.16, -.88, -.08), hips=(.02, .36, 0), waist=(.14, .32, -.04), chest=(.30, .56, -.12), wR=((.66, -.72, -.20), (.10, .30, .94)), wL=((-.45, -.25, .85), (-.30, .90, .30))), 'I'),
            (.23, dict(hp=(.02, -.66, .16), hips=(0, -.06, 0), waist=(.10, -.02, 0), chest=(.18, .0, -.04), wR=((.72, -.25, .60), (-.10, .35, .93)), wL=((-.60, -.55, .55), (-.05, .85, .5))), 'L'),
            (.29, P(WIDE_R, hp=(-.10, -.50, .42), hips=(-.01, -.36, 0), waist=(.06, -.34, .03), chest=(.12, -.46, .08), wR=((.48, .02, .88), (-.66, .34, .66)), wL=((-.45, -.80, .10), (.10, .55, .82))), 'O'),
            (.42, dict(hp=(-.16, -.54, .48), chest=(.18, -.72, .12), wR=((.06, .10, .98), (-.92, .30, .20)), wL=((-.45, -.80, -.20), (.10, .55, .82))), 'IO'),
            (.58, dict(hp=(-.12, -.58, .38), chest=(.24, -.60, .06), wR=((.10, -.45, .88), (-.70, .40, .55))), 'B'),
            (1.02, P(REST), 'B')],
            [(0, 0, 'O'), (.05, .03, 'IO'), (.26, .97, 'O'), (.29, 1, 'O'), (.42, 1.0, 'L')],
            [('F', .04, .25, .74, .36, .14, .10, dict(v=0, c=.2)), ('B', .03, .28, .78, .36, .14, .16, dict(v=1, st=.3))], a=.29, b=.48, r=.60, c=.62, go=.45, far=.8)
        K = dict(ikR=0)
        C['cB'] = act(1.10, [(0, P(REST, hp=(0, -.62, -.10), waist=(.08, 0, 0), chest=(.20, 0, 0), fR=foot(.40, -.60, yaw=.3), fL=foot(.38, .55, yaw=.2)), 'O'),
            (.10, dict(hp=(-.10, -.60, .06), hips=(0, .10, 0), chest=(.24, .10, 0)), 'O'),
            (.22, P(K, hp=(-.20, -.30, .08), hips=(-.12, -.10, .04), waist=(.16, .04, 0), chest=(.30, .10, 0), thR=(-1.62, .0, .10), knR=1.70, ftR=-.10, fL=foot(.30, .10, yaw=.45), wR=((.5, -.75, .1), (.0, .35, .9)), wL=((-.45, -.6, .6), (.2, .75, .6))), 'I'),
            (.32, P(K, hp=(-.16, -.32, .34), hips=(-.36, -.30, .05), waist=(.12, .10, 0), chest=(.16, .22, 0), thR=(-1.46, .0, .06), knR=.16, ftR=-.20, wR=((.6, -.75, -.3), (.2, .2, .95)), wL=((-.5, -.5, .7), (.1, .8, .55))), 'O'),
            (.40, P(K, hp=(-.14, -.33, .34), thR=(-1.42, .0, .06), knR=.22), 'L'),
            (.52, P(K, hp=(-.10, -.50, .30), hips=(-.04, -.16, .02), waist=(.10, 0, 0), chest=(.24, .0, 0), thR=(-.85, .0, .10), knR=.80, ftR=0), 'L'),
            (.62, dict(ikR=1, fR=foot(.36, .62, yaw=.14), hp=(0, -.66, .30), hips=(.04, -.24, 0), chest=(.30, -.10, 0)), 'O'),
            (1.10, P(REST, fR=foot(.36, .46, yaw=.2), fL=foot(.36, -.46, yaw=.3)), 'B')],
            [(0, 0, 'O'), (.06, .03, 'IO'), (.29, .97, 'O'), (.32, 1, 'O'), (.42, 1.0, 'L'), (.62, 1.45, 'L')],
            [('F', .03, .19, .30, .30, .45, .12, dict(v=1, st=.3)), ('B', .10, .50, 0, 0, 0, 0, dict(fk=1)), ('B', .50, .62, .58, .34, .14, .06, dict(st=.5))], gaze=False, a=.32, b=.60, r=.64, c=.66, go=.5, far=.5)
    return C
