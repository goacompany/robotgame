# stick.py out.jpg name[:f0:f1[:step]] ...   side+front strips
import sys;sys.path.insert(0,'/tmp/claude-0/s/348376429559/scratchpad/z1')
from bvh import *;from PIL import Image,ImageDraw
CH=[('Hips','Spine1','Neck','Head','Head_end'),('Neck','LeftArm','LeftForeArm','LeftHand'),('Neck','RightArm','RightForeArm','RightHand'),('Hips','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase'),('Hips','RightUpLeg','RightLeg','RightFoot','RightToeBase')]
COL=['#fff','#4af','#f64','#4af','#f64'];W,H=92,120;n=20;R=[]
for a in sys.argv[2:]:
    q=a.split(':');P,G,dt,J=load(q[0]);N=len(P['Hips']);f0=int(q[1]) if len(q)>1 else 1;f1=min(N-1,int(q[2])) if len(q)>2 else N-1;R.append((a,P,f0,f1))
o=Image.new('RGB',(W*n,H*len(R)),'#111');d=ImageDraw.Draw(o)
for r,(a,P,f0,f1) in enumerate(R):
    k=46/LEG(P)
    fw=load(a.split(':')[0])[1]['Hips'][f0][:,2];yy=np.arctan2(fw[0],fw[2]);cy,sy=np.cos(yy),np.sin(yy);o0=P['Hips'][f0];X=lambda p:((p[0]-o0[0])*sy+(p[2]-o0[2])*cy)
    for i in range(n):
        f=int(round(f0+(f1-f0)*i/(n-1)));h=P['Hips'][f];c=(i*W+W/2,r*H+H-8)
        d.line([(i*W,c[1]),(i*W+W,c[1])],fill='#333')
        for C,co in zip(CH,COL):d.line([(c[0]+(X(P[j][f])-X(h))*k,c[1]-P[j][f][1]*k) for j in C],fill=co,width=2)
        d.text((i*W+2,r*H+10),str(f)+' %.1f'%(X(h)*2.79/LEG(P)),fill='#888')
    d.text((2,r*H),a,fill='#ff0')
o.save(sys.argv[1],quality=88);print(o.size,[(a[0],a[3]) for a in R])
