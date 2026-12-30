# The buttons on the screen (V447): colourless and see-through: clear glass plates with a bevelled glass rim and a thin line of white light (no colours: the user's wish).
# <blender python> buttons.py            renders out/*.png and writes them ("pack": only writes; names: only renders those) as webp into src/00-page-head.html (between the "ui-plates" marks)
# 1 unit = 10 css px. Every plate is drawn from straight above, 3 pixels to a css px.
import bpy,math,sys,os,base64,io,re
from PIL import Image,ImageFilter
H=os.path.dirname(os.path.abspath(__file__));OUT=H+'/out';os.makedirs(OUT,exist_ok=True)
WHITE=(1,1,1)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.samples=64;S.cycles.use_denoising=False;S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';S.view_settings.view_transform='Standard'
S.cycles.transparent_max_bounces=16
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links
g=n.new('ShaderNodeTexGradient');tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,math.radians(-60));mp.inputs['Location'].default_value=(.5,0,0);mp.inputs['Scale'].default_value=(.6,.6,.6)
r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.35,.35,.35,1);r.color_ramp.elements[1].color=(1,1,1,1);r.color_ramp.elements.new(.5).color=(.12,.12,.12,1)
l.new(tc.outputs['Generated'],mp.inputs[0]);l.new(mp.outputs[0],g.inputs[0]);l.new(g.outputs[0],r.inputs[0]);l.new(r.outputs[0],n['Background'].inputs[0]);n['Background'].inputs[1].default_value=1.1
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sun.data.energy=2.2;sun.data.angle=.2;sun.rotation_euler=(math.radians(-38),math.radians(-30),0);S.collection.objects.link(sun)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.type='ORTHO';cam.location=(0,0,30);S.collection.objects.link(cam);S.camera=cam
def mat(name,col,metal,rough,alpha,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;p=N['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if emit:p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=emit
    t=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=alpha;L.new(t.outputs[0],x.inputs[1]);L.new(p.outputs[0],x.inputs[2]);L.new(x.outputs[0],N['Material Output'].inputs[0]);return m
FRAME=mat('frame',(.62,.62,.62),1,.22,.42);GLASS=mat('glass',(.02,.02,.02),0,.4,.20);SLAT=mat('slat',(.86,.86,.86),0,.4,.62,.12)
GLYPH=mat('glyph',(.86,.86,.86),0,.4,.9,.25)
def inset(P,d):# a convex outline moved inward by d
    n=len(P);O=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n];e=[]
        for u,v in((a,b),(b,c)):
            k=math.hypot(v[0]-u[0],v[1]-u[1]);nx,ny=-(v[1]-u[1])/k,(v[0]-u[0])/k;e.append((nx,ny,nx*u[0]+ny*u[1]+d))
        (p,q,s),(p2,q2,s2)=e;D=p*q2-q*p2;O.append(((s*q2-q*s2)/D,(p*s2-s*p2)/D))
    return O
objs=[]
def add(V,F,m,bev=0,seg=2):
    me=bpy.data.meshes.new('m');me.from_pydata(V,[],F);me.validate();me.materials.append(m);o=bpy.data.objects.new('o',me);S.collection.objects.link(o);objs.append(o)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(50)
    return o
def ring(P,w,z0,z1,m,bev=0):
    Q=inset(P,w);n=len(P);V=[(*p,z) for z in(z0,z1) for R in(P,Q) for p in R];F=[]
    for i in range(n):
        j=(i+1)%n;F+=[(2*n+i,2*n+j,3*n+j,3*n+i),(i,n+i,n+j,j),(i,j,2*n+j,2*n+i),(n+j,n+i,3*n+i,3*n+j)]
    add(V,F,m,bev)
def slab(P,z0,z1,m,bev=0):
    n=len(P);add([(*p,z) for z in(z0,z1) for p in P],[tuple(range(n,2*n)),tuple(range(n-1,-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,bev)
def flat(P,z,m):add([(*p,z) for p in P],[tuple(range(len(P)))],m)
def poly(w,h,c):# a box with cut corners: (left bottom, right bottom, right top, left top)
    x,y=w/2,h/2;a,b,d,e=c;return[(-x+a,-y),(x-b,-y),(x,-y+b),(x,y-d),(x-d,y),(-x+e,y),(-x,y-e),(-x,-y+a)]
def circ(r,n=72):return[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n)]
def plate(P,light,fw=.42,power=.8,glass=True):
    P=inset(P,.06);ring(P,fw,0,.55,FRAME,.13);q=inset(P,fw+.05);ring(q,.13,.12,.24,mat('l',light,0,.5,.60,power))
    if glass:flat(q,.05,GLASS)
    return inset(q,.13)
def shoot(name,w,h):
    S.render.resolution_x=round(w*30);S.render.resolution_y=round(h*30);cam.data.ortho_scale=max(w,h);S.render.filepath=OUT+'/'+name+'.png';bpy.ops.render.render(write_still=True)
    for o in objs:bpy.data.objects.remove(o)
    objs.clear()
def octo(s):return poly(s,s,[s*.27]*4)
def key(sgn):# half of the wheel: a blunt arrowhead
    P=[(-4,0),(-1.9,-4.3),(3.3,-4.3),(4,-3.6),(4,3.6),(3.3,4.3),(-1.9,4.3)];return P if sgn<0 else[(-x,y) for x,y in P][::-1]
def gas():# a long floor pedal, narrower at the top, its grips pointing forward
    P=[(-1.9,-4.7),(1.9,-4.7),(2.8,-3.8),(2.15,3.9),(1.4,4.7),(-1.4,4.7),(-2.15,3.9),(-2.8,-3.8)];plate(P,WHITE,.38)
    for i in range(5):
        y=-3.75+i*1.44;x=2.05-i*.12;h=1.08;d=.8;V=[(-x,y),(0,y+d),(x,y),(x,y+h),(0,y+d+h),(-x,y+h)]
        for q in((0,1,4,5),(1,2,3,4)):slab([V[k] for k in q],.1,.42,SLAT)
def brake():# a broad pad hanging from its arm, with upright grips
    slab([(-.75,1.75),(.75,1.75),(.6,3.8),(-.6,3.8)],0,.3,FRAME,.12);slab([(-.32,1.8),(.32,1.8),(.24,3.6),(-.24,3.6)],.31,.36,SLAT)
    P=[(x,y-1) for x,y in poly(7.6,5.6,[1.1,1.1,.9,.9])];plate(P,WHITE,.38);b=1.14
    for i in range(5):a=-3.05+i*1.24;slab([(a,-3.05),(a+b,-3.05),(a+b,1.05),(a,1.05)],.1,.42,SLAT,.1)
# the signs on the plates, on a 24 x 24 grid (y down), cut from angular pieces like the robots' armour
# big and solid: every sign fills its plate up to the rim, with only thin gaps between the pieces
R45=lambda P:[(12+(x-y)*.7071,12+(x+y)*.7071) for x,y in P]
turn=lambda P:[(24-x,24-y) for x,y in P]
mir=lambda P:[(24-x,y) for x,y in P]
UP=[[(1,11.4),(5.6,3.4),(13.4,3.4),(13.4,9),(9,9),(7.6,11.4)],[(14.1,.2),(23.4,6.2),(14.1,12.2)]]
LEFT=[(.6,12),(12.6,.8),(12.6,6.6),(23.2,6.6),(23.2,17.4),(12.6,17.4),(12.6,23.2)]
SIGN={'fist':[[(1,4.5),(2.2,3.2),(6.2,3.2),(6.2,11.6),(1,11.6)],[(6.8,2),(7.6,1.2),(11.7,1.2),(11.7,11.6),(6.8,11.6)],[(12.3,1.2),(16.4,1.2),(17.2,2),(17.2,11.6),(12.3,11.6)],[(17.8,3.2),(21.8,3.2),(23,4.5),(23,11.6),(17.8,11.6)],
  [(1,12.2),(13.4,12.2),(16,14.7),(14,17.4),(1,17.4)],[(14.6,12.2),(23,12.2),(23,17.4),(19.2,22.8),(5,22.8),(1.2,18),(14.4,18),(17,14.6)]],
 'blade':[R45(P) for P in([(-.25,-15),(-.25,4),(-3.7,4),(-3.7,-10.5)],[(.25,-15),(3.7,-10.5),(3.7,4),(.25,4)],[(-7.6,4.7),(7.6,4.7),(5.8,8),(-5.8,8)],[(-2,8.7),(2,8.7),(2,13),(0,15),(-2,13)])],
 'gun':[[(1,6.5),(2.6,5),(15.5,5),(17,6.5),(17,13),(2.6,13),(1,11.4)],[(17.7,6.6),(23.3,6.6),(23.3,11.6),(17.7,11.6)],[(4.5,1.6),(12,1.6),(13.6,4.3),(3.2,4.3)],[(3,13.7),(10,13.7),(8,22.6),(1,22.6)],[(10.8,13.7),(17,13.7),(15.2,18),(9.8,18)]],
 'cannon':[[(.8,6.4),(13,4.4),(13,16.2),(.8,14.2)],[(13.7,2),(18.4,2),(18.4,18.6),(13.7,18.6)],[(19.1,6.6),(21.2,6.6),(23.6,10.3),(21.2,14),(19.1,14)],[(2.4,15.4),(12.4,17),(15.5,22.6),(1,22.6)]],
 'jump':[[(12,.8),(23,12),(16.8,12),(16.8,17.8),(7.2,17.8),(7.2,12),(1,12)],[(3,18.8),(21,18.8),(18.8,23),(5.2,23)]],
 'turn':[*UP,*[turn(P) for P in UP]],
 'nitro':[[(12.6,.4),(14.6,5),(19.4,10),(20.8,15),(19.2,19.8),(15.6,23.2),(16.6,18.6),(14.8,14.6),(12,11),(9.2,14.6),(7.4,18.6),(8.4,23.2),(4.8,19.8),(3.2,15),(4.4,10.4),(6.8,7.6),(8,10.2),(10.4,8),(11.6,4.4)],[(12,12.6),(14,15.6),(15.4,18.8),(14.2,22.4),(12,23.6),(9.8,22.4),(8.6,18.8),(10,15.6)]],
 'left':[LEFT],'right':[mir(LEFT)]}
def sign(k):
    for P in SIGN[k]:
        V=[((x-12)*.2,(12-y)*.2) for x,y in P];A=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(V,V[1:]+V[:1]));slab(V if A>0 else V[::-1],0,.3,GLYPH,.07)
    shoot('i_'+k,4.8,4.8)
JOB={**{'i_'+k:(lambda k=k:sign(k)) for k in SIGN},'a':lambda:(plate(octo(8),WHITE),shoot('a',8,8)),
 'kl':lambda:(plate(key(-1),WHITE),shoot('kl',8,8.6)),'kr':lambda:(plate(key(1),WHITE),shoot('kr',8,8.6)),
 'gas':lambda:(gas(),shoot('gas',5.6,9.4)),'brk':lambda:(brake(),shoot('brk',7.6,7.6)),
 'joy':lambda:(plate(circ(6),WHITE,.3),shoot('joy',12,12)),'knob':lambda:(plate(octo(5.2),WHITE,.5),shoot('knob',5.2,5.2))}
for k in(sys.argv[1:] or JOB):
    if k!='pack':JOB[k]()
if len(sys.argv)<2 or sys.argv[1]=='pack':
    css=':root{'
    for k in JOB:
        f=io.BytesIO();im=Image.open(OUT+'/'+k+'.png')
        if k=='joy':im=im.resize((240,240),Image.LANCZOS)
        a=im.getchannel('A').filter(ImageFilter.MedianFilter(3)).point(lambda v:0 if v<6 else round(v/6)*6);im=im.filter(ImageFilter.MedianFilter(3));im.putalpha(a)# the grain would only cost bytes
        im.save(f,'WEBP',quality=70,alpha_quality=80,method=6);css+='--p-'+k+':url(data:image/webp;base64,'+base64.b64encode(f.getvalue()).decode()+');'
    css+='}';p=H+'/../../src/00-page-head.html';s=open(p,encoding='utf8').read();a,b='/*ui-plates*/','/*ui-plates end*/'
    assert a in s;i=s.index(a)+len(a);s=s[:i]+css+s[s.index(b):];open(p,'w',encoding='utf8').write(s);print(len(css))
