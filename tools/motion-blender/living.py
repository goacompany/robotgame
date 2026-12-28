# Standing like something alive (V421): idle, fight and the stance with the blades out.
# idle: legs nearly straight and wide apart, chest up, fists, never the same on both sides. fight: side on, low, one foot ahead, fists up. Nothing half
# way between the two: that looks undecided. Over the loop the weight goes over to the other leg a little, the trunk breathes, the head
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
    # Chugo: side on, one shoulder at whoever is in front, looking over it, the weight on the back leg, fists at the hips; the turn comes from the hips, the waist itself bends only a little
    speed=dict(dur=9.6, br=3, w=[(0, 1), (3.4, 1), (4.9, .7), (8.2, .7)], look=[(0, 0, .03), (1.6, 0, .03), (2.5, .24, .04), (3.9, .24, .04), (5.0, 0, .03), (6.0, 0, .03), (6.8, -.24, .02), (8.0, -.24, .02), (9.0, 0, .03)],
               fR=(.24, -.50, .26), fL=(.20, .54, .12), dip=.22, sway=(.08, .08), tilt=.03, fwd=-.12, yaw=.46, waist=(.02, .05), chest=(.0, .07), jut=.18, chin=.12, counter=.02, breath=.026, lift=.03, turn=.0, bend=.0,
               R=((.62, -.90, -.36), (-.05, -.30, .95)), L=((.46, -1, .30), (.05, -.70, .75)), swing=.03, ym=1.0),
    # mass-production units: like the soldier on the ridge, seen from below. The trunk turned away, one shoulder high with the arm held off and the forearm hanging from the elbow,
    # the other arm close, the head low between the shoulders, tall on long legs far apart (the joints were fitted to a picture)
    g=dict(dur=8.4, br=3, w=[(0, 1), (2.9, 1), (4.1, .55), (7.4, .55)], look=[(0, 0, .04), (1.2, 0, .04), (1.7, -.22, .05), (2.9, -.22, .05), (3.7, 0, .05), (4.9, 0, .05), (5.4, .22, .04), (6.6, .22, .04), (7.3, 0, .04)],
           fR=(.355, .90, .34), fL=(.53, -.30, .52), dip=.18, sway=(-.05, -.05), tilt=-.09, fwd=-.08, yaw=-.80, waist=(.015, -.04), chest=(.35, -.075), jut=.26, chin=.14, counter=-.076, breath=.032, lift=.03, turn=.0, bend=.0,
           R=((1.19, -1, .05), (-.08, -1, .66)), L=((.13, -1, .31), (.18, -1, .47)), swing=.03, ym=1.0),
    # Slabshot: the same bearing on a heavy body, turned the other way: planted on wide legs, the trunk turned so that the shoulder with the wheels comes at you, that shoulder high,
    # the arms held off the body, heavy forearms hanging. His knees and ankles leave little room (src/19: soles), so the legs stay near straight
    mixer=dict(knee=.0, dur=11.0, br=3, w=[(0, 1), (3.8, 1), (5.8, .55), (9.2, .55)], look=[(0, 0, .04), (1.8, 0, .04), (2.8, .18, .04), (4.4, .18, .04), (5.8, 0, .04), (7.0, 0, .04), (8.0, -.18, .03), (9.4, -.18, .03), (10.4, 0, .04)],
               fR=(.60, -.02, .50), fL=(.42, .62, .20), dip=.165, sway=(.058, .058), tilt=.069, fwd=-.04, yaw=.37, waist=(.02, .055), chest=(.24, .08), jut=.22, chin=.10, counter=.063, breath=.038, lift=.03, turn=.0, bend=.0,
               R=((.60, -1, .10), (.15, -1, .65)), L=((.99, -1, .0), (.067, -1, .55)), swing=.03, tw=.35, ym=.35),
)
# the square stand the mass-production units are put together in at load (src/20, src/21: bonnet cut, struts, heel plates are measured in it); never seen
ASM = dict(dur=8.4, br=3, w=[(0, -.45), (2.9, -.45), (4.1, .45), (7.4, .45)], look=[(0, 0, .05), (1.2, 0, .05), (1.7, -.26, .05), (2.9, -.26, .05), (3.7, 0, .06), (4.9, 0, .06), (5.4, .26, .04), (6.6, .26, .04), (7.3, 0, .05)],
           fR=(.48, .26, .34), fL=(.42, -.22, .02), dip=.12, sway=(.05, .05), tilt=.01, fwd=.03, waist=(.0, .0), chest=(.0, .0), counter=.01, breath=.032, lift=.03, turn=.02, bend=.03,
           R=((.56, -1, -.14), (.06, -1, .46)), L=((.56, -1, -.20), (.08, -1, .40)), swing=.03)
