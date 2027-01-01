# the whole fight as keys on two Blender armatures in one scene (60 fps), saved, evaluated by Blender and read back for the game
import sys,json,math,time;sys.path.insert(0,'/home/user/robotgame/tools/motion-blender')
import bpy,rig
from mathutils import Vector,Euler
NB=['waist','chest','neck','head','shR','elR','thR','knR','ftR','shL','elL','thL','knL','ftL'];ALL=['hips']+NB
src,out,blend=sys.argv[1:4];d=json.load(open(src));t0=time.time();ob,sk,W=rig.build();OB={'A':ob}
for S in('R','L'):
    for b in('kn','ft'):
        for c in list(ob.pose.bones[b+S].constraints):ob.pose.bones[b+S].constraints.remove(c)
bpy.ops.object.mode_set(mode='OBJECT');o2=ob.copy();o2.data=ob.data.copy();bpy.context.scene.collection.objects.link(o2);OB['E']=o2;ob.name='Gladion';o2.name='Force'
K=W['hips'].y/3.08 if 'hips' in W else 1;sc=bpy.context.scene;sc.render.fps=60;sc.frame_start=0;sc.frame_end=len(d['A'])-1
stage=bpy.data.objects.new('stage',None);stage.rotation_euler=(math.pi/2,0,0);sc.collection.objects.link(stage)
for k,o in OB.items():
    o.parent=stage;o.rotation_mode='XYZ';P=o.pose.bones
    for f,r in enumerate(d[k]):
        o.location=(r[0]*K,0,r[1]*K);o.rotation_euler=(0,r[2],0);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
        P['hips'].location=[v*K for v in r[3:6]];P['hips'].keyframe_insert('location',frame=f)
        for i,n in enumerate(ALL):b=P[n];b.rotation_euler=rig.basis_euler(n,r[6+3*i:9+3*i]);b.keyframe_insert('rotation_euler',frame=f)
        for n,i in(('handR',51),('handL',55)):b=P[n];b.rotation_euler=rig.basis_euler(n,r[i:i+3]);b.keyframe_insert('rotation_euler',frame=f);b['open']=float(r[i+3]);b.keyframe_insert('["open"]',frame=f)
print('keys set %.1fs'%(time.time()-t0));bpy.ops.wm.save_as_mainfile(filepath=blend,compress=True)
R={'A':[],'E':[]};pv={};worst=0
for f in range(len(d['A'])):
    sc.frame_set(f)
    for k,o in OB.items():
        a,_=rig.read_game(o,ALL,pv.get(k));src_=d[k][f]
        if k not in pv:a,_=rig.read_game(o,ALL,{n:Euler(src_[6+3*i:9+3*i],'ZYX') for i,n in enumerate(ALL)})
        pv[k]=a;h=o.pose.bones['hips'].location/K;row=[o.location.x/K,o.location.z/K,o.rotation_euler.y,*h]
        for n in ALL:row+=list(a[n])
        for i,n in enumerate(ALL):
            q=Euler(src_[6+3*i:9+3*i],'ZYX').to_quaternion().rotation_difference(a[n].to_quaternion()).angle;worst=max(worst,min(q,2*math.pi-q))
        b2,_=rig.read_game(o,['elR','elL','handR','handL'],{**{n:a[n] for n in('elR','elL')},**{n:Euler(src_[i:i+3],'ZYX') for n,i in(('handR',51),('handL',55))}})
        for n,i in(('handR',51),('handL',55)):row+=[*b2[n],src_[i+3]];q=Euler(src_[i:i+3],'ZYX').to_quaternion().rotation_difference(b2[n].to_quaternion()).angle;worst=max(worst,min(q,2*math.pi-q))
        R[k].append([round(float(v),4) for v in row])
d['A'],d['E']=R['A'],R['E'];json.dump(d,open(out,'w'));print('read back, largest turn apart from the keys %.5f rad'%worst,'%.1fs'%(time.time()-t0))
