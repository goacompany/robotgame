# Standing like something alive (V421): idle, fight and the stance with the blades out.
# The weight rests on one leg, the free knee gives, the pelvis drops on that side and the shoulders tilt against it; the arms hang from their own
# weight, bent a little and never the same on both sides. Over the loop the weight goes over to the other leg, the trunk breathes, the head
# looks round and rests on what it sees. The feet stay where they are.
# Every body has a table: numbers are the pose, functions below move it. bake.py keys the result on the rig (IK holds the soles to the ground).
import math
from clips import P, aim, foot, clip

S01 = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * x * (x * (6 * x - 15) + 10)


def track(K, dur):
    """K = [(t, value), ...]: rests on every value and passes over smoothly; (t0, a), (t1, a), (t2, b) ... round the loop"""
    def f(t):
        t %= dur
        for (a, x), (b, y) in zip(K, K[1:] + [(K[0][0] + dur, K[0][1])]):
            for q in (t, t + dur):
                if a <= q <= b: return x + (y - x) * S01((q - a) / (b - a))
        return K[0][1]
    return f


def mix(a, b, w): return tuple(x + (y - x) * w for x, y in zip(a, b))


# w: which leg carries (+1 right, -1 left), sway: how far the hips go over to it (right, left). tw, ym: share of the upper arm's turn about itself and its most (his shoulder mounts and bonnet leave little room). bend: the arm on the free side is bent more. look: (yaw, pitch) of the head. br: breaths in the loop
BODY = dict(
    # Chugo: upright and sure of himself, chest open, feet well apart, arms ready beside him
    speed=dict(dur=9.6, br=3, w=[(0, .45), (3.4, .45), (4.9, -.45), (8.2, -.45)], look=[(0, 0, .03), (1.6, 0, .03), (2.5, .24, .04), (3.9, .24, .04), (5.0, 0, .03), (6.0, 0, .03), (6.8, -.24, .02), (8.0, -.24, .02), (9.0, 0, .03)],
               fR=(.38, -.22, .42), fL=(.38, .24, .32), dip=.23, sway=(.09, .09), tilt=.015, fwd=.04, waist=(.0, .0), chest=(-.05, .0), counter=.015, breath=.030, lift=.03, turn=.03, bend=.05,
               R=((.40, -1, -.12), (.10, -1, .62)), L=((.40, -1, -.04), (.08, -1, .72)), swing=.05, tw=.5, ym=.05),
    # mass-production units: lower and broader, shoulders forward, fists in front of the hips
    g=dict(dur=8.4, br=3, w=[(0, -.45), (2.9, -.45), (4.1, .45), (7.4, .45)], look=[(0, 0, .05), (1.2, 0, .05), (1.7, -.26, .05), (2.9, -.26, .05), (3.7, 0, .06), (4.9, 0, .06), (5.4, .26, .04), (6.6, .26, .04), (7.3, 0, .05)],
           fR=(.38, .26, .32), fL=(.38, -.22, .44), dip=.26, sway=(.09, .09), tilt=.015, fwd=.05, waist=(.04, .0), chest=(.07, .0), counter=.015, breath=.032, lift=.03, turn=.03, bend=.06,
           R=((.46, -1, .02), (.02, -.92, .80)), L=((.46, -1, -.10), (.06, -1, .66)), swing=.06),
    # Slabshot: a tower on wide legs, the arms heavy and held off the body
    mixer=dict(dur=11.0, br=3, w=[(0, .45), (3.8, .45), (5.8, -.45), (9.2, -.45)], look=[(0, 0, .03), (1.8, 0, .03), (2.8, .20, .04), (4.4, .20, .04), (5.8, 0, .04), (7.0, 0, .04), (8.0, -.20, .02), (9.4, -.20, .02), (10.4, 0, .03)],
               fR=(.42, -.20, .38), fL=(.42, .22, .32), dip=.16, sway=(.08, .08), tilt=.01, fwd=.03, waist=(.0, .0), chest=(.03, .0), counter=.01, breath=.038, lift=.03, turn=.02, bend=.06,
               R=((.27, -1, .07), (.14, -1, .52)), L=((.30, -1, .04), (.12, -1, .58)), swing=.03, tw=.35),
)
# an enemy near: knees soft, one foot ahead, forearms up and never quite still
READY = dict(
    speed=dict(dur=5.6, br=3, w=[(0, .5), (1.6, .5), (2.4, -.5), (4.6, -.5)], look=[(0, 0, .02), (5, 0, .02)],
               fR=(.32, -.34, .46), fL=(.28, .32, .16), dip=.28, sway=(.09, .09), bend=.04, tilt=.01, fwd=.04, waist=(.03, .02), chest=(.05, .04), counter=.01, breath=.024, lift=.02, turn=.03,
               R=((.34, -1, -.10), (.02, -.72, .74)), L=((.34, -1, .16), (-.02, -.56, .86)), swing=.07, ym=.16),
    g=dict(dur=5.0, br=3, w=[(0, -.5), (1.3, -.5), (2.1, .5), (4.0, .5)], look=[(0, 0, .02), (4, 0, .02)],
           fR=(.28, .32, .18), fL=(.32, -.32, .46), dip=.30, sway=(.09, .09), bend=.04, tilt=.01, fwd=.05, waist=(.06, -.02), chest=(.10, -.03), counter=.01, breath=.027, lift=.02, turn=.03,
           R=((.38, -1, .12), (.0, -.62, .82)), L=((.38, -1, -.08), (.02, -.76, .66)), swing=.08),
)
# Chugo with both blades out: the same stand, the forearms a little up and out, points low in front of the feet
BLADES = P(BODY['speed'], R=((.50, -1, -.10), (.46, -1, .46)), L=((.50, -1, -.02), (.46, -1, .54)), swing=.03, bend=.03)


