# the panels of Slabshot's change (read by mixer.py). Points in the closed truck (metres, x outward), places in the space of the bone.
# doors: open on their front edge like any truck door and stay so while he gets up; at right angles to the cab they swing down in one arc, turned about a point
# beside his waist; the rear half comes to lie on the front of the thigh and the front half folds round its outer side
DOOR = [('slide', [(0, 0, 0, 0), (V('d0', .765, .012), 0, 0, 0), (.825, -.22, .2, .52), (.89, 0, 0, .12), (1, 0, 0, .12)]), ((V('dpx', 1.30, .3), V('dpz', .38, .3), 0), 'z', [(0, 0), (V('d0', .765, .015), 0), (V('d1', .885, .012), -180)]),
        ((V('dhx', 1.10, .03), 0, V('dhz', 2.80, .03)), 'y', [(0, 0), (.03, 0), (.13, V('da', -72, 8)), (.50, V('da', -72, 8)), (.60, V('da2', -90, 6))])]
SEAT = (V('d2', .87, .01), V('d3', .915, .01), 'th')
pan('door', .025, host='cab', hinge=DOOR, way=[SEAT], lock=off(.91, .95, .13, 0, .30)); meta('door')
pan('doorF', .025, host='cab', ride='door', out=0, way=[SEAT])
# the front wheel and its wing are one piece: they stay on the truck until its nose is in the air, then they are the shoulders
pan('fender', .02, host='truck', way=[(V('fn0', .49, .02), V('fn1', .62, .02), 'sh')], lock=off(.62, .68, *V('fno', (.12, .05, 0), .1)))
pan('wheelF', .02, host='truck', ride='fender', out=0, way=[(.49, .62, 'sh')])
# rear wheels: the pair in the middle sits on the forearms from the first moment, the last pair rolls in with the shins
def ROUND(a, b, bone, c, r0, r1, n=5):
    """a mudguard turns a quarter round the axle at c instead of cutting straight through the wheel"""
    W = []
    for i in range(1, n + 1):
        f = i / n; t = 90 * f; r = r0 + (r1 - r0) * f; u = (a + (b - a) * (i - 1) / n, a + (b - a) * f, bone)
        W.append(u if i == n else (*u, (c[0], c[1] + r * math.cos(t * DG), c[2] - r * math.sin(t * DG)), (-t, 0, 0)))
    return W
