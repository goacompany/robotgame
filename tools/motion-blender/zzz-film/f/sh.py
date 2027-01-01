# sh.py out.jpg f0 f1 n cols yaw dist [w h]
import sys,json,subprocess
o,a,b,n,c,y,d=sys.argv[1:8];w,h=(sys.argv[8:10]+[300,230])[:2] if len(sys.argv)>8 else (300,230);cam=[[0,float(y),float(d),2.6],[99,float(y),float(d),2.6]] if y!='x' else None
q=dict(cols=int(c),w=int(w),h=int(h));
if cam:q['cam']=cam
subprocess.run([sys.executable,'d.py',o,'%f/%f/%s'%(float(a)/60,float(b)/60,n),json.dumps(q)])
