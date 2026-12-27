# the panels of change A (read by chugo.py). Points in the closed car (metres, x outward), places in the space of the bone.
DIP = ('slide', [(0, 0, 0, 0), (.05, 0, -.02, 0), (.12, 0, .01, 0), (.22, 0, -.02, 0)])
SZ = {}
def meta(n, **m): SZ[n] = m
def off(u0, u1, x, y, z): return [('slide', [(0, x, y, z), (u0, x, y, z), (u1, 0, 0, 0)])]     # stands off its place by this much, then sits down
# arms: the door lies on the forearm from the start, the glass runs down into it
pan('door', .02, host='chest', way=[(.01, .08, 'el')], lock=[('slide', [(0, 0, 0, 0), (.15, 0, 0, 0), (.19, *V('door1', (.03, -.03, 0), .04)), (.26, *V('door1', (.03, -.03, 0), .04)), (.31, *V('door2', (.05, .05, 0), .04)), (.51, *V('door2', (.05, .05, 0), .04)), (.62, 0, 0, 0)])]); meta('door', z=[.01, .08], f=[.26, .38])
pan('window', .02, host='chest', way=[(.0, .03, 'el')], lock=[('slide', [(0, 0, 0, 0), (.02, 0, 0, 0), (.055, 0, 0, .3)])]); meta('window', z=[0, .03], hide=.055)
# front wing opens like a flap and folds under the chest, the nose closes over it
pan('fender', .02, host='chest', hinge=[('slide', [(0, 0, 0, 0), (.08, 0, 0, 0), (.108, .28, 0, 0), (.155, .28, 0, -.95), (.19, *V('fsl', (-.05, -.03, -1.05), .25))]), ((.74, .30, 0), 'z', [(0, 0), (.02, 0), (.09, -92), (V('ft0', .27, .03), -92), (V('ft1', .36, .03), -250)])], way=[(.32, .42, 'chest')]); meta('fender', z=[.30, .40], f=[.32, .42])
# the front wheels stay on the car while it lifts off the ground; they swing up past the shoulders onto the back only as he comes up
pan('wheelF', .025, host='chest', swap=1, way=[(V('wf0', .31, .02), V('wf1', .42, .03), 'chest', V('wf', (.95, 1.12, -.72), .12), (-60, 0, 0)), (V('wf2', .45, .03), V('wf3', .57, .03), 'chest')]); meta('wheelF')
for n in ('nose', 'noseL'): P[n] = R.panel(n, dict(host='chest', way=[(V('ns0', .34, .03), .44, 'chest', (0, *V('ns', (1.46, .56), .12)), (-32, 0, 0)), (.40, .51, 'chest')], lock=off(.50, .56, 0, 0, .07))); meta(n, z=[.36, .50])
# back: bonnet halves tip up on their front edge and come down on the shoulders, the roof runs forward under them
pan('hood', .02, host='chest', hinge=[('slide', [(0, 0, 0, 0), (.27, 0, 0, 0), (.31, 0, .09, 0)]), ((0, .93, 1.55), 'x', [(0, 0), (.30, 0), (.40, 60)])], way=[(.33, .42, 'chest', V('hd', (.39, 1.15, -.60), .15), (V('hda', -30, 25), 0, 0)), (.42, .50, 'chest')], lock=off(.48, V('hdt', .54, .04), *V('hdl', (0, .06, 0), .08))); meta('hood', z=[.27, .34], f=[.34, .48])
pan('trunk', 0, host='chest', hinge=[('slide', [(0, 0, 0, 0), (.01, 0, 0, 0), (.045, 0, -.08, 0)]), ((0, 1.23, .09), 'x', [(0, 0), (.03, 0), (.10, 130)])], way=[(.5, .6, 'chest')]); meta('trunk', hide=.085)
P['rearWin'] = R.panel('rearWin', dict(host='chest', way=[(V('rw0', .20, .04), V('rw1', .31, .04), 'chest', (0, *V('rw', (-.12, -.66), .1)), (-90, 0, 0)), (V('rw2', .27, .03), V('rw3', .40, .03), 'chest')], lock=off(.50, .56, 0, 0, V('rwl', -.02, .05)))); meta('rearWin', z=[.27, .38])
P['cabin'] = R.panel('cabin', dict(host='chest', hinge=[('slide', [(0, 0, 0, 0), (.19, 0, 0, 0), (.28, 0, V('cbu', .05, .03), 0)])], way=[(V('cb0', .34, .04), .52, 'chest')], lock=off(.52, .58, 0, 0, V('cbl', -.09, .06)))); meta('cabin', z=[.36, .52])
# rear quarter and wheel are the shin's armour: they roll forward onto the legs as the back comes up
pan('quarter', .03, host='root', hinge=[DIP], way=[(.22, .37, 'kn')], lock=off(.38, .46, *V('qr', (0, 0, 0), .1))); meta('quarter', z=[.22, .37], f=[.24, .37])
pan('wheelR', .03, host='root', ride='quarter', out=.2, way=[(.255, .37, 'kn')]); meta('wheelR')
pan('floorR', .03, host='root', hinge=[DIP], way=[(.24, .34, 'kn')], lock=off(.76, .88, 0, -.5, -.04)); meta('floorR', z=[.18, .24])
pan('tail', 0, host='root', hinge=[DIP], way=[(V('tl0', .27, .03), V('tl1', .41, .03), 'hips', V('tl', (.28, -.50, -.52), .15), (V('tla', -60, 40), 0, 0)), (.41, .53, 'hips')]); meta('tail', z=[.32, .53])
for n, b in (('floorF', 'chest'), ('floorM', 'hips')): P[n] = R.panel(n, dict(host='chest', way=[(.11, .2, b)])); meta(n, z=[.03, .12])
