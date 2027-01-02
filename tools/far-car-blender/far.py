"""Ordinary cars seen from further off: the game's own five cars (positions and colours read out of the page as K.npz), without what cannot be seen from
outside (the robot folded up in them), welded and decimated with Blender. Decimation tears small holes, so a closed hull just under the skin (voxels of
the inside, coloured like the skin over it) fills the body, and the four wheels are made anew: tyre, rim, spokes.   run: python far.py IN.npz OUT.npz TRIANGLES   (bpy 5) """
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
z=np.load(sys.argv[1]);P=z['p'];C=z['c'].round(3);T=int(sys.argv[3]);W=.004 if T>2000 else .02;pal,ci=np.unique(C,axis=0,return_inverse=True);ci=ci.ravel()
if T<=2000:n0=np.linalg.norm(P.max(1)-P.min(1),axis=1)>.035;P,ci=P[n0],ci[n0]  # no small pieces
P0,ci0=P.copy(),ci.copy();col=lambda *c:int(np.argmin(np.abs(pal-np.array(c)).sum(1)));cen=P.mean(1);q=(cen[:,1]<.03)&(ci==col(.031,.031,.035));WZ=float((P[q][:,:,2].max()+P[q][:,:,2][P[q][:,:,2]>0].min())/2)
wh=np.zeros(len(P),bool)
for z0 in(WZ,-WZ):wh|=(np.hypot(P[:,:,1]-.42,P[:,:,2]-z0).max(1)<.43)&(np.abs(cen[:,0])>.55)
P,ci=P[~wh],ci[~wh]
n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(n,axis=1);ok=A>1e-9;P,ci,n,A=P[ok],ci[ok],n[ok]/A[ok,None],A[ok]
bv=BVHTree.FromPolygons([tuple(map(float,v)) for v in P.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(P))]);rng=np.random.default_rng(1);D=[]
for i in range(44):
    y=-.12+1.1*(i+.5)/44;a=i*2.39996;r=max(0,1-y*y)**.5;D.append(np.array([r*np.cos(a),min(y,1),r*np.sin(a)]))
D=np.array(D);cen=P.mean(1);vis=np.zeros(len(P),bool)
for i in range(len(P)):
    d=D@n[i]
    for j in np.argsort(-d):
        if d[j]<.03:break
        if bv.ray_cast(Vector(cen[i]+n[i]*.0015),Vector(D[j]))[0] is None:vis[i]=True;break
P,ci=P[vis],ci[vis];me=bpy.data.meshes.new('c');me.from_pydata(P.reshape(-1,3).tolist(),[],[(3*i,3*i+1,3*i+2) for i in range(len(P))])
for i in range(len(pal)):me.materials.append(bpy.data.materials.new(str(i)))
me.polygons.foreach_set('material_index',ci.astype(np.int32));bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=W);bm.to_mesh(me);bm.free()
o=bpy.data.objects.new('c',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o
f=len(me.polygons);m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,T/f);m.use_collapse_triangulate=True
ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();ev.polygons.foreach_set('use_smooth',np.ones(len(ev.polygons),bool));ev.set_sharp_from_angle(angle=.75);ev.calc_loop_triangles()
V={};vs=[];ix=[]
def take(ev,mats):
    co=[v.co[:] for v in ev.vertices];N=[c.vector[:] for c in ev.corner_normals];tag=len(V)
    for t in ev.loop_triangles:
        for l,v in zip(t.loops,t.vertices):
            k=(tag,v,tuple(round(a*12) for a in N[l]),mats[t.polygon_index])
            if k not in V:V[k]=len(vs);vs.append((co[v],N[l],k[3]))
            ix.append(V[k])
take(ev,[p.material_index for p in ev.polygons])
# ---- the hull
h=.05;lo=np.array([-1.2,.1,-2.8]);D3=np.array([48,32,112]);G=np.zeros(D3,bool)
for m in(6,):
    u=np.array([(a/m,b/m) for a in range(m+1) for b in range(m+1-a)])
    for t in P:
        e=max(np.linalg.norm(t[1]-t[0]),np.linalg.norm(t[2]-t[0]),np.linalg.norm(t[2]-t[1]));k=max(1,int(e/h*1.5));w=np.array([(a/k,b/k) for a in range(k+1) for b in range(k+1-a)])
        x=t[0]+w[:,:1]*(t[1]-t[0])+w[:,1:]*(t[2]-t[0]);g=np.floor((x-lo)/h).astype(int);g=g[((g>=0)&(g<D3)).all(1)];G[g[:,0],g[:,1],g[:,2]]=True
up=lambda A,ax:np.maximum.accumulate(A,ax);dn=lambda A,ax:np.flip(np.maximum.accumulate(np.flip(A,ax),ax),ax)
I=up(G,0)&dn(G,0)&dn(G,1)&up(G,2)&dn(G,2)
def ero(A):
    B=A.copy()
    for ax in range(3):B&=np.roll(A,1,ax)&np.roll(A,-1,ax)
    return B