def alive(b, n=48):
    D = b['dur']; W = track(b['w'], D); LY = track([(t, y) for t, y, _ in b['look']], D); LP = track([(t, p) for t, _, p in b['look']], D); keys = []
    nk = int(round(D * 5))
    for i in range(nk + 1):
        t = D * i / nk; w = W(t); wl = W(t - .22); br = .5 - .5 * math.cos(2 * math.pi * b['br'] * t / D); bl = .5 - .5 * math.cos(2 * math.pi * b['br'] * (t - .18) / D)
        yaw = LY(t); pit = LP(t); mid = 1 - w * w                       # over the middle both legs carry: the body comes up a little
        sw = b['swing'] * (W(t - .35) - W(t + .15))                     # arms trail behind the shift
        arms = {}
        for S, q in (('R', 1), ('L', -1)):
            u, f = b[S]; o = -q * .025 * wl
            arms.update(aim(S, (u[0] + o + .012 * bl, u[1], u[2] + q * .03 * wl + sw), (f[0] + o * .5, f[1], f[2] + .02 * bl + sw * 1.5 - q * b['bend'] * wl)))
            x, y, z = arms['sh' + S]; arms['sh' + S] = (x, max(-b.get('ym', 9), min(b.get('ym', 9), y * b.get('tw', 1))), z + b['lift'] * bl)
        hy = b['chest'][1] + yaw * .10
        keys.append((t, P(arms, hp=(b['sway'][0 if w > 0 else 1] * w, -b['dip'] + .025 * mid + .022 * br, b['fwd'] - .02 * w * (1 if b['fL'][1] > b['fR'][1] else -1)),
                          hips=(0, b['turn'] * w, b['tilt'] * w), waist=(b['waist'][0] - .004 * br, b['waist'][1], -b['counter'] * .45 * wl),
                          chest=(b['chest'][0] - b['breath'] * br, hy - b['turn'] * .7 * wl, -b['counter'] * wl),
                          neck=(-.5 * (b['waist'][0] + b['chest'][0]) + b['breath'] * .5 * bl, yaw * .30, .02 * wl),
                          head=(pit - .35 * (b['waist'][0] + b['chest'][0]), yaw * .62 - b['chest'][1] * .6, .035 * wl - yaw * .05),
                          fR=foot(b['fR'][0], b['fR'][1], yaw=b['fR'][2]), fL=foot(b['fL'][0], b['fL'][1], yaw=b['fL'][2]), _nog=1), 'B'))
    c = clip(D, keys, loop=True, mirror=False, gaze=False, head=False); c['n'] = n
    return c


def down(b, d=.14):
    """the same stand with the knees given way under the weight, feet where they are: one picture, mixed in as a change of shape ends (landDip in src/19).
    Slabshot's ankles give only .3: with his knees bent further he would stand on his toes"""
    c = alive(P(b, dip=b['dip'] + d, fwd=b['fwd'] - .02, waist=(b['waist'][0] + .06, b['waist'][1]), chest=(b['chest'][0] + .04, b['chest'][1]), lift=b['lift'] + .06,
                R=((b['R'][0][0], -1, b['R'][0][2] + .05), b['R'][1]), L=((b['L'][0][0], -1, b['L'][0][2] + .05), b['L'][1])), 1); return c


def make(hv, ty):
    if hv: a = alive(BODY['mixer'], 52); return dict(idle=a, fight=a, idleD=down(BODY['mixer'], .05))
    if ty == 'speed': return dict(idle=alive(BODY['speed']), fight=alive(READY['speed'], 36), idleB=alive(BLADES), idleD=down(BODY['speed']), fightD=down(READY['speed']))
    return dict(idle=alive(BODY['g'], 44), fight=alive(READY['g'], 32), idleD=down(BODY['g']), fightD=down(READY['g']))