HY = .30
# an enemy near: side on (`yaw`: the hips; neck and head turn back), one foot well ahead, low, both fists up
READY = dict(
    speed=dict(dur=5.6, br=3, w=[(0, .5), (1.6, .5), (2.4, -.5), (4.6, -.5)], look=[(0, 0, .02), (5, 0, .02)],
               fR=(.38, -.42, .10), fL=(.44, .48, .30), dip=.40, sway=(.05, .05), bend=.03, tilt=.01, fwd=.06, yaw=HY, waist=(.08, .06), chest=(.10, .06), counter=.01, breath=.024, lift=.02, turn=.03,
               R=((.52, -.85, -.22), (-.38, .32, .90)), L=((.46, -.80, .34), (.12, .30, .92)), swing=.04, ym=.6),
    g=dict(dur=5.0, br=3, w=[(0, -.5), (1.3, -.5), (2.1, .5), (4.0, .5)], look=[(0, 0, .02), (4, 0, .02)],
           fR=(.46, .48, .30), fL=(.38, -.42, .10), dip=.42, sway=(.05, .05), bend=.03, tilt=.01, fwd=.07, yaw=-HY, waist=(.10, -.06), chest=(.14, -.06), counter=.01, breath=.027, lift=.02, turn=.03,
           R=((.50, -.80, .30), (.12, .20, .95)), L=((.56, -.85, -.24), (-.36, .16, .93)), swing=.05),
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


def step(a, b, dur=.62):
    """from the first picture of stand a into the first picture of stand b (played backwards the other way): the front foot steps out, then the back one,
    each lifted clear of the ground while the weight is on the other"""
    A = a['keys'][0][1]; B = b['keys'][0][1]; lead = 'R' if B['fR'][2] > B['fL'][2] else 'L'; keys = []; n = 24
    for i in range(n + 1):
        u = i / n; w = S01(u); q = {k: B[k] if k.startswith('_') else mix(A[k], B[k], w) for k in B}; sh = 0
        for S, t0, t1 in ((lead, .12, .54), ('L' if lead == 'R' else 'R', .50, .92)):
            v = S01((u - t0) / (t1 - t0)); up = math.sin(math.pi * v); x, y, z, p, yw = mix(A['f' + S], B['f' + S], v)
            q['f' + S] = (x, y + .11 * up, z, p, yw); sh += (-1 if S == 'R' else 1) * .07 * up
        x, y, z = q['hp']; q['hp'] = (x + sh, y - .03 * math.sin(math.pi * w), z); keys.append((dur * u, q, 'L'))
    return clip(dur, keys, mirror=False, gaze=False, head=False)


def make(hv, ty):
    if hv: a = alive(BODY['mixer'], 52); return dict(idle=a, fight=a, idleD=down(BODY['mixer'], .05))
    b, r, m = (BODY['speed'], READY['speed'], 48) if ty == 'speed' else (BODY['g'], READY['g'], 44)
    a, f = alive(b, m), alive(r, 36 if ty == 'speed' else 32); o = dict(idle=a, fight=f, fightU=step(a, f), idleD=down(b, .06 if ty == 'speed' else .14))
    if ty == 'speed': o['idleB'] = alive(BLADES)
    else: o['asm'] = alive(ASM, 1)
    return o
