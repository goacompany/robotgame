# the panels of the mass-production robots (read by grunt.py). Points in the closed car of g3 (metres, x outward), carried over by the Car; places in the space of the bone.
z = car.z; YH = lambda v: car.y(v, 'hood'); YT = lambda v: car.y(v, 'deck'); YS = lambda v: car.y(v, 'side'); X = car.x
DIP = ('slide', [(0, 0, 0, 0), (.05, 0, -.02, 0), (.12, 0, .01, 0), (.20, 0, -.02, 0)])
def off(u0, u1, x, y, z): return [('slide', [(0, x, y, z), (u0, x, y, z), (u1, 0, 0, 0)])]
Q = spec['parts']; hinge0 = lambda n: Q[n]['p']
# doors: the glass runs down into them, they swing up like wings on their upper edge, ride there, and snap out behind the shoulders when he has landed
GULL = [('slide', [(0, 0, 0, 0), (.015, 0, 0, 0), (.04, .06, 0, 0), (.10, .06, 0, 0), (.21, *V('dbk', (.12, .04, -.34), .2))]), ((X(.86), YS(1.03), 0), 'z', [(0, 0), (.02, 0), (.10, V('dg', 135, 25))])]
pan('door', .02, host='chest', hinge=GULL, way=[(V('dr0', .41, .05), V('dr1', .55, .04), 'chest')], lock=[(V('dh', (.92, 1.04, -.62), .08), 'x', [(0, V('dl', -55, 20)), (.79, V('dl', -55, 20)), (.865, 7), (.905, 0)])]); meta('door', z=[.44, .56], f=[.42, .54])
pan('window', .02, host='chest', hinge=GULL, way=[(.40, .56, 'chest')]); meta('window', hide=.07)
fz = 2.013 - Q['fenderR']['cb'][1][2]; long = lambda v: (v[0], v[1], round(v[2] + fz, 4))   # a longer wing runs back further
# front wing: stands off, runs back along the flank where the door was, then swings round the hip onto the thigh
pan('fender', .02, host='chest', hinge=[('slide', [(0, 0, 0, 0), (.03, 0, 0, 0), (.055, .25, 0, 0), (V('fst', .12, .02), *long(V('fs1', (.30, 0, -1.62), .3))), (.20, *long(V('fs2', (.30, .1, -1.75), .35)))])], way=[(V('fd0', .34, .05), V('fd1', .46, .04), 'hips', V('fd', (.98, -.10, .10), .3), (*V('fda', (-40, 10), 25), 0)), (V('fd2', .47, .03), V('fd3', .60, .04), 'th')], lock=off(.60, .66, V('fdx', .12, .08), 0, 0)); meta('fender', z=[.47, .60], f=[.5, .62])
# the front wheels stay on the car while it lifts off the ground; then up past the shoulders onto the back
pan('wheelF', .02, host='chest', way=[(V('wf0', .29, .02), V('wf1', .41, .03), 'chest', V('wf', (.98, 1.12, -.86), .2), (-50, 20, 0)), (V('wf2', .44, .03), V('wf3', .56, .03), 'chest')]); meta('wheelF')
for n in ('nose',): one(n, host='chest', way=[(V('ns0', .33, .03), .43, 'chest', (0, *V('ns', (1.40, .62), .12)), (-28, 0, 0)), (.40, .50, 'chest')], lock=off(.49, .55, 0, 0, .07)); meta(n, z=[.36, .50], f=[.45, .55])
# bonnet: halves tip up on their front edge and come down on the shoulders in three leaves
hm = (Q['hoodR']['cb'][0][2] + Q['hoodR']['cb'][1][2]) / 2; third = (Q['hoodR']['cb'][1][2] - Q['hoodR']['cb'][0][2]) / 3; hp = Q['hoodR']['p']; HC = (.565, YH(.97), hm)
carry('lid', 'hood', .02, host='chest', hinge=[('slide', [(0, 0, 0, 0), (.25, 0, 0, 0), (.29, 0, .09, 0)]), ((0, YH(.93), z(1.57)), 'x', [(0, 0), (.28, 0), (.38, 60)])], way=[(.31, .40, 'chest', V('hd', (.42, 1.22, -.52), .15), (V('hda', -26, 25), 0, 0), HC), (.41, .49, 'chest', V('hdp', (hp[0] + .075, hp[1] - .07, .12), .05), 'q', HC)], lock=off(.45, .50, .14, .05, 0))
ov = round(third * .97, 3); HF = {'A': [('slide', [(0, 0, 0, 0), (.29, 0, 0, 0), (.38, 0, -.045, -ov)])], 'B': [], 'C': [('slide', [(0, 0, 0, 0), (.31, 0, 0, 0), (.40, 0, -.09, ov)])]}
IN = ('slide', [(0, 0, 0, 0), (.40, 0, 0, 0), (.435, 0, -.135, 0), (.48, .37, -.135, 0)])
for a, b in zip('ABC', 'DEF'): cut('hood' + a, 'lid', HF[a], .02); cut('hood' + b, 'lid', HF[a] + [IN])
pan('hood', 0, host='chest', way=[(.33, .40, 'chest')]); meta('hood')
# roof and rear window run forward under the bonnet onto the back
one('cabin', host='chest', hinge=[('slide', [(0, 0, 0, 0), (.18, 0, 0, 0), (.27, 0, V('cbu', .20, .1), 0)])], way=[(V('cb0', .33, .04), .51, 'chest')], lock=off(.52, .58, 0, 0, V('cbl', -.12, .06))); meta('cabin', z=[.36, .52], f=[.44, .52])
G0 = (0, car.y(1.15, 'roof'), z(-1.0))
carry('pane', 'rearWin', .015, host='chest', way=[(V('rw0', .20, .04), V('rw1', .30, .04), 'chest', (0, *V('rw', (-.12, -.80), .15)), (-90, 0, 0), G0), (V('rw2', .30, .03), V('rw3', .42, .03), 'chest', V('rwp', (0, .30, -.30), .12), (-90, 0, 0), G0)])
cut('glassA', 'pane', [('slide', [(0, 0, 0, 0), (.27, 0, 0, 0), (.36, -.34, 0, 0)])], .015); cut('glassB', 'pane', [('slide', [(0, 0, 0, 0), (.27, 0, 0, 0), (.36, -.34, -.06, .5)])], .015)
one('rearWin', host='chest', way=[(.30, .36, 'chest')]); meta('rearWin', f=[.3, .36])
# rear quarter and wheel are the shin's armour; the wheel swings round to the back of the calf once the leg is clear
pan('quarter', .02, host='root', hinge=[DIP], way=[(.20, .345, 'kn')], lock=off(.36, .44, *V('qr', (.08, 0, 0), .1))); meta('quarter', z=[.20, .345], f=[.22, .345])
pan('wheelR', .02, host='root', ride='quarter', out=.2, way=[(.235, .345, 'kn', V('wro', (.78, -.38, -.36), .12), (90, 0, 0)), (V('wr0', .82, .02), V('wr1', .91, .02), 'kn')]); meta('wheelR')
pan('floorR', .02, host='root', hinge=[DIP], way=[(.12, .20, 'kn')]); meta('floorR', z=[.12, .19])
# boot lid: opens, its two halves slide over one another and it goes round the outside of the leg to the front of the shin
tp = Q['trunkR']['p']; tm = (Q['trunkR']['cb'][0][2] + Q['trunkR']['cb'][1][2]) / 2; T0 = (.39, YT(1.04), tm)
carry('boot', 'trunk', .02, host='root', hinge=[DIP, ((0, YT(1.05), car.b['lid']), 'x', [(0, 0), (.05, 0), (.15, V('bt', 62, 20))])], way=[(V('bt0', .24, .03), V('bt1', .35, .03), 'kn', V('btw', (.62, -.36, .30), .15), (90, 0, V('bta', 60, 30)), T0), (V('bt2', .36, .03), V('bt3', .45, .03), 'kn', (round(tp[0] - .06, 3), tp[1], tp[2] - .012), (90, 0, 0), T0)], lock=off(.45, .50, 0, 0, .10))
cut('trunkA', 'boot', [('slide', [(0, 0, 0, 0), (.13, 0, 0, 0), (.21, .13, 0, 0)])], .02); cut('trunkB', 'boot', [('slide', [(0, 0, 0, 0), (.13, 0, 0, 0), (.21, -.15, -.05, 0)])], .02)
pan('trunk', 0, host='root', way=[(.36, .45, 'kn')]); meta('trunk', f=[.4, .45])
# the back of the car comes apart: lid and side fold in behind the bumper, the outer half folds over the inner one, and the two packs go into the back under the roof
x0, x1 = car.TX; tz = Q['tailR']['cb'][0][2]; dt = car.b['deck']; C0 = (x0 / 2, .63, tz + .30)
carry('pack', None, .015, host='root', hinge=[DIP, ('slide', [(0, 0, 0, 0), (.17, 0, 0, 0), (.25, .16, .02, -.16)])], way=[(V('tl0', .30, .03), V('tl1', .42, .03), 'hips', V('tl', (.34, -.35, -.80), .15), (V('tla', -50, 40), 0, 0), C0), (V('tl2', .43, .02), V('tl3', .535, .01), 'chest', V('tlp', (.30, .40, .10), .06), (0, 0, 0), C0)])
LID = ((0, dt - .08, tz + .18), 'x', [(0, 0), (.195, 0), (.255, 90)]); SID = ((x1, 0, tz + .22), 'y', [(0, 0), (.205, 0), (.27, V('tsa', -90, 12))]); COL = ((x0, 0, tz + V('tcz', .32, .06)), 'y', [(0, 0), (.255, 0), (.34, -180)])
cut('tailA', 'pack', [], .015); cut('tailD', 'pack', [LID], .015); cut('tailB', 'pack', [COL], .015); cut('tailE', 'pack', [COL, LID], .015); cut('tailC', 'pack', [COL, SID], .015)
pan('tail', 0, host='root', way=[(.3, .36, 'hips')]); meta('tail')
for n, b in (('floorF', 'chest'), ('floorM', 'hips')): one(n, host='chest', way=[(.11, .2, b)]); meta(n, z=[.03, .12])
