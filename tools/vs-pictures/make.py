# The pictures of shoot.js made ready for the page: python3 make.py <dir with *_0.png, *_1.png> [height] [quality] -> writes them into VSP and VSL of src/00-page-head.html
# WebP, not AVIF: the host cannot review AVIF, and a page it cannot review does not open for people outside
import sys,base64,io,re,os
import numpy as np
from PIL import Image
d,H,Q=sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 740,int(sys.argv[3]) if len(sys.argv)>3 else 46
out=[]
for k in 'speed,mixer,g1,g2,g3,g4,g5'.split(','):
    if not os.path.exists(f'{d}/{k}_0.png'):continue
    B,W=(np.asarray(Image.open(f'{d}/{k}_{i}.png').convert('RGB')).astype(float) for i in(0,1))
    a=np.clip(1-(W-B).mean(2)/255,0,1);a[a<.02]=0;c=np.where(a[...,None]>0,B/np.maximum(a[...,None],.02),0)
    im=np.dstack([np.clip(c,0,255),a*255])
    ys,xs=np.where(a>.1);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;im=im[y0:y1,x0:x1]
    # shrunk with the colour weighted by the cover, so no dark rim
    h,w=im.shape[:2];w2=round(w*H/h);pm=im.copy();pm[...,:3]*=pm[...,3:]/255
    ch=[np.asarray(Image.fromarray(pm[...,i].astype(np.float32),'F').resize((w2,H),Image.LANCZOS)) for i in range(4)];al=np.clip(ch[3],0,255);rgb=[np.clip(ch[i]/np.maximum(al/255,.02),0,255) for i in range(3)]
    I=Image.fromarray(np.dstack(rgb+[al]).round().astype(np.uint8),'RGBA');b=io.BytesIO();I.save(b,'WEBP',quality=Q,method=6,alpha_quality=40);open(f'{d}/{k}.webp','wb').write(b.getvalue());I.save(f'{d}/{k}.png')
    print(k,I.size,len(b.getvalue()));out.append(f'{k}:"data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}"')
lst=[]
for k in 'speed,mixer,g1,g2,g3,g4,g5,tow'.split(','):
    if not os.path.exists(f'{d}/{k}_l2.png'):continue
    # what the robot list shows, whole (VSL): stands there until the 3D view is ready, the same size and in the same place
    b=io.BytesIO();Image.open(f'{d}/{k}_l2.png').convert('RGB').resize((1800,810),Image.LANCZOS).save(b,'WEBP',quality=46,method=6);print(k,'list',len(b.getvalue()));lst.append(f'{k}:"data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}"')
if '--dry' not in sys.argv:
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../src/00-page-head.html');s=open(p,encoding='utf8').read();s,n=re.subn(r'const VSP=\{.*?\};',lambda m:'const VSP={'+',\n'.join(out)+'};',s,count=1,flags=re.S)
    assert n==1;s,n=re.subn(r'const VSL=\{.*?\};',lambda m:'const VSL={'+',\n'.join(lst)+'};',s,count=1,flags=re.S);assert n==1;open(p,'w',encoding='utf8').write(s)
