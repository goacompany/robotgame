# Broken things that fly about in a blast: a lump of broken concrete and a torn piece of armour plate. python debris.py <dest.js>
import bpy,bmesh,sys,json,base64,math,random,numpy as np
from mathutils import Vector,noise
def new():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def finish(bm,name,tris,ang,col):
    me=bpy.data.meshes.new(name);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(me);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,tris/len(me.polygons));bpy.ops.object.modifier_apply(modifier='d');bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang));me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V={};P=[];I=[]
    for t in me.loop_triangles if me.loop_triangles else (me.calc_loop_triangles() or me.loop_triangles):
        for li in t.loops:
            v=me.vertices[me.loops[li].vertex_index].co;n=me.corner_normals[li].vector;c=col(v,n);k=(*[round(q,4) for q in v],*[round(q,2) for q in n])
            if k not in V:V[k]=len(P);P.append((*v,*n,c))
            I.append(V[k])
    a=np.array(P,np.float32);q=np.zeros((len(a),7),np.int16);q[:,:3]=np.round(a[:,:3]*16000);q[:,3:6]=np.round(a[:,3:6]*127);q[:,6]=np.round(np.clip(a[:,6],0,1)*255);print(name,len(a),'verts',len(I)//3,'tris',a[:,:3].min(0),a[:,:3].max(0))
    return dict(n=len(a),v=base64.b64encode(q.tobytes()).decode(),i=base64.b64encode(np.array(I,np.uint16).tobytes()).decode())
def lump():
    new();random.seed(8);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    for k in range(11):# broken along random planes
        n=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized();d=random.uniform(.42,.78);r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=n*d,plane_no=n,clear_outer=True);e=[x for x in r['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]
        if e:bmesh.ops.holes_fill(bm,edges=e)
    bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.16],cuts=2,use_grid_fill=True);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.14],cuts=1);bm.normal_update()
    M={v:(v.co+v.normal*(.10*noise.noise(v.co*2.3+Vector((5,1,2)))+.055*noise.noise(v.co*6.1)-.05*max(0,noise.noise(v.co*3.7+Vector((9,9,1)))-.15)*4)) for v in bm.verts}
    for v,c in M.items():v.co=c
    c=sum((v.co for v in bm.verts),Vector())/len(bm.verts)
    for v in bm.verts:v.co=(v.co-c)*1.25
    return finish(bm,'lump',230,38,lambda v,n:.55+.32*noise.noise(Vector(v)*3.1)+.20*noise.noise(Vector(v)*8)+.12*(Vector(v).length-.8))
