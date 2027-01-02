import os,sys,base64,json
D=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D,'build_car.py')).read())
import numpy as np
dg=C.evaluated_depsgraph_get(); out={}
_L=np.arange(127,90,-.25)[:,None]
def qn(n):                                                    # a normal in three bytes: of all lengths the one that rounds to the truest direction (the game makes it unit long again)
    l=math.sqrt(sum(v*v for v in n)) or 1; v=np.array(n)/l; q=np.round(v*_L/max(abs(v).max(),1e-9)); c=(q@v)/np.linalg.norm(q,axis=1); return tuple(int(x) for x in q[int(c.argmax())])
QN={}
for n,mt in sorted(PARTS.items()):
    o=bpy.data.objects[n]; me=o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); cn=me.corner_normals
    V={};P=[];N=[];I=[]
    for t in me.loop_triangles:
        for li,vi in zip(t.loops,t.vertices):
            co=me.vertices[vi].co; nn=cn[li].vector
            g=(co.x,co.z,-co.y); gn=(nn.x,nn.z,-nn.y)
            kn=(round(gn[0],5),round(gn[1],5),round(gn[2],5))
            if kn not in QN: QN[kn]=qn(kn)
            q=(round(g[0]*32767/4),round(g[1]*32767/4),round(g[2]*32767/4))+QN[kn]
            k=V.get(q)
            if k is None: k=V[q]=len(V); P.extend(q[:3]); N.extend(q[3:])
            I.append(k)
    nv=len(V); idx=np.array(I,dtype=np.uint16 if nv<65536 else np.uint32)
    out[n]={'m':mt,'p':base64.b64encode(np.array(P,dtype=np.int16).tobytes()).decode(),'n':base64.b64encode(np.array(N,dtype=np.int8).tobytes()).decode(),
            'i':base64.b64encode(idx.tobytes()).decode(),'w':4 if nv>=65536 else 2,'s':4}
    print(n,'verts',nv,'tris',len(I)//3)
json.dump(out,open(os.path.join(D,'car.json'),'w'))
print('size',os.path.getsize(os.path.join(D,'car.json')))
