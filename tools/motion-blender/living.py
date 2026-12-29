# Standing like something alive (V421): idle, fight and the stance with the blades out.
# idle: the pose before a fight: legs nearly straight and wide apart, the body turned away a little (20 to 25 degrees, never more: V432), the face to the front, fists,
# never the same on both sides. fight: from the first moment of a fight on: low, one foot ahead, fists up. Both stand on the SAME two feet (fR, fL), so that one goes
# over into the other, and a change of shape ends in either, without a foot sliding. Nothing half way between the two: that looks undecided. Over the loop the weight goes over to the other leg a little, the trunk breathes, the head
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


def mix(a, b, w): return a + (b - a) * w if isinstance(a, (int, float)) else tuple(x + (y - x) * w for x, y in zip(a, b))


# w: which leg carries (+1 right, -1 left), sway: how far the hips go over to it (right, left). tw, ym: share of the upper arm's turn about itself and its most (his shoulder mounts and bonnet leave little room). bend: the arm on the free side is bent more. look: (yaw, pitch) of the head. br: breaths in the loop
BODY = dict(
    # Chugo: one shoulder a little ahead, looking over it, the weight on the back leg, fists at the hips; the turn comes from the hips, the waist itself bends only a little
    speed=dict(dur=9.6, br=3, w=[(0, 1), (3.4, 1), (4.9, .7), (8.2, .7)], look=[(0, 0, .03), (2.6, 0, .03), (3.6, .05, .03), (5.4, .05, .03), (6.4, -.05, .03), (8.4, -.05, .03)],
               fR=(.38, -.42, .18), fL=(.40, .46, .24), dip=.21, sway=(.06, .06), tilt=.03, fwd=-.08, yaw=.30, waist=(.02, .04), chest=(.0, .07), jut=.18, chin=.12, counter=.02, breath=.026, lift=.03, turn=.0, bend=.0,
               R=((.62, -.95, -.26), (-.02, -.45, .90)), L=((.55, -1, .20), (.05, -.75, .70)), swing=.03, ym=1.0),
    # mass-production units: turned the other way, broad, both arms held off the body, the head low between the shoulders, tall on long legs
    g=dict(dur=8.4, br=3, w=[(0, 1), (2.9, 1), (4.1, .55), (7.4, .55)], look=[(0, 0, .04), (2.4, 0, .04), (3.3, -.05, .04), (4.8, -.05, .04), (5.7, .05, .04), (7.4, .05, .04)],
           fR=(.46, .46, .30), fL=(.44, -.40, .18), dip=.20, sway=(-.03, -.03), tilt=-.05, fwd=-.04, yaw=-.32, waist=(.015, -.04), chest=(.20, -.07), jut=.24, chin=.14, counter=-.045, breath=.032, lift=.03, turn=.0, bend=.0,
           R=((.85, -1, -.25), (-.04, -1, .62)), L=((.55, -1, -.12), (.04, -1, .44)), swing=.03, ym=1.0),
    # Slabshot: the same bearing on a heavy body, planted on wide legs, the shoulders with the wheels held out, heavy forearms hanging. His knees and ankles leave
    # little room (src/19: soles), so the legs stay near straight
    mixer=dict(knee=.0, dur=11.0, br=3, w=[(0, 1), (3.8, 1), (5.8, .55), (9.2, .55)], look=[(0, 0, .04), (3.0, 0, .04), (4.4, .05, .04), (6.4, .05, .04), (7.6, -.05, .03), (9.8, -.05, .03)],
               fR=(.60, -.10, .42), fL=(.50, .50, .20), dip=.165, sway=(.05, .05), tilt=.045, fwd=-.04, yaw=.25, waist=(.02, .04), chest=(.20, .07), jut=.22, chin=.10, counter=.04, breath=.038, lift=.03, turn=.0, bend=.0,
               R=((.68, -1, .06), (.12, -1, .60)), L=((.86, -1, .04), (.08, -1, .58)), swing=.03, tw=.35, ym=.35),
)
# the square stand the mass-production units are put together in at load (src/20, src/21: bonnet cut, struts, heel plates are measured in it); never seen
ASM = dict(dur=8.4, br=3, w=[(0, -.45), (2.9, -.45), (4.1, .45), (7.4, .45)], look=[(0, 0, .05), (1.2, 0, .05), (1.7, -.26, .05), (2.9, -.26, .05), (3.7, 0, .06), (4.9, 0, .06), (5.4, .26, .04), (6.6, .26, .04), (7.3, 0, .05)],
           fR=(.48, .26, .34), fL=(.42, -.22, .02), dip=.12, sway=(.05, .05), tilt=.01, fwd=.03, waist=(.0, .0), chest=(.0, .0), counter=.01, breath=.032, lift=.03, turn=.02, bend=.03,
           R=((.56, -1, -.14), (.06, -1, .46)), L=((.56, -1, -.20), (.08, -1, .40)), swing=.03)
