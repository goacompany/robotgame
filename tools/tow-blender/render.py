# pictures of the truck: python render.py out "az,elev,dist[,lx,ly,lz] ..." [width height samples]
import os, sys, math
D = os.path.dirname(os.path.abspath(__file__)); 
if os.environ.get('BLEND'):         # the saved truck, without building it again
    exec(open(os.path.join(D, 'kit_t.py')).read()); bpy.ops.wm.open_mainfile(filepath=os.path.join(D, 'tow-car.blend')); C = bpy.context; SC = C.scene
else: exec(open(os.path.join(D, 'build_tow.py')).read())
if os.environ.get('LOOSE'): exec(open(os.path.join(D, 'loose.py')).read())
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, 'tow-car.blend'), compress=True)
a = sys.argv[1:]; out = a[0]; views = a[1].split(); W = int(a[2]); H = int(a[3]); spp = int(a[4])
w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
E_ = rp.color_ramp.elements; E_[0].position = 0; E_[0].color = (.30, .31, .33, 1); E_[1].position = 1; E_[1].color = (.42, .52, .70, 1)
for pos, col in ((.06, (.80, .83, .88, 1)), (.22, (.55, .62, .74, 1))): e = E_.new(pos); e.color = col
bg.inputs[1].default_value = 1.0
def light(t, loc, e, size, col=(1, 1, 1)):
    l = bpy.data.lights.new('l', t); l.energy = e; l.color = col
    if t == 'AREA': l.size = size
    if t == 'SUN': l.angle = .12
    o = bpy.data.objects.new('l', l); SC.collection.objects.link(o); o.location = G(*loc); o.rotation_euler = (-G(*loc)).to_track_quat('-Z', 'Y').to_euler(); return o
light('SUN', (5, 8, 4), 2.6, 0, (1, .96, .9)); light('AREA', (7, 3, 6), 260, 5); light('AREA', (-7, 4, -2), 200, 4, (.82, .88, 1)); light('AREA', (0, 6, -8), 180, 3)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60); fl = link(bm, 'floor'); fm = bpy.data.materials.new('floor'); fm.use_nodes = True; b = fm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.23, .235, .245, 1); b.inputs['Roughness'].default_value = .55; fl.data.materials.append(fm)
fl.location.z = -.002
SC.render.engine = 'CYCLES'; SC.cycles.samples = spp; SC.cycles.use_denoising = True; SC.cycles.device = 'CPU'; SC.render.resolution_x = W; SC.render.resolution_y = H
SC.view_settings.view_transform = 'AgX'; SC.view_settings.look = 'AgX - Medium High Contrast'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); SC.collection.objects.link(cam); SC.camera = cam; cam.data.lens = 85
for i, v in enumerate(views):
    q = [float(x) for x in v.split(',')]; az, el, d = q[:3]; at = Vector(q[3:6]) if len(q) > 3 else Vector((0, 1.3, -.15)); az, el = math.radians(az), math.radians(el)
    p = at + Vector((math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el))) * d; cam.location = G(*p); cam.rotation_euler = (G(*at) - G(*p)).to_track_quat('-Z', 'Y').to_euler()
    SC.render.filepath = '%s%d.png' % (out, i); bpy.ops.render.render(write_still=True)
