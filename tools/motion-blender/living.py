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
    # Chugo: easy and sure of himself, chest open, one foot ahead
    speed=dict(dur=9.6, br=3, w=[(0, .9), (3.4, .9), (4.7, -.85), (8.2, -.85)], look=[(0, 0, 0), (1.0, 0, 0), (1.7, .34, .03), (3.2, .34, .03), (4.4, -.12, 0), (5.6, -.12, 0), (6.3, -.38, -.04), (7.7, -.38, -.04), (8.8, 0, 0)],
               fR=(.10, -.16, .30), fL=(.30, .24, .42), dip=.075, sway=(.13, .24), tilt=.085, fwd=.03, waist=(-.01, .02), chest=(-.04, .07), counter=.11, breath=.024, lift=.02, turn=.09, bend=.10,
               R=((.18, -1, -.06), (.11, -1, .28)), L=((.21, -1, .05), (.02, -1, .46)), swing=.06, tw=.5, ym=.05),
    # mass-production units: heavier on their feet, shoulders forward, arms loose in front, quick looks
    g=dict(dur=8.4, br=3, w=[(0, -.9), (2.9, -.9), (3.9, .9), (7.4, .9)], look=[(0, 0, .02), (.7, 0, .02), (1.1, -.36, .02), (2.3, -.36, .02), (2.8, .16, .05), (4.4, .16, .05), (4.8, .40, 0), (6.3, .40, 0), (6.9, 0, .02)],
           fR=(.32, .22, .46), fL=(.11, -.17, .30), dip=.10, sway=(.25, .13), tilt=.085, fwd=.05, waist=(.05, -.02), chest=(.09, -.07), counter=.11, breath=.026, lift=.02, turn=.09, bend=.12,
           R=((.27, -1, .12), (.0, -1, .56)), L=((.29, -1, -.04), (.15, -1, .30)), swing=.07),
    # Slabshot: a tower that shifts its mass slowly, legs wide, arms heavy
    mixer=dict(dur=11.0, br=3, w=[(0, .9), (3.8, .9), (5.6, -.9), (9.2, -.9)], look=[(0, 0, 0), (1.4, 0, 0), (2.4, .26, .02), (4.0, .26, .02), (5.8, -.05, .04), (7.0, -.05, .04), (8.0, -.28, 0), (9.6, -.28, 0)],
               fR=(.20, -.16, .30), fL=(.34, .22, .36), dip=.10, sway=(.14, .20), tilt=.05, fwd=.03, waist=(.0, .0), chest=(.045, .06), counter=.055, breath=.032, lift=.025, turn=.05, bend=.10,
               R=((.23, -1, .0), (.17, -1, .28)), L=((.27, -1, .08), (.10, -1, .46)), swing=.04, tw=.35),
)
# an enemy near: knees soft, one foot ahead, forearms up a little and never quite still
READY = dict(
    speed=dict(dur=5.6, br=3, w=[(0, .5), (1.6, .5), (2.4, -.55), (4.6, -.55)], look=[(0, 0, .02), (5, 0, .02)],
               fR=(.24, -.34, .46), fL=(.18, .32, .12), dip=.20, sway=(.10, .10), bend=.04, tilt=.03, fwd=.04, waist=(.03, .06), chest=(.05, .10), counter=.04, breath=.022, lift=.02, turn=.05,
               R=((.30, -1, -.12), (.02, -.72, .70)), L=((.30, -1, .20), (-.02, -.50, .86)), swing=.07, ym=.16),
    g=dict(dur=5.0, br=3, w=[(0, -.5), (1.3, -.5), (2.1, .55), (4.0, .55)], look=[(0, 0, .02), (4, 0, .02)],
           fR=(.18, .30, .14), fL=(.26, -.32, .46), dip=.22, sway=(.12, .12), bend=.04, tilt=.03, fwd=.05, waist=(.06, -.05), chest=(.10, -.08), counter=.04, breath=.025, lift=.02, turn=.05,
           R=((.34, -1, .16), (.0, -.62, .78)), L=((.34, -1, -.08), (.02, -.80, .60)), swing=.08),
)
# Chugo with both blades out: the same stand, the forearms a little up and out, points low in front of the feet
BLADES = P(BODY['speed'], R=((.42, -1, -.08), (.42, -1, .42)), L=((.42, -1, .06), (.42, -1, .50)), swing=.03, bend=.03)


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
        keys.append((t, P(arms, hp=(b['sway'][0 if w > 0 else 1] * w, -b['dip'] + .025 * mid + .006 * br, b['fwd'] - .02 * w * (1 if b['fL'][1] > b['fR'][1] else -1)),
                          hips=(0, b['turn'] * w, b['tilt'] * w), waist=(b['waist'][0] - .004 * br, b['waist'][1], -b['counter'] * .45 * wl),
                          chest=(b['chest'][0] - b['breath'] * br, hy - b['turn'] * .7 * wl, -b['counter'] * wl),
                          neck=(-.5 * (b['waist'][0] + b['chest'][0]) + b['breath'] * .5 * bl, yaw * .30, .02 * wl),
                          head=(pit - .35 * (b['waist'][0] + b['chest'][0]), yaw * .62 - b['chest'][1] * .6, .035 * wl - yaw * .05),
                          fR=foot(b['fR'][0], b['fR'][1], yaw=b['fR'][2]), fL=foot(b['fL'][0], b['fL'][1], yaw=b['fL'][2]), _nog=1), 'B'))
    c = clip(D, keys, loop=True, mirror=False, gaze=False, head=False); c['n'] = n
    return c


def make(hv, ty):
    if hv: a = alive(BODY['mixer'], 52); return dict(idle=a, fight=a)
    if ty == 'speed': return dict(idle=alive(BODY['speed']), fight=alive(READY['speed'], 36), idleB=alive(BLADES))
    return dict(idle=alive(BODY['g'], 44), fight=alive(READY['g'], 32))
