# the panels of Slabshot's change (read by mixer.py). Points in the closed truck (metres, x outward), places in the space of the bone.
# doors: open like truck doors on their front edge; when he squats they lay themselves along the thighs, the rear half wrapped round the corner
DOOR = [('slide', [(0, 0, 0, 0), (.70, 0, 0, 0), (.745, *V('dfw', (.10, -.35, .45), .2)), (.80, *V('dwn', (.05, -1.60, .25), .25)), (1, *V('dwn', (.05, -1.60, .25), .25))]), ('slide', [(0, 0, 0, 0), (.02, 0, 0, 0), (.045, *V('dsl', (.09, 0, -.02), .05)), (1, *V('dsl', (.09, 0, -.02), .05))]), ((1.0, 0, 2.76), 'y', [(0, 0), (.03, 0), (.12, V('da', -64, 10)), (.16, V('da', -64, 10)), (.40, -56), (.50, -70), (.60, V('da2', -96, 12))])]
pan('door', .025, host='cab', hinge=DOOR, way=[(V('d0', .785, .015), V('d1', .835, .01), 'th', V('dp', (1.00, -.55, .85), .2), (V('dpa', 120, 30), V('dpy', 0, 40), 0)), (V('d2', .835, .01), V('d3', .885, .01), 'th')], lock=off(.885, .94, *V('dlk', (.22, .02, .06), .12))); meta('door')
pan('doorF', .025, host='cab', ride='door', out=0, way=[(V('d2', .835, .01), V('d3', .885, .01), 'th')])
# the front wheel and its wing are one piece: they stay on the truck until its nose is in the air, then they are the shoulders
pan('fender', .02, host='truck', way=[(V('fn0', .49, .02), V('fn1', .62, .02), 'sh')], lock=off(.62, .68, *V('fno', (.12, .05, 0), .1)))
pan('wheelF', .02, host='truck', ride='fender', out=0, way=[(.49, .62, 'sh')])
# rear wheels: the last pair rolls in with the shins, the pair before it is taken up by the forearms as the arms swing back
ROLL = [('slide', [(0, 0, 0, 0), (.285, 0, 0, 0), (.335, .46, 0, 0), (1, .46, 0, 0)])]      # out past the wheel in front of it
pan('wheelB', .07, host='truck', hinge=ROLL, way=[(.325, .435, 'kn')]); pan('covR', .07, host='truck', ride='wheelB', out=0, way=[(.36, .44, 'kn')])
pan('wheelM', .0, host='truck', way=[(V('wm0', .52, .02), V('wm1', .595, .02), 'el')]); pan('covF', .0, host='truck', ride='wheelM', out=0, way=[(.53, .60, 'el')])
# the chassis is his legs and forearms
pan('frameT', .02, host='truck', way=[(.20, .29, 'th')], lock=off(.72, .86, *V('fto', (0, 0, -.10), .12))); pan('frameK', .02, host='truck', way=[(.20, .29, 'kn')], lock=off(.72, .86, *V('fko', (0, -.26, -.18), .15))); pan('frameE', 0, host='truck', way=[(V('fe0', .50, .02), V('fe1', .59, .02), 'el')])
pan('frameA', .0, host='truck', way=[(.44, .56, 'hips', V('fa', (.95, -.45, -.95), .2), (0, 0, 0), (.4, .85, -2.75)), (.60, .72, 'waist')]); one_('frameF', host='truck', way=[(.50, .60, 'chest')])
pan('lbar', .04, host='truck', way=[(.43, .54, 'ft')])
pan('tank', .02, host='truck', hinge=[('slide', [(0, 0, 0, 0), (.05, 0, 0, 0), (.11, *V('tk', (.10, .03, -.40), .12))])], way=[(.42, .56, 'waist')]); meta('tank', op=.42)
# cab: he sets it on his chest as one box; the roof tips up like a hatch and goes down behind it, the windscreen sinks behind the grille
one_('cab', host='cab', way=[(.70, .72, 'chest')]); pan('lamp', .0, host='cab', way=[(V('lm0', .74, .02), V('lm1', .83, .02), 'hips')], lock=off(.83, .89, *V('lmk', (.30, -.10, .24), .12)))
pan('cabS', 0, host='cab', hinge=[((.82, 0, 2.7945), 'y', [(0, 0), (.52, 0), (.61, 180)])], way=[(.70, .72, 'chest')])
one_('wind', host='cab', hinge=[('slide', [(0, 0, 0, 0), (.55, 0, 0, 0), (.59, 0, -.02, -.20), (.68, 0, -1.03, -.20)])], way=[(.70, .74, 'chest')]); pan('windS', 0, host='cab', hinge=[('slide', [(0, 0, 0, 0), (.55, 0, 0, 0), (.59, 0, -.02, -.20), (.68, 0, -1.03, -.20)]), ((.82, 0, 2.68), 'y', [(0, 0), (.50, 0), (.56, 180)])], way=[(.70, .74, 'chest')])
one_('roof', host='rear', hinge=[('slide', [(0, 0, 0, 0), (.55, 0, 0, 0), (.585, 0, -.1, -.14), (.68, 0, -2.2, -.14)]), ((0, 2.80, 1.22), 'x', [(0, 0), (.45, 0), (.57, -90)])], way=[(.69, .75, 'chest')])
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