def shard():
    new();random.seed(3);bm=bmesh.new();N=13;out=[]
    for k in range(N):# a torn outline
        a=k/N*2*math.pi+random.uniform(-.14,.14);r=random.uniform(.32,.56)*(1.0 if k%3 else 1.12);out.append((math.cos(a)*r*1.15,math.sin(a)*r*.8))
    top=[bm.verts.new((x,y,0)) for x,y in out];bm.faces.new(top);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1);bmesh.ops.triangulate(bm,faces=bm.faces)
    for v in bm.verts:x,y,_=v.co;v.co.z=.20*x*x+.16*x*y-.10*y+.10*abs(x+.12)*(1 if x>-.12 else .4)+.05*noise.noise(Vector((x*4,y*4,1)))# bent over a crease
    g=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:]);
    for v in g['geom']:
        if isinstance(v,bmesh.types.BMVert):v.co.z-=.045
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return finish(bm,'shard',96,32,lambda v,n:1. if n.z>.35 else(.42 if n.z<-.35 else .75))# paint on one side, bare steel behind and at the edges
def road():# a road broken by a heavy blow: slabs tipped up round the middle, dark gaps and cracks running out. radius 1, z up, the road at 0
    new();random.seed(11);S=[(0.05,-.03)]
    for n,r in((6,.36),(10,.72)):
        o=random.random();S+=[(math.cos(a)*q,math.sin(a)*q) for k in range(n) for a,q in[((k+o+random.uniform(-.25,.25))/n*2*math.pi,r*random.uniform(.85,1.15))]]
    rim=[(math.cos(k/17*2*math.pi)*r,math.sin(k/17*2*math.pi)*r) for k in range(17) for r in[random.uniform(.82,1.08)]]
    bm=bmesh.new();tag=bm.verts.layers.float.new('c')
    def flat(P,z,c):
        v=[bm.verts.new((x,y,z)) for x,y in P]
        for q in v:q[tag]=c
        f=bm.faces.new(v);f.normal_update()
        if f.normal.z<0:f.normal_flip()
    flat([(x*.97,y*.97) for x,y in rim],.008,.0)
    for k in range(11):# cracks
        a=(k+random.uniform(-.3,.3))/11*2*math.pi;r=.86;L=random.uniform(.35,.8);w=.03;p=[]
        for j in range(4):p.append((math.cos(a)*r,math.sin(a)*r,a,w*(1-j/3)+.002));r+=L/3;a+=random.uniform(-.13,.13)
        flat([(x-math.sin(b)*h,y+math.cos(b)*h) for x,y,b,h in p]+[(x+math.sin(b)*h,y-math.cos(b)*h) for x,y,b,h in p[::-1]],.006,.0)
    for i,(cx,cy) in enumerate(S):
        P=rim
        for j,(dx,dy) in enumerate(S):# its cell
            if i==j:continue
            nx,ny=dx-cx,dy-cy;d=(nx*(cx+dx)+ny*(cy+dy))/2-.016*math.hypot(nx,ny);Q=[]
            for a,b in zip(P,P[1:]+P[:1]):
                u,v=nx*a[0]+ny*a[1]-d,nx*b[0]+ny*b[1]-d
                if u<=0:Q.append(a)
                if u*v<0:t=u/(u-v);Q.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
            P=Q
            if len(P)<3:break
        if len(P)<3:continue
        r=math.hypot(cx,cy);e=(cx/r,cy/r) if r>.1 else(1,0);T=(.0 if r<.1 else random.uniform(.1,.42) if r<.55 else random.uniform(.05,.26))*(1 if random.random()<.75 else -.5);w=random.uniform(-.1,.1)
        z=lambda x,y:max(.016,(.03 if r<.1 else .035)+T*((x-cx)*e[0]+(y-cy)*e[1])+w*((y-cy)*e[0]-(x-cx)*e[1]))
        m=(sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P));c=random.uniform(.10,.15);g=[(m[0]+(x-m[0])*.93,m[1]+(y-m[1])*.93) for x,y in P]
        a=[bm.verts.new((x,y,z(x,y))) for x,y in g];b=[bm.verts.new((x,y,z(x,y)-.014)) for x,y in P];d=[bm.verts.new((x,y,-.03)) for x,y in P]
        for q in a:q[tag]=c
        for q in b:q[tag]=.5+random.uniform(-.08,.08)
        for q in d:q[tag]=.12
        n=len(P);F=[bm.faces.new(a)]+[bm.faces.new((k[h],k[(h+1)%n],l[(h+1)%n],l[h])) for k,l in((b,a),(d,b)) for h in range(n)]
        for q in F:q.normal_update()
    K={tuple(round(q,4) for q in v.co):v[tag] for v in bm.verts}
    return finish(bm,'road',1e9,20,lambda v,n:K.get(tuple(round(q,4) for q in v),.2))
if len(sys.argv)>2:# one model into the file that is there: debris.py <dest.js> road
    t=open(sys.argv[1]).read();i=t.index('{');D=json.loads(t[i:t.rindex('}')+1]);D[sys.argv[2]]=globals()[sys.argv[2]]();open(sys.argv[1],'w').write(t[:i]+json.dumps(D)+';\n');sys.exit()
R={'lump':lump(),'shard':shard(),'road':road()}
open(sys.argv[1],'w').write('// broken concrete and torn plate (tools/fx-blender/debris.py): int16 x y z /16000, normal /127, shade /255; uint16 indices\nconst FXD=%s;\n'%json.dumps(R,separators=(',',':')));print(sum(len(v['v'])+len(v['i']) for v in R.values()))
