# The pictures on the screen buttons (V457): photographs of the game's own robots and car, and of a few metal parts built here, in black and white.
# <blender python> buttons.py <folder with the models> <names>   renders those (all without names) into out/ ; `pack` writes out/*.png into src/00-page-head.html
# The models come out of the running game with dump.js (car, idle, blade, gun: Gladion; slab1: Slabshot with his cannon up).
import os
HERE=os.path.dirname(os.path.abspath(__file__))+'/';OUT=HERE+'out/'
import bpy,bmesh,json,base64,sys,math
import numpy as np
from mathutils import Vector,Matrix
D=(sys.argv[1] if len(sys.argv)>1 else '')+'/'
PX=3
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.image_settings.color_mode='RGBA'
    S.render.threads_mode='FIXED';S.render.threads=2
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1);w.node_tree.nodes['Background'].inputs[1].default_value=.22
    return S
MT={}
def mat(v,metal=.35,rough=.38):
    k=(round(v,2),metal)
    if k in MT:
        try:MT[k].name;return MT[k]
        except ReferenceError:pass
    m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(v,v,v,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;MT[k]=m;return m
def load(nm,keep=lambda b,c:True,glass=False):
    d=json.load(open(D+nm+'.json'));lo=[]
    for o in d['o']:
        a=np.frombuffer(base64.b64decode(o['d']),dtype='<f4').reshape(-1,3)
        if not len(a) or o['tr'] and not glass and o['basic']!='MeshStandardMaterial' or o['tr'] and o['basic']=='MeshBasicMaterial':continue
        c=a.reshape(-1,3,3).mean(axis=1)
        if not keep(o['b'],c.mean(axis=0)):continue
        a=np.stack([a[:,0],-a[:,2],a[:,1]],1)# y up -> z up; the robot faces -y
        n=len(a);me=bpy.data.meshes.new('x');me.vertices.add(n);me.vertices.foreach_set('co',a.ravel());me.loops.add(n);me.loops.foreach_set('vertex_index',np.arange(n));me.polygons.add(n//3);me.polygons.foreach_set('loop_start',np.arange(0,n,3));me.update();me.validate()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0006);bm.to_mesh(me);bm.free()
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool));me.set_sharp_from_angle(angle=.5)
        mx=max(o['c']);v=.03+.5*min(1,mx)**.7;me.materials.append(mat(.02,0,.12) if glass and o['tr'] else mat(v));ob=bpy.data.objects.new(o['b'],me);bpy.context.scene.collection.objects.link(ob);lo.append(a)
    B={k:Matrix([[m[0],m[4],m[8],m[12]],[-m[2],-m[6],-m[10],-m[14]],[m[1],m[5],m[9],m[13]],[0,0,0,1]]).to_translation() for k,m in d['bones'].items()}
    return np.concatenate(lo),B
def sun(d,e,size=.3):
    l=bpy.data.lights.new('l','SUN');l.energy=e;l.angle=size;o=bpy.data.objects.new('l',l);o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(o)
def shoot(out,at,frm,scale,w=300,h=None,roll=0):
    h=h or w
    S=bpy.context.scene;c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=scale;o=bpy.data.objects.new('c',c);f=Vector(frm).normalized();o.location=Vector(at)+f*30;q=(-f).to_track_quat('-Z','Y');q=(q.to_matrix()@Matrix.Rotation(math.radians(roll),3,'Z')).to_quaternion();o.rotation_euler=q.to_euler();S.collection.objects.link(o);S.camera=o
    M=q.to_matrix();[sun(M@Vector(d),e) for d,e in(((.5,-.8,-.7),2.7),((-1,.1,.35),4.2),((1,-.2,.5),3.4))]# key from the upper left, a rim from each side
    S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=out;bpy.ops.render.render(write_still=True)

mid=lambda a,B:Vector(((a.min(0)+a.max(0))/2).tolist())
def robot(out,nm,keep,at,frm,scale,roll=0,px=200):
    S=reset();a,B=load(nm,keep);shoot(OUT+out+'.png',at(a,B),frm,scale,px,None,roll)
