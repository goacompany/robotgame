"""python pack.py DIR OUT.js : DIR/0..4.out.npz (the five cars)"""
import sys,numpy as np,base64,json
b=lambda a:base64.b64encode(a.tobytes()).decode();L=[]
for k in range(5):
    z=np.load(f'{sys.argv[1]}/{k}.out.npz');pal=z['pal'];p,i=z['p'],z['i'].reshape(-1,3)
    L.append('{n:%d,p:"%s",m:"%s",c:"%s",i:"%s",q:%s}'%(len(p),b((p*12000).round().astype('<i2')),b((z['n']*127).round().astype(np.int8)),b(z['c'].astype(np.uint8)),b(z['i'].astype('<u2')),json.dumps(pal.round(3).tolist(),separators=(',',':'))))
open(sys.argv[2],'w').write('// The five ordinary cars for a distance (tools/far-car-blender: the near models without their hidden insides, decimated with Blender).\n// n points, p position /12000, m normal /127, c number of the colour in q, i triangles\nconst FCAR=[%s];\n'%',\n'.join(L))
