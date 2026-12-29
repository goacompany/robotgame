# the way of the whole body through the air (R.fling in tfrig.py): from the turns keyed in Blender, the flights and the lowest point of the robot at every
# sample (floor.json, measured by floor.py in the open game) to one place and turn of the root for each sample
import math
def rot(q, v):
    x, y, z, w = q; tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
    return [v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx]
ss = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
def track(F, low=None):
    """rows of place and turn (x, y, z, qx, qy, qz, qw); low: lowest point of the thrown robot when its middle stays where it is"""
    n = len(F['c']); N = n - 1; low = low or [0] * n; a, b = F['on']; e = .05
    up = [-l * ss((i / N - a) / e + (a <= 0)) * ss((b - i / N) / e + (b >= 1)) for i, l in enumerate(low)]       # on the road
    cy = [F['c'][i][1] + up[i] for i in range(n)]
    for u0, u1, h in F['air']:
        i0, i1 = round(u0 * N), round(u1 * N); y0, y1 = cy[i0], cy[i1]
        for i in range(i0, i1 + 1): x = (i - i0) / (i1 - i0); cy[i] = max(y0 + (y1 - y0) * x + 4 * h * x * (1 - x), cy[i] + .02 * (0 < x < 1))
    if F.get('sky'):        # in the game's own flight: the middle goes evenly from where it is at the one end to where it is at the other
        i0, i1 = (round(u * N) for u in F['sky']); y0, y1 = cy[i0], cy[i1]
        for i in range(i0, i1 + 1): cy[i] = y0 + (y1 - y0) * ss((i - i0) / (i1 - i0))
    fly = lambda i: any(u0 * N <= i <= u1 * N for u0, u1, *h in F['air'] + ([F['sky']] if F.get('sky') else [])); g = cy[:]
    for _ in range(2): g = [max(g[i], .25 * g[max(0, i - 1)] + .5 * g[i] + .25 * g[min(N, i + 1)]) if not 0 < i < N or not fly(i) else g[i] for i in range(n)]     # no knocks where another part becomes the lowest
    out = []
    for i in range(n):
        c, q = F['c'][i], F['q'][i]; r = rot(q, c); out.append([c[0] - r[0], g[i] - r[1], c[2] - r[2], *q])
    return out
def lift(F, low, T):
    """for a clip with `sky`: how much higher than the track has him he must be at every sample to stay clear of the road, should it come early"""
    r = []
    for i, (l, c) in enumerate(zip(low or [0] * len(T), F['c'])): x, y, z, *q = T[i]; r.append(round(max(0, -(l + y + rot(q, c)[1] - c[1])), 2))
    return r