arm=lambda s:(lambda b,c:b in(f'hand{s}',f'el{s}',f'hands{s}'))
allp=lambda b,c:True
# --- parts built here: outlines pushed up out of the picture plane (x right, y up, z towards the eye), edges rounded
def slab(P,z,h,v,bev=.12,metal=.6,rough=.32,holes=()):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=h/2
    for Q in(P,*holes):
        s=c.splines.new('POLY');s.points.add(len(Q)-1);s.use_cyclic_u=True
        for p,(x,y) in zip(s.points,Q):p.co=(x,y,0,1)
    o=bpy.data.objects.new('s',c);bpy.context.scene.collection.objects.link(o);o.location.z=z+h/2
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o=bpy.context.object
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bmesh.ops.dissolve_limit(bm,angle_limit=.02,verts=bm.verts,edges=bm.edges);bm.to_mesh(o.data);bm.free()
    m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=3;m.limit_method='ANGLE';m.angle_limit=.6;m.harden_normals=False;o.data.materials.clear();o.data.materials.append(mat(v,metal,rough))
    for p in o.data.polygons:p.use_smooth=False
    o.select_set(False);return o
def rnd(P,r,n=5):# round the corners of an outline
    o=[]
    for i,p in enumerate(P):
        a=Vector(P[i-1])-Vector(p);b=Vector(P[(i+1)%len(P)])-Vector(p);k=min(r,a.length*.49,b.length*.49);s=Vector(p)+a.normalized()*k;e=Vector(p)+b.normalized()*k
        for j in range(n+1):
            t=j/n;q=s*(1-t)**2+Vector(p)*2*t*(1-t)+e*t*t;o.append((q.x,q.y))
    return o
