# the ages of wake.py under one another (the youngest on top, the blade's tip up) -> one grey WebP, src/12a2-wake-data.js
# python pack_wake.py <dir> [quality]
import sys,os,io,base64,numpy as np
from PIL import Image
d=sys.argv[1];Q=int(sys.argv[2]) if len(sys.argv)>2 else 60;R=[]
for i in range(4):
    w=np.load(f'{d}/w{i}.npy')[::-1,:,0];h=w.shape[0];e=np.minimum(np.arange(h),np.arange(h)[::-1]);R.append(np.sqrt(np.clip(w/np.percentile(w,99.6),0,1))*np.clip(e/6.,0,1)[:,None])
a=np.concatenate(R);b=io.BytesIO();Image.fromarray((a*255+.5).astype(np.uint8)).convert('RGB').save(b,'WEBP',quality=Q,method=6);b=b.getvalue()
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','src','12a2-wake-data.js')
open(p,'w').write('// The fire a burning blade leaves in the air (tools/fx-blender/wake.py, solved in 3D): four ages under one another, each repeats along the way; square root of the glow\nconst FXW_IMG="%s";\n'%base64.b64encode(b).decode());print(a.shape,len(b),'bytes')