pan('wheelB', .07, host='truck', way=[(.325, .435, 'kn')], lock=off(.55, .66, .06, 0, -.80)); pan('covR', .07, host='truck', ride='wheelB', out=0, way=ROUND(.36, .44, 'kn', (.62, -.75, .2), .6, .55))
pan('wheelM', 0, host='truck', way=[(0, .03, 'el')]); pan('covF', 0, host='truck', ride='wheelM', out=0, way=ROUND(0, .045, 'el', (.6, -.5, 0), .6, .55))
# the chassis is his legs and forearms
pan('frameT', .02, host='truck', way=[(.20, .29, 'th')], lock=off(.72, .86, *V('fto', (0, 0, -.10), .12))); pan('frameK', .02, host='truck', way=[(.20, .29, 'kn')], lock=off(.72, .86, *V('fko', (0, -.26, -.18), .15))); pan('frameE', 0, host='truck', way=[(V('fe0', .50, .02), V('fe1', .59, .02), 'el')])
pan('frameA', .0, host='truck', way=[(.44, .56, 'hips', V('fa', (.95, -.45, -.95), .2), (0, 0, 0), (.4, .85, -2.75)), (.60, .72, 'waist')]); one_('frameF', host='truck', way=[(.50, .60, 'chest')])
pan('lbar', .07, host='truck', tow='wheelB', way=[(V('lb0', .40, .03), V('lb1', .50, .03), 'ft')]); meta('lbar', op=.325)
pan('tank', .02, host='truck', hinge=[('slide', [(0, 0, 0, 0), (.05, 0, 0, 0), (.11, *V('tk', (.10, .03, -.40), .12))])], way=[(.42, .56, 'waist')]); meta('tank', op=.42)
# cab: he sets it on his chest as one box; the roof tips up like a hatch and goes down behind it, the windscreen sinks behind the grille
one_('cab', host='cab', way=[(.70, .72, 'chest')]); pan('lamp', .0, host='cab', way=[(V('lm0', .74, .02), V('lm1', .83, .02), 'hips')], lock=off(.83, .89, *V('lmk', (.30, -.10, .24), .12)))
pan('cabS', 0, host='cab', hinge=[((.82, 0, 2.7945), 'y', [(0, 0), (.52, 0), (.61, 180)])], way=[(.70, .72, 'chest')])
one_('wind', host='cab', hinge=[('slide', [(0, 0, 0, 0), (.55, 0, 0, 0), (.59, 0, -.02, -.20), (.68, 0, -1.03, -.20)])], way=[(.70, .74, 'chest')]); pan('windS', 0, host='cab', hinge=[('slide', [(0, 0, 0, 0), (.55, 0, 0, 0), (.59, 0, -.02, -.20), (.68, 0, -1.03, -.20)]), ((.82, 0, 2.68), 'y', [(0, 0), (.50, 0), (.56, 180)])], way=[(.70, .74, 'chest')])
one_('roof', host='rear', hinge=[('slide', [(0, 0, 0, 0), (.55, 0, 0, 0), (.585, 0, -.1, -.30), (.665, 0, -2.1, -.38), (.70, 0, -2.2, -.16)]), ((0, 2.80, 1.22), 'x', [(0, 0), (.45, 0), (.57, -90)])], way=[(.69, .75, 'chest')])
one_('backU', host='rear', hinge=[('slide', [(0, 0, 0, 0), (.48, 0, 0, 0), (.51, 0, 0, -.10), (.60, 0, -1.03, -.10)])], way=[(.62, .70, 'chest')]); one_('backL', host='rear', way=[(.62, .69, 'chest')]); meta('backU', z=[.52, .66]); meta('backL', z=[.54, .66])
pan('backLS', 0, host='rear', hinge=[((.85, 0, 1.36), 'y', [(0, 0), (.47, 0), (.54, -90)])], way=[(.60, .69, 'chest')]); pan('backUS', 0, host='rear', hinge=[('slide', [(0, 0, 0, 0), (.48, 0, 0, 0), (.51, 0, 0, -.10), (.60, 0, -1.03, -.10)]), ((.862, 0, 1.2), 'y', [(0, 0), (.44, 0), (.50, 180)])], way=[(.62, .70, 'chest')])
# drum: one slow full turn while closed; it splits down the middle and the halves tip up behind his back
DP = (0, 2.15, -.95); DT = 5.73; SPIN = [(0, 0), (.02, 0), (.10, 70), (.22, 270), (.33, 360), (1, 360)]
pan('drum', 0, host='truck', turn=1, hinge=[(DP, 'x', [(0, DT), (1, DT)]), (DP, 'z', SPIN), (DP, 'x', [(0, -DT), (1, -DT)])], way=[(.44, .58, 'chest', V('dm', (1.42, -.62, -2.25), .2), (V('dma', -72, 12), V('dmy', -10, 10), 0)), (.58, .74, 'chest')]); meta('drum', op=.44)
one_('ped', host='truck', way=[(.44, .60, 'chest')], lock=off(.76, .84, 0, 0, -.12))
one_('aframe', host='truck', way=[(.50, .66, 'chest', (0, *V('af', (-1.9, -1.45), .2)), (0, 0, 0)), (.68, .80, 'chest')])
# chute and the two pipes from under the chassis: the gun; it runs up between the halves of the drum, swings over the shoulder and slides out to its length
GUN = [(.52, .66, 'chest', V('g0', (0, -1.0, -2.55), .2), (-60, 0, 0)), (.67, .77, 'chest', V('g1', (.15, 1.9, -2.3), .2), (-70, 0, 0)), (.77, .87, 'chest')]
one_('chute', host='truck', way=GUN); one_('chxA', host='truck', ride=None, way=[(.70, .8, 'chest')]) if 0 else one_('chxA', host='truck', way=[(.44, .58, 'chest', V('a0', (0, -1.7, -2.3), .25), (0, 0, 0)), (.67, .77, 'chest', V('a1', (.40, 1.75, -2.45), .25), (-70, 0, 0)), (.77, .87, 'chest')], lock=off(.86, .91, 0, 0, -.5)); one_('chxB', host='truck', way=[(.44, .58, 'chest', V('b0', (0, -2.3, -2.3), .25), (0, 0, 0)), (.67, .77, 'chest', V('b1', (.40, 1.45, -2.45), .25), (-70, 0, 0)), (.77, .87, 'chest')], lock=off(.86, .93, 0, 0, -1.0))