box=lambda x,y,X,Y:[(x,y),(X,y),(X,Y),(x,Y)]
def lathe(P,v,n=64,axis='Z',metal=.6,rough=.3,loc=(0,0,0),teeth=0,rot=None):
    bm=bmesh.new();R=[]
    for i in range(n):
        a=2*math.pi*i/n;R.append([bm.verts.new((r*(1-(.05 if teeth and tt and i*teeth*2//n%2 else 0))*math.cos(a),r*(1-(.05 if teeth and tt and i*teeth*2//n%2 else 0))*math.sin(a),z)) for r,z,tt in[(*p,0)[:3] if len(p)<3 else p for p in P]])
    for i in range(n):
        for j in range(len(P)-1):bm.faces.new((R[i][j],R[(i+1)%n][j],R[(i+1)%n][j+1],R[i][j+1]))
    bm.faces.new([r[-1] for r in R]);bm.normal_update();me=bpy.data.meshes.new('l');bm.to_mesh(me);bm.free()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=.6);me.materials.append(mat(v,metal,rough));o=bpy.data.objects.new('l',me);bpy.context.scene.collection.objects.link(o);o.location=loc
    if rot:o.rotation_euler=rot
    return o
def gas():# 66 x 111: a drilled racing pedal on its hinge
    reset();P=rnd([(-2.9,-3.9),(2.9,-3.9),(2.2,5),(-2.2,5)],.7);slab(P,0,.5,.42)
    for i in range(5):
        y=-2.9+i*1.62;w=2.35-(y+3.9)*.075;slab(rnd(box(-w,y,w,y+.92),.3),.45,.42,.1,.13,0,.6)
    slab(rnd(box(-3.05,-5.3,-1.5,-3.3),.25),-.5,.95,.3);slab(rnd(box(1.5,-5.3,3.05,-3.3),.25),-.5,.95,.3);slab(rnd(box(-1.7,-5,1.7,-4.2),.2),-.4,.6,.2)
    shoot(OUT+'gas.png',(0,-.1,0),(0,-.33,1),11.1,66*PX,111*PX)
def brk():# 88 x 88
    reset();slab(rnd(box(-4.1,-4.1,4.1,1.6),.8),0,.5,.42)
    for i in range(6):slab(rnd(box(-3.4+i*1.18,-3.4,-2.5+i*1.18,.9),.28),.45,.42,.1,.13,0,.6)
    slab(rnd([(-.95,1),(.95,1),(.72,4.6),(-.72,4.6)],.3),-1,.8,.3);slab(rnd(box(-1.3,3.5,1.3,4.6),.3),-1.1,1.1,.42)
    shoot(OUT+'brk.png',(0,.1,0),(0,-.33,1),8.8,88*PX,88*PX)
def arrow(k):
    reset();s=-1 if k=='i_left' else 1;A=[(4.3,0),(.1,3.9),(.1,1.75),(-4.1,1.75),(-4.1,-1.75),(.1,-1.75),(.1,-3.9)]
    f=lambda Q:[(x*s,y) for x,y in(Q if s>0 else Q[::-1])];slab(f(rnd(A,.45)),0,1.3,.42,.24)
    I=[(3.0,0),(.95,1.95),(.95,.85),(-3.2,.85),(-3.2,-.85),(.95,-.85),(.95,-1.95)];slab(f(rnd(I,.25)),1.2,.2,.05,.08,0,.6)
    shoot(OUT+k+'.png',(0,0,0),(0,-.34,1),9.0,60*PX,60*PX)
def jump():# the same arrow, off the ground
    reset();A=[(0,4.6),(4,.7),(1.9,.7),(1.9,-2.2),(-1.9,-2.2),(-1.9,.7),(-4,.7)];slab(rnd(A,.45)[::-1],0,1.3,.42,.24)
    slab(rnd([(0,3.3),(2.1,1.35),(1,1.35),(1,-1.5),(-1,-1.5),(-1,1.35),(-2.1,1.35)],.25)[::-1],1.2,.2,.05,.08,0,.6)
    slab(rnd(box(-3,-4.3,3,-3.05),.35),0,1.1,.42,.2);shoot(OUT+'i_jump.png',(0,.1,0),(0,-.34,1),10.6,200,200)
def dash():# Gladion's dash: the boot's way, two broad wedges one behind the other, cut by the wind
    reset()
    for x,k in((-3.3,.82),(.9,1.0)):
        A=[(x-1.5*k,3.7*k),(x+.55*k,3.7*k),(x+3.3*k,0),(x+.55*k,-3.7*k),(x-1.5*k,-3.7*k),(x+1.1*k,0)][::-1];slab(rnd(A,.35),0,1.3,.42,.22)
        I=[(x-.3*k,2.95*k),(x+.25*k,2.95*k),(x+2.45*k,0),(x+.25*k,-2.95*k),(x-.3*k,-2.95*k),(x+1.85*k,0)][::-1];slab(rnd(I,.15),1.2,.2,.05,.06,0,.6)
    shoot(OUT+'i_dash.png',(-.2,0,0),(0,-.34,1),10.6,200,200)
def dodge():# the way past: an arrow that swings round a post
    reset();import math as m
    c=(-.9,-1.0);a=[m.radians(200-i*9) for i in range(22)]
    O=[(c[0]+4.1*m.cos(t),c[1]+4.1*m.sin(t)) for t in a];N=[(c[0]+2.25*m.cos(t),c[1]+2.25*m.sin(t)) for t in a]
    Q=O+[(4.55,-1.3),(2.3,-4.5),(.05,-1.3)]+N[::-1];slab(rnd(Q,.12)[::-1] if 0 else Q[::-1],0,1.3,.42,.2)
    O=[(c[0]+3.6*m.cos(t),c[1]+3.6*m.sin(t)) for t in a];N=[(c[0]+2.75*m.cos(t),c[1]+2.75*m.sin(t)) for t in a];Q=O+[(3.5,-1.75),(2.3,-3.45),(1.1,-1.75)]+N[::-1];slab(Q[::-1],1.2,.2,.05,.06,0,.6)
    slab(rnd(box(-1.75,-4.4,-.05,.0),.35),0,1.5,.42,.22);shoot(OUT+'i_dodge.png',(0,-.1,0),(0,-.34,1),10.6,200,200)
def nitro():# the bottle
    reset();lathe([(0,-4.6),(1.5,-4.6),(1.9,-4.2),(1.9,1.3),(1.75,2),(1.3,2.55),(.8,2.8),(.62,3.1),(.62,3.5)],.45)
    for z in(-3.1,.1):lathe([(1.9,z),(2.04,z+.08),(2.04,z+.75),(1.9,z+.83)],.07,metal=.3,rough=.5)
    lathe([(0,3.4),(.95,3.4),(.95,4.0),(.5,4.05),(.5,4.5),(0,4.5)],.3);lathe([(0,-.25),(1.15,-.25,1),(1.3,0,1),(1.15,.25,1),(0,.3)],.42,teeth=10,loc=(0,0,4.75))
    lathe([(0,0),(.3,0),(.3,1.3),(.42,1.3),(.42,1.8),(0,1.8)],.35,loc=(.6,0,3.72),rot=(0,math.pi/2,0));shoot(OUT+'i_nitro.png',(0,0,.25),(.15,-1,.32),9.3,200,200,38)
def knob():# the cap of a stick, hollowed for the thumb
    reset();lathe([(3.4,-1.5),(4.3,-1.1,1),(4.55,-.2,1),(4.3,.6,1),(3.85,.9),(3.3,.85),(2.2,.35),(1,-.05),(.01,-.12)],.3,n=96,metal=.15,rough=.45);lathe([(3.0,.72),(3.05,.95),(2.75,.9),(2.7,.55)],.5,n=96)
    shoot(OUT+'knob.png',(0,0,0),(0,-.12,1),9.6,56*PX,56*PX)
# --- hands and weapons built to be read at the size of a fingertip: few, big, square-cut parts, light metal on dark gaps
cut=lambda P,r:rnd(P,r,1)
LT,MD,DK=.5,.2,.03
def part(P,z,h,v=LT,r=.35,bev=.13):return slab(cut(P,r),z,h,v,bev*.8,.55 if v>.1 else 0,.3 if v>.1 else .6)
def look(k,at,frm,scale,roll=0):# as shoot, but y stays up on the picture
    z=Vector(frm).normalized();y=(Vector((0,1,0))-z*z.y).normalized();M=Matrix((y.cross(z),y,z)).transposed()@Matrix.Rotation(math.radians(roll),3,'Z');S=bpy.context.scene;c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=scale;o=bpy.data.objects.new('c',c);o.location=Vector(at)+z*30;o.rotation_euler=M.to_euler();S.collection.objects.link(o);S.camera=o
    [sun(M@Vector(d),e,.12) for d,e in(((.55,-.75,-.42),3.6),((-1,.1,.35),3.2),((1,-.2,.5),2.4))];S.render.resolution_x=S.render.resolution_y=200;S.render.filepath=OUT+k+'.png';bpy.ops.render.render(write_still=True)
def rbox(cx,cy,w,h,a):# a box turned by a degrees
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return[(cx+x*c-y*s,cy+x*s+y*c) for x,y in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))]
def fist(k):# a raised fist from the fingers' side: four fingers, the thumb across them, the wrist
    reset();W,TOP=dict(speed=(1.62,(3.3,3.95,3.75,3.05)),mixer=(2.0,(3.5,3.7,3.7,3.5)),force=(1.62,(3.2,3.6,3.6,3.2)))[k];X=[(i-1.5)*W for i in range(4)];w=W-.22;e=2*W
    part([(-e+.1,-2.6),(e-.1,-2.6),(e-.1,2.9),(-e+.1,2.9)],-1.2,1.3,DK)# the dark behind the gaps
    for i,x in enumerate(X):
        t=TOP[i]
        if k=='speed':part([(x-w/2,1.35),(x+w/2,1.35),(x+w/2,t-.5),(x+w*.12,t),(x-w/2,t-.25)],-.2,1.7,LT,.2);part(box(x-w/2+.08,-.75,x+w/2-.08,1.15),-.2,1.35,.36,.25)
        elif k=='mixer':part(box(x-w/2,.95,x+w/2,t),-.2,2.1,LT,.5,.2);part(box(x-w/2,-1.1,x+w/2,.72),-.2,1.6,.34,.3,.16)
        else:part(box(x-w/2,1.5,x+w/2,t),-.2,1.3,.36,.4);part(box(x-w/2,-.75,x+w/2,1.3),-.2,1.5,LT,.3)
    if k=='force':part([(-e-.1,2.0),(e+.1,2.0),(e-.35,3.0),(-e+.35,3.0)],1.0,.95,LT,.2)# a bar over the knuckles
    # palm and thumb
    if k=='mixer':
        part([(-e,-3.0),(e,-3.0),(e,-1.0),(-e,-1.0)],-.6,1.7,.3,.5,.2);part([(-e-.45,-2.5),(-e+.9,-3.0),(1.5,-1.75),(2.0,-.7),(1.2,.25),(-.6,.1),(-e+.7,-.3),(-e-.45,-.7)],1.0,1.7,LT,.4,.22);part(box(-e+.2,-5.1,e-.2,-3.25),-1,2.3,LT,.45,.22);part(box(-e+.5,-3.4,e-.5,-2.9),-1,1.6,DK,.1)
    else:
        part([(-e+.1,-1.5),(-e+.9,-3.1),(e-1.1,-3.1),(e,-1.4),(e,-.6),(-e+.1,-.6)],-.5,1.5,.3,.3);part([(-e-.25,-1.9),(-e+.7,-2.5),(1.0,-1.7),(1.75,-.75),(1.1,.25),(-.9,.2),(-e+.5,.25),(-e-.25,-.3)],.9,1.3,LT,.35,.16)
        part(box(-1.75,-3.6,1.75,-3.0),-.8,1.2,DK,.1);a=2.5 if k=='speed' else 2.3
        part([(-a+.45,-5.1),(a-.45,-5.1),(a,-3.4),(-a,-3.4)] if k=='speed' else box(-a,-5.1,a,-3.4),-.7,1.7,LT if k=='speed' else .36,.3,.16)
        if k=='force':part(box(-1.6,-4.65,1.6,-3.95),.9,.5,DK,.15)
    # plates let into the thumb and the wrist, a cut across every finger
    if k=='mixer':part(box(-e+.75,-4.7,e-.75,-3.7),1.2,.35,.2,.25,.06);part([(-e+.2,-2.05),(-.3,-1.45),(.55,-.75),(.2,-.35),(-e+.6,-.85),(-e+.2,-1.0)],2.62,.25,.2,.15,.05)
    else:part([(-e+.35,-1.55),(-.2,-1.25),(.6,-.75),(.3,-.35),(-e+.35,-.6)],2.12,.25,.2,.12,.05)
    if k=='speed':part([(-1.5,-4.75),(1.5,-4.75),(1.75,-3.8),(-1.75,-3.8)],.9,.3,.2,.15,.06)
    for i,x in enumerate(X):part(box(x-w/2-.02,(1.9,2.3,2.2,1.75)[i] if k=='speed' else 1.75 if k=='mixer' else .35,x+w/2+.02,((1.9,2.3,2.2,1.75)[i] if k=='speed' else 1.75 if k=='mixer' else .35)+.16),1.0 if k!='mixer' else 1.4,.56,DK,.02,.02)
    sc=dict(speed=10.6,mixer=11.4,force=10.6)[k];look(f'fist_{k}',(0,-.6,.3),(-.34,.22,1),sc,-10)
def sword():# one broad blade, slanted point, guard and grip; the shape of Gladion's own arm blade
    reset();part([(-1.2,-1.4),(1.2,-1.4),(1.2,3.9),(-1.2,6.9)],-.25,.5,LT,.02,.2);part([(-.28,-1.0),(.18,-1.0),(.18,4.0),(-.28,4.7)],.2,.12,DK,.05,.02)
    part([(-2.3,-2.35),(2.3,-2.35),(2.6,-1.1),(1.2,-1.45),(-1.2,-1.45),(-2.6,-1.1)],-.6,1.2,LT,.15);part(box(-.55,-5,.55,-2.3),-.42,.85,.05,.1)
    for y in(-4.55,-3.85,-3.15):part(box(-.62,y,.62,y+.3),-.5,1,.3,.05,.06)
    part([(-.85,-5.9),(.85,-5.9),(.95,-4.95),(-.95,-4.95)],-.55,1.1,LT,.2);look('sword',(0,.5,0),(.3,-.2,1),12.2,40)
def whirl():# Gladion's great blow: his blade on fire, three long tongues of flame swept back off it
    reset()
    part([(-.95,-2.4),(.95,-2.4),(.95,3.6),(-.95,6.0)],-.35,.7,LT,.02,.18);part([(-.25,-1.9),(.2,-1.9),(.2,3.5),(-.25,4.1)],.32,.14,DK,.02,.02)
    part([(-2.2,-3.3),(2.2,-3.3),(2.5,-2.2),(-2.5,-2.2)],-.55,1.1,LT,.1);part(box(-.55,-5.9,.55,-3.3),-.4,.8,.3,.08,.08)
    def tongue(P,W,z):# a flame along a bent line, fat below and drawn out to a point
        n=18;B=[];C=[]
        for k in range(n+1):
            u=k/n;x,y=[sum(c*p[a] for c,p in zip(((1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3),P)) for a in(0,1)]
            v=min(1,u+.01);x2,y2=[sum(c*p[a] for c,p in zip(((1-v)**3,3*v*(1-v)**2,3*v*v*(1-v),v**3),P)) for a in(0,1)];dx,dy=(x2-x,y2-y) if u<1 else (0,1);l=math.hypot(dx,dy) or 1
            w=W*(.35+1.5*u)*(1-u)**.8 if u<1 else .01;B.append((x-dy/l*w,y+dx/l*w));C.append((x+dy/l*w,y-dx/l*w))
        part(C+B[::-1],z,.7,LT,.02,.2)
    for m in(1,-1):
        f=lambda *P:[(m*x,y) for x,y in P]
        tongue(f((1.5,-1.9),(4.6,-1.2),(3.6,1.6),(5.0,4.2)),1.5,-.5);tongue(f((1.45,.6),(2.9,1.6),(1.9,3.6),(2.9,6.2)),1.05,-.35)
    look('i_whirl',(0,.15,0),(-.2,-.28,1),13.2,38)
def rifle():# the mass-production units: a stubby two-barrel gun, all boxes
    reset();part([(-4.9,-.6),(1.6,-.6),(1.6,1.9),(-3.0,1.9),(-3.3,1.45),(-4.9,1.45)],-.7,1.4,LT,.15,.16)
    for y in(.85,-.35):part(box(1.5,y,5.4,y+.85),-.42,.85,LT,.12,.14);part(box(4.55,y-.12,5.1,y+.97),-.55,1.1,.12,.08,.08)
    part(box(1.6,-.5,2.6,1.75),-.6,1.2,.2,.1)
    for x in(-1.9,-1.0,-.1):part(box(x,.25,x+.45,1.35),.65,.14,DK,.05,.02)
    part([(-3.1,-3.4),(-1.7,-3.4),(-1.3,-.6),(-2.9,-.6)],-.45,.9,.3,.2);part([(-.5,-3.9),(1.0,-3.6),(1.1,-.6),(-.6,-.6)],-.5,1.0,LT,.2);part(box(-.35,-2.9,.85,-2.5),.45,.12,DK,.02,.02);part(box(-.35,-2.0,.85,-1.6),.45,.12,DK,.02,.02)
    part([(-6.0,-1.7),(-5.0,-1.7),(-4.8,1.45),(-6.0,1.45)],-.5,1.0,.3,.2);part(box(-2.4,1.85,.6,2.5),-.25,.5,.3,.15,.08);look('rifle',(-.3,-.6,0),(-.28,.3,1),12.0,-14)
def cannon():# Slabshot: a fat short barrel aimed past the eye, its mouth wide open
    reset();lathe([(0,-4.6),(1.5,-4.6),(2.25,-3.9),(2.35,-1.6),(1.95,-1.3),(1.95,2.1),(2.65,2.4),(2.65,4.3),(2.45,4.5),(1.75,4.5),(1.7,4.2),(1.65,1.0),(0,1.0)],LT,metal=.35,rough=.36)
    lathe([(1.72,4.45),(1.66,1.1),(0,1.05)],.01,metal=0,rough=.9);lathe([(1.97,-.75),(2.3,-.65),(2.3,.15),(1.97,.25)],.05,metal=0,rough=.6);lathe([(2.36,-3.3),(2.5,-3.2),(2.5,-2.5),(2.36,-2.4)],.05,metal=0,rough=.6)
    look('cannon',(0,0,.0),(-.62,-.5,.8),9.6,0)
def shield():# Slabshot's guard: a slab of a shield with a ridge and two bands
    reset();O=[(0,-5),(3.0,-2.9),(3.9,.2),(3.9,4.0),(1.6,4.4),(0,5.0),(-1.6,4.4),(-3.9,4.0),(-3.9,.2),(-3.0,-2.9)];part(O[::1],-.6,1.0,LT,.2,.25)
    f=lambda k:[(x*k,y*k+.02) for x,y in O];part(f(.8),.3,.25,DK,.15,.05);part(f(.7),.4,.6,.32,.15,.2);part([(-.6,-3.3),(0,-3.8),(.6,-3.3),(.75,3.4),(0,3.8),(-.75,3.4)],.9,.6,LT,.1,.18);part([(-3.0,2.75),(0,.9),(3.0,2.75),(3.0,1.2),(0,-.65),(-3.0,1.2)][::-1],.85,.5,LT,.1,.16)
    look('shield',(0,0,0),(.38,-.2,1),11.4)
WHO=dict(speed=('car','idle'),mixer=('car_mixer','bot_mixer'),**{f'g{i}':(f'car_g{i}',f'bot_g{i}') for i in range(1,6)})
def carpic(k):# the whole car, three quarters from the front, filling the disc
    reset();a,B=load(WHO[k][0],glass=True);d=a.max(0)-a.min(0);f=Vector((-.62,-1,.3));shoot(OUT+f'car_{k}.png',mid(a,B)+Vector((0,-.07*d[1],0)),f,(.8 if k=='mixer' else .77)*d[1],200,200)
def botpic(k):# head and chest
    reset();a,B=load(WHO[k][1]);h=B['head'] if 'head' in B else B['chest']+Vector((0,0,1));c=B['chest'];shoot(OUT+f'bot_{k}.png',c.lerp(h,.55),(-.35,-1,.02),2.25 if k!='mixer' else 3,200,200)
LIFT=('i_whirl','fist_speed','fist_mixer','fist_force','rifle','shield')# dull ones are brought up to the same white
def pack():# black and white, more contrast, a little see-through; the round ones are cut to their disc
    import base64,io,re
    from PIL import Image,ImageDraw,ImageFilter
    css=''
    for k in JOBS:
        f=OUT+k+'.png'
        if not os.path.exists(f):print('missing',k);continue
        a=np.asarray(Image.open(f).convert('RGBA')).astype(float)/255;L=a[...,:3].mean(-1);A=a[...,3];q=np.percentile(L[A>.9],90) if k in LIFT or k[:4]=='car_' else 1;L=L*max(1,min(1.7,.66/q));x=np.clip((L-.16)/.6,0,1);x=x*x*(3-2*x)*.6+x*.4;x=.04+.96*x**.95
        im=Image.merge('RGBA',[Image.fromarray((x*255).astype('uint8'))]*3+[Image.fromarray((A*255).astype('uint8'))])
        if k not in('i_left','i_right','gas','brk','knob'):
            im=im.resize((186,186),Image.LANCZOS);m=Image.new('L',(744,744));ImageDraw.Draw(m).ellipse((12,12,731,731),fill=255);m=m.resize(im.size,Image.LANCZOS);al=np.asarray(im.getchannel('A')).astype(float)*np.asarray(m)/255;im.putalpha(Image.fromarray(al.astype('uint8')))
        im=im.filter(ImageFilter.UnsharpMask(1.2,70,2));b=io.BytesIO();im.save(b,'WEBP',quality=72,alpha_quality=70,method=6);css+=f"--p-{k}:url(data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()});"
    p=HERE+'../../src/00-page-head.html';s=open(p,encoding='utf8').read();a,b='/*ui-plates*/','/*ui-plates end*/';i=s.index(a)+len(a);s=s[:i]+':root{'+css+'}'+s[s.index(b):];open(p,'w',encoding='utf8').write(s);print(len(css))
JOBS=dict(fist_speed=lambda:fist('speed'),fist_mixer=lambda:fist('mixer'),fist_force=lambda:fist('force'),rifle=rifle,cannon=cannon,shield=shield,
 i_jump=jump,i_dodge=dodge,i_dash=dash,i_whirl=whirl,
 **{'car_'+k:(lambda k=k:carpic(k)) for k in WHO},**{'bot_'+k:(lambda k=k:botpic(k)) for k in WHO},
 i_nitro=nitro,i_left=lambda:arrow('i_left'),i_right=lambda:arrow('i_right'),gas=gas,brk=brk,knob=knob)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    if sys.argv[1]=='pack':pack();sys.exit()
    for k in sys.argv[2:] or JOBS:JOBS[k]()