I=ero(I);xx,yy,zz=[lo[a]+(np.arange(D3[a])+.5)*h for a in range(3)];X,Y,Z=np.meshgrid(xx,yy,zz,indexing='ij')
I&=(Y>.24)&~((np.minimum(np.hypot(Y-.42,Z-WZ),np.hypot(Y-.42,Z+WZ))<.47)&(abs(X)>.66))
for _ in range(40):  # cells that touch only along an edge: filled up, or the decimation tears spikes out of the hull
    n0=int(I.sum())
    for a,b in((0,1),(0,2),(1,2)):
        A_=lambda u,v:np.roll(np.roll(I,-u,a),-v,b);J=A_(0,0)&A_(1,1)&~A_(1,0)&~A_(0,1);I|=np.roll(J,1,a);J=A_(1,0)&A_(0,1)&~A_(0,0)&~A_(1,1);I|=J
    if int(I.sum())==n0:break
F=[];vi={};co=[]
def vid(p):
    if p not in vi:vi[p]=len(co);co.append(tuple(lo+np.array(p)*h))
    return vi[p]
for x,y,z in zip(*np.nonzero(I)):
    for ax in range(3):
        for sg in(0,1):
            q=[x,y,z];q[ax]+=1 if sg else -1
            if 0<=q[ax]<D3[ax] and I[tuple(q)]:continue
            b,c=[(1,2),(2,0),(0,1)][ax];o4=[]
            for s1,s2 in((0,0),(1,0),(1,1),(0,1)):r=[x,y,z];r[ax]+=sg;r[b]+=s1;r[c]+=s2;o4.append(vid(tuple(int(v) for v in r)))
            F.append(o4 if sg else o4[::-1])
hm=bpy.data.meshes.new('h');hm.from_pydata(co,[],F);ho=bpy.data.objects.new('h',hm);bpy.context.scene.collection.objects.link(ho)
sm=ho.modifiers.new('s','SMOOTH');sm.iterations=6;sm.factor=.5;tr=ho.modifiers.new('t','TRIANGULATE');dc=ho.modifiers.new('d','DECIMATE');dc.ratio=(520 if T>2000 else 260)/(2*len(F))
hv=ho.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();hv.polygons.foreach_set('use_smooth',np.ones(len(hv.polygons),bool));hv.calc_loop_triangles()
sk=BVHTree.FromPolygons([tuple(map(float,v)) for v in P.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(P))]);ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);big=np.argsort(-np.bincount(ci,ar,len(pal)))
paint=int([k for k in big if pal[k].max()>.095][0]);HC=[]
for p in hv.polygons:
    r=sk.ray_cast(p.center,p.normal,.6);k=int(ci[r[2]]) if r[0] is not None else paint
    if p.center.y<.95 and abs(p.normal.y)<.8:k=paint if p.center.y>.3 else col(.031,.031,.035)
    HC.append(k)
print('hull',len(F),'->',len(hv.polygons),'furthest point off its cells',round(max(min(np.linalg.norm(np.array(co)-np.array(v.co),axis=1)) for v in hv.vertices),3))
take(hv,HC)
# ---- the wheels
def tri(p,n,c):
    b=len(vs)
    for a in p:vs.append((a,n,c))
    if np.dot(np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0])),n)<0:ix.extend((b,b+2,b+1))
    else:ix.extend((b,b+1,b+2))
def quad(p,n,c):
    b=len(vs)
    for a,m in zip(p,n):vs.append((a,m,c))
    s=np.dot(np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0])),n[0])>0;ix.extend((b,b+1,b+2,b,b+2,b+3) if s else (b,b+2,b+1,b,b+3,b+2))
S=20 if T>2000 else 12;ty,rim,dk=col(.031,.031,.035),col(.706,.725,.753),col(.047,.051,.059)
for sx in(1,-1):
    for zc in(WZ,-WZ):
        P2=lambda r,a,x:(sx*x,.42+r*np.sin(a),zc+r*np.cos(a));U=lambda a,o=0:(sx*o,np.sin(a)*(1-o*o)**.5,np.cos(a)*(1-o*o)**.5);O=(float(sx),0.,0.)
        for i in range(S):
            a,b=2*np.pi*i/S,2*np.pi*(i+1)/S
            quad([P2(.42,a,.75),P2(.42,b,.75),P2(.42,b,.94),P2(.42,a,.94)],[U(a),U(b),U(b),U(a)],ty)
            quad([P2(.42,a,.94),P2(.42,b,.94),P2(.33,b,.98),P2(.33,a,.98)],[U(a,.7),U(b,.7),O,O],ty)
            quad([P2(.33,a,.975),P2(.33,b,.975),P2(.29,b,.955),P2(.29,a,.955)],[O]*4,rim);tri([P2(.3,a,.9),P2(.3,b,.9),P2(0,0,.9)],O,dk)
        for i in range(10):
            a=2*np.pi*i/10;quad([P2(.31,a-.1,.955),P2(.31,a+.1,.955),P2(.05,a+.7,.95),P2(.05,a-.7,.95)],[O]*4,rim)
np.savez(sys.argv[2],p=np.array([v[0] for v in vs]),n=np.array([v[1] for v in vs]),c=np.array([v[2] for v in vs]),i=np.array(ix),pal=pal);print('CARS',sys.argv[1][-5:],'seen',f,'->',len(ix)//3,'tris',len(vs),'points')
