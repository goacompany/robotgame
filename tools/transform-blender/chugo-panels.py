# the panels of change A (read by chugo.py). Points in the closed car (metres, x outward), places in the space of the bone.
DIP = ('slide', [(0, 0, 0, 0), (.05, 0, -.02, 0), (.12, 0, .01, 0), (.22, 0, -.02, 0)])
SZ = {}
def meta(n, **m): SZ[n] = m
def off(u0, u1, x, y, z): return [('slide', [(0, x, y, z), (u0, x, y, z), (u1, 0, 0, 0)])]     # stands off its place by this much, then sits down
# arms: the door lies on the forearm from the start, the glass runs down into it
pan('door', .02, host='chest', way=[(.01, .08, 'el')], lock=[('slide', [(0, 0, 0, 0), (.15, 0, 0, 0), (.19, *V('door1', (.03, -.03, 0), .04)), (.26, *V('door1', (.03, -.03, 0), .04)), (.31, *V('door2', (.05, .05, 0), .04)), (.51, *V('door2', (.05, .05, 0), .04)), (.62, 0, 0, 0)])]); meta('door', z=[.01, .08], f=[.26, .38])
pan('window', .02, host='chest', way=[(.0, .03, 'el')], lock=[('slide', [(0, 0, 0, 0), (.02, 0, 0, 0), (.055, 0, 0, .3)])]); meta('window', z=[0, .03], hide=.055)
# front wing opens like a flap and folds under the chest, the nose closes over it
carry('wing', 'fender', .02, host='chest', hinge=[('slide', [(0, 0, 0, 0), (.08, 0, 0, 0), (.108, .28, 0, 0), (.155, .28, 0, -.95), (.23, *V('fs1', (.28, -.05, -1.0), .2)), (.29, *V('fs2', (0, -.10, -.6), .25)), (.345, *V('fs3', (-.05, -.05, .3), .3))]), ((.74, .30, 0), 'z', [(0, 0), (.02, 0), (.09, -92), (V('ft0', .235, .03), -92), (V('ft1', .30, .03), -262)])], way=[(.35, .44, 'chest', V('fd', (.36, .52, -.06), .1), 'q', (.86, .62, 1.22))])
cut('fenderA', 'wing', [('slide', [(0, 0, 0, 0), (.17, 0, 0, 0), (.26, -.07, 0, -.47)])], .02); cut('fenderB', 'wing', [], .02); cut('fenderC', 'wing', [('slide', [(0, 0, 0, 0), (.19, 0, 0, 0), (.28, -.14, 0, .47)])], .02)
pan('fender', .0, host='chest', way=[(.30, .36, 'chest')]); meta('fender')
# the front wheels stay on the car while it lifts off the ground; they swing up past the shoulders onto the back only as he comes up
pan('wheelF', .025, host='chest', swap=1, way=[(V('wf0', .31, .02), V('wf1', .42, .03), 'chest', V('wf', (.95, 1.12, -.72), .12), (-60, 0, 0)), (V('wf2', .45, .03), V('wf3', .57, .03), 'chest')]); meta('wheelF')
for n in ('nose', 'noseL'): P[n] = R.panel(n, dict(host='chest', way=[(V('ns0', .34, .03), .44, 'chest', (0, *V('ns', (1.46, .56), .12)), (-32, 0, 0)), (.40, .51, 'chest')], lock=off(.50, .56, 0, 0, .07))); meta(n, z=[.36, .50])
# back: bonnet halves tip up on their front edge and come down on the shoulders, the roof runs forward under them
carry('lid', 'hood', .02, host='chest', hinge=[('slide', [(0, 0, 0, 0), (.27, 0, 0, 0), (.31, 0, .09, 0)]), ((0, .93, 1.55), 'x', [(0, 0), (.30, 0), (.40, 60)])], way=[(.33, .42, 'chest', V('hd', (.39, 1.15, -.60), .15), (V('hda', -30, 25), 0, 0), (.49, 1.06, 1.34)), (.42, .50, 'chest', V('hdp', (.38, .97, -.02), .05), 'q', (.37, .93, 1.28))], lock=off(.45, .50, .14, .05, 0))
HF = {'A': [('slide', [(0, 0, 0, 0), (.31, 0, 0, 0), (.40, 0, -.045, -.44)])], 'B': [], 'C': [('slide', [(0, 0, 0, 0), (.33, 0, 0, 0), (.42, 0, -.09, .44)])]}
IN = ('slide', [(0, 0, 0, 0), (.41, 0, 0, 0), (.445, 0, -.135, 0), (.49, .37, -.135, 0)])     # the inner half runs out under the outer one: makes room for the neck
for a, b in zip('ABC', 'DEF'): cut('hood' + a, 'lid', HF[a], .02); cut('hood' + b, 'lid', HF[a] + [IN], .0)
pan('hood', .0, host='chest', way=[(.33, .40, 'chest')]); meta('hood')
pan('trunk', 0, host='chest', hinge=[('slide', [(0, 0, 0, 0), (.01, 0, 0, 0), (.045, 0, -.08, 0)]), ((0, 1.23, .09), 'x', [(0, 0), (.03, 0), (.10, 130)])], way=[(.5, .6, 'chest')]); meta('trunk', hide=.085)
carry('pane', 'rearWin', .015, host='chest', way=[(V('rw0', .20, .04), V('rw1', .31, .04), 'chest', (0, *V('rw', (-.12, -.80), .15)), (-90, 0, 0), (0, 1.32, -.86)), (V('rw2', .27, .03), V('rw3', .40, .03), 'chest', V('rwp', (0, .44, -.36), .12), 'q', (0, 1.15, -1.0))])
cut('glassA', 'pane', [('slide', [(0, 0, 0, 0), (.27, 0, 0, 0), (.36, -.34, 0, 0)])], .015); cut('glassB', 'pane', [('slide', [(0, 0, 0, 0), (.27, 0, 0, 0), (.36, -.34, -.06, .5)])], .015)
P['rearWin'] = R.panel('rearWin', dict(host='chest', way=[(.30, .36, 'chest')])); meta('rearWin')
P['cabin'] = R.panel('cabin', dict(host='chest', hinge=[('slide', [(0, 0, 0, 0), (.19, 0, 0, 0), (.28, 0, V('cbu', .20, .1), 0)])], way=[(V('cb0', .34, .04), .52, 'chest')], lock=off(.52, .58, 0, 0, V('cbl', -.09, .06)))); meta('cabin', z=[.36, .52])
# rear quarter and wheel are the shin's armour: they roll forward onto the legs as the back comes up
pan('quarter', .03, host='root', hinge=[DIP], way=[(.22, .37, 'kn')], lock=off(.38, .46, *V('qr', (0, 0, 0), .1))); meta('quarter', z=[.22, .37], f=[.24, .37])
pan('wheelR', .03, host='root', ride='quarter', out=.2, way=[(.255, .37, 'kn')]); meta('wheelR')
pan('floorR', .03, host='root', hinge=[DIP], way=[(.13, .21, 'kn')], lock=off(.76, .88, 0, -.5, -.04)); meta('floorR', z=[.13, .2])
# the back of the car comes apart: lid and side fold in behind the bumper, the outer half folds over the inner one, and the two packs go into the back under the roof
C0 = (.18, .63, -2.02)
carry('pack', None, .015, host='root', hinge=[DIP, ('slide', [(0, 0, 0, 0), (.19, 0, 0, 0), (.27, .16, .02, -.16)])], way=[(V('tl0', .32, .03), V('tl1', .44, .03), 'hips', V('tl', (.34, -.35, -.80), .15), (V('tla', -50, 40), 0, 0), C0), (V('tl2', .44, .02), V('tl3', .545, .01), 'chest', V('tlp', (.30, .42, .18), .04), (0, 0, 0), C0)])
LID = ((0, .955, -2.15), 'x', [(0, 0), (.215, 0), (.275, 90)]); SID = ((.80, 0, -2.09), 'y', [(0, 0), (.225, 0), (.29, -90)]); COL = ((.36, 0, -2.02), 'y', [(0, 0), (.275, 0), (.36, -180)])
cut('tailA', 'pack', [], .015); cut('tailD', 'pack', [LID], .015); cut('tailB', 'pack', [COL], .015); cut('tailE', 'pack', [COL, LID], .015); cut('tailC', 'pack', [COL, SID], .015)
pan('tail', 0, host='root', way=[(.3, .36, 'hips')]); meta('tail')
for n, b in (('floorF', 'chest'), ('floorM', 'hips')): P[n] = R.panel(n, dict(host='chest', way=[(.11, .2, b)])); meta(n, z=[.03, .12])