HY = .30
# in a fight: turned a little (`yaw`: the hips; neck and head turn back), one foot well ahead, low, both fists up; Slabshot's fists stay in front of the hips, higher or further out his drums meet the chute
READY = dict(
    speed=dict(dur=5.6, br=3, w=[(0, .5), (1.6, .5), (2.4, -.5), (4.6, -.5)], look=[(0, 0, .02), (5, 0, .02)],
               fR=(.38, -.42, .18), fL=(.40, .46, .24), dip=.40, sway=(.05, .05), bend=.03, tilt=.01, fwd=.06, yaw=HY, waist=(.08, .06), chest=(.10, .06), counter=.01, breath=.024, lift=.02, turn=.03,
               R=((.52, -.85, -.22), (-.38, .32, .90)), L=((.46, -.80, .50), (.12, .30, .92)), swing=.04, ym=.6),
    g=dict(dur=5.0, br=3, w=[(0, -.5), (1.3, -.5), (2.1, .5), (4.0, .5)], look=[(0, 0, .02), (4, 0, .02)],
           fR=(.46, .46, .30), fL=(.44, -.40, .18), dip=.42, sway=(.05, .05), bend=.03, tilt=.01, fwd=.07, yaw=-HY, waist=(.10, -.06), chest=(.14, -.06), counter=.01, breath=.027, lift=.02, turn=.03,
           R=((.50, -.80, .30), (.12, .20, .95)), L=((.56, -.85, -.24), (-.36, .16, .93)), swing=.05),
    mixer=dict(knee=.0, dur=6.4, br=3, w=[(0, .5), (1.8, .5), (2.8, -.5), (5.3, -.5)], look=[(0, 0, .03), (5, 0, .03)],
               fR=(.60, -.10, .42), fL=(.50, .50, .20), dip=.21, sway=(.04, .04), tilt=.01, fwd=.0, yaw=.22, waist=(.05, .04), chest=(.24, .05), jut=.20, chin=.06, counter=.01, breath=.032, lift=.02, turn=.02, bend=.02,
               R=((.20, -1, .30), (-.05, -.20, .95)), L=((.75, -1, .22), (-.05, -.10, .95)), swing=.03, tw=.35, ym=.35),
)
# Chugo with both blades out: the stand of a fight, one blade ahead, the other drawn back and out
BLADES = P(READY['speed'], R=((.62, -.85, -.32), (.30, -.42, .60)), L=((.56, -.80, .22), (.30, -.30, .88)), swing=.03)


def alive(b, n=48):
    out = lambda y: 4 * math.tan(min(1.1, y + b.get('knee', .30)))     # the knee points where the toes point and a little further: the shin stands upright over the sole, the ankle gives only .12 sideways
    tn = b.get('yaw', 0) + b['waist'][1] + b['chest'][1]            # how far the trunk is turned away: neck and head turn back, the eyes stay on the front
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
                          hips=(0, b.get('yaw', 0) + b['turn'] * w, b['tilt'] * w), waist=(b['waist'][0] - .004 * br, b['waist'][1], -b['counter'] * .45 * wl),
                          chest=(b['chest'][0] - b['breath'] * br, hy - b['turn'] * .7 * wl, -b['counter'] * wl),
                          neck=(b.get('jut', 0) - .5 * (b['waist'][0] + b['chest'][0]) + b['breath'] * .5 * bl, yaw * .30 - .4 * tn, .02 * wl),
                          head=(b.get('chin', 0) - .6 * b.get('jut', 0) + pit - .35 * (b['waist'][0] + b['chest'][0]), yaw * .62 - .6 * tn, .035 * wl - yaw * .05),
                          fR=foot(b['fR'][0], b['fR'][1], yaw=b['fR'][2]), fL=foot(b['fL'][0], b['fL'][1], yaw=b['fL'][2]),
                          kR=out(b['fR'][2] - b.get('yaw', 0)), kL=out(b['fL'][2] + b.get('yaw', 0)), _nog=1), 'B'))
    c = clip(D, keys, loop=True, mirror=False, gaze=False, head=False); c['n'] = n
    return c


def down(b, d=.14):
    """the same stand with the knees given way under the weight, feet where they are: one picture, mixed in as a change of shape ends (landDip in src/19).
    Slabshot's ankles give only .3: with his knees bent further he would stand on his toes"""
    c = alive(P(b, dip=b['dip'] + d, fwd=b['fwd'] - .02, waist=(b['waist'][0] + .06, b['waist'][1]), chest=(b['chest'][0] + .04, b['chest'][1]), lift=b['lift'] + .06,
                R=((b['R'][0][0], -1, b['R'][0][2] + .05), b['R'][1]), L=((b['L'][0][0], -1, b['L'][0][2] + .05), b['L'][1])), 1); return c


def make(hv, ty):
    if hv: a = alive(BODY['mixer'], 52); return dict(idle=a, fight=alive(READY['mixer'], 38), idleD=down(BODY['mixer'], .05))
    b, r, m = (BODY['speed'], READY['speed'], 48) if ty == 'speed' else (BODY['g'], READY['g'], 44)
    a, f = alive(b, m), alive(r, 36 if ty == 'speed' else 32); o = dict(idle=a, fight=f, idleD=down(b, .06 if ty == 'speed' else .14))
    if ty == 'speed': o['idleB'] = alive(BLADES)
    else: o['asm'] = alive(ASM, 1)
    return o
