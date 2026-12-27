"""Sparks knocked off steel, two flip-books for 12a4-spark-data.js (no fire, no smoke, only glowing chips of metal).
 hit: a fist on armour, a crown of sparks all round an upright axis (the card faces the camera);  cut: a blade dragged through it, a stream along +x that
 forks at its ends the way burning steel does. Every spark flies with drag (and weight in 'hit'), is drawn as long as the shutter is open, and is rendered
 as a glowing ribbon with Blender Cycles.   run: python sparks.py OUTDIR   (bpy 5) """
import bpy,numpy as np,sys,os,base64,io,json
from PIL import Image,ImageFilter
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
BOOK={'hit':dict(n=16,w=224,h=224,r=9),'cut':dict(n=16,w=340,h=136,r=6)}
def sparks(kind,rng):
    L=[]  # start time, pos, vel, drag, gravity, life, width, heat
    def add(t0,p,v,k,g,life,w,h):L.append((t0,np.array(p,float),np.array(v,float),k,g,life,w,h))
    N=330 if kind=='hit' else 420
    J=[(rng.uniform(0,6.283),rng.uniform(.18,.5),rng.uniform(.4,1.2)) for _ in range(7)]  # a blow never throws evenly: a few strong jets, gaps between them
    for i in range(N):
        big=rng.random()<.16;k=rng.uniform(2.6,5.2);life=rng.uniform(.28,.62) if not big else rng.uniform(.55,1.0);w=rng.uniform(.0022,.0042) if not big else rng.uniform(.005,.0085);h=rng.uniform(.5,1) if not big else rng.uniform(.9,1.5)
        if kind=='hit':
            a=rng.uniform(0,2*np.pi);el=rng.normal(.2,.6);sp=(.25+.75*rng.random())*1.12*k;d=np.array([np.cos(a)*np.cos(el),np.sin(el),np.sin(a)*np.cos(el)]);an=np.arctan2(d[1],d[0]);sp*=min(1.12,.42+sum(q*np.exp(-(((an-c+np.pi)%6.2832-np.pi)/wd)**2) for c,wd,q in J));t0=rng.uniform(0,.035);p=d*.02;v=d*sp;g=rng.uniform(.5,1.0)
        else:
            t0=rng.random()**1.3*.3;s=.05 if rng.random()<.72 else .15;d=np.array([1,rng.normal(0,s),rng.normal(0,s)]);d/=np.linalg.norm(d);sp=(.25+.75*rng.random()**.9)*1.82*k;p=np.array([-.95,rng.normal(0,.008),0]);v=d*sp;g=0
        add(t0,p,v,k,g,life,w,h)
        if rng.random()<(.24 if kind=='hit' else .34): # the chip bursts: a small star of finer ones
            tf=life*rng.uniform(.45,.9);e=np.exp(-k*tf);pf=p+v*(1-e)/k+np.array([0,-g*tf*tf/2,0]);vf=v*e
            for j in range(rng.integers(4,8)):
                q=rng.normal(0,1,3);q/=np.linalg.norm(q);add(t0+tf,pf,vf*.7+q*rng.uniform(.25,.75),5,g,rng.uniform(.1,.24),rng.uniform(.0018,.0032),rng.uniform(.6,1.1))
    return L
def ribbons(L,t,sh,asp):
    V=[];F=[];C=[]
    for t0,p,v,k,g,life,w,h in L:
        a=t-t0
        if a<=0 or a-sh>=life:continue
        u=np.linspace(max(0,a-sh),min(a,life),5)[:,None];X=p+v*(1-np.exp(-k*u))/k;X[:,1]-=g*u[:,0]**2/2
        d=X[-1,:2]-X[0,:2];l=np.hypot(*d)
        if l<w:d=np.array([w,0]);X[-1,0]+=w;l=w
        n=np.array([-d[1],d[0]])/l*w;z=float(p[2]+v[2]*.1);b=len(V)
        for i in range(5):
            f=i/4;hw=(.25+.75*f);c=h*max(0,1-u[i,0]/life)**.9*(.12+.88*f*f)
            for s in(-1,1):V.append((X[i,0]+n[0]*hw*s,X[i,1]+n[1]*hw*s,z*.2));C.append((c,c,c,1))
        for i in range(4):F.append((b+2*i,b+2*i+1,b+2*i+3,b+2*i+2))
    return V,F,C
sc=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);cam.location=(0,0,5);cam.data.type='ORTHO';cam.data.ortho_scale=2;sc.camera=cam
m=bpy.data.materials.new('s');m.use_nodes=True;T=m.node_tree;T.nodes.clear();A=T.nodes.new('ShaderNodeAttribute');A.attribute_name='h';E=T.nodes.new('ShaderNodeEmission');Q=T.nodes.new('ShaderNodeBsdfTransparent');P=T.nodes.new('ShaderNodeAddShader');O=T.nodes.new('ShaderNodeOutputMaterial')
T.links.new(A.outputs['Color'],E.inputs['Color']);T.links.new(E.outputs[0],P.inputs[0]);T.links.new(Q.outputs[0],P.inputs[1]);T.links.new(P.outputs[0],O.inputs['Surface'])
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=0
R=sc.render;R.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.cycles.transparent_max_bounces=96;sc.cycles.pixel_filter_type='BLACKMAN_HARRIS';sc.view_settings.view_transform='Raw';R.image_settings.file_format='OPEN_EXR';R.image_settings.color_depth='32';R.film_transparent=False
meta={};planes=[];y=0
for kind,B in BOOK.items():
    rng=np.random.default_rng(5);L=sparks(kind,rng);n,W,H=B['n'],B['w'],B['h'];R.resolution_x=W*3;R.resolution_y=H*3;R.resolution_percentage=100
    rows=-(-n//B['r']);sheet=np.zeros((rows*H,2048),np.uint8)
    for f in range(n):
        t=.02+(f/(n-1))**1.25*.95;V,F,C=ribbons(L,t,.1*(1-.5*t) if kind=='hit' else .042,H/W);me=bpy.data.meshes.new('m');me.from_pydata(V,[],F);at=me.color_attributes.new('h','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.array(C,np.float32).ravel());me.materials.append(m);o=bpy.data.objects.new('o',me);sc.collection.objects.link(o)
        R.filepath=f'{OUT}/{kind}{f:02d}.exr';bpy.ops.render.render(write_still=True);bpy.data.objects.remove(o);im=bpy.data.images.load(R.filepath);im.colorspace_settings.name='Non-Color';a=np.array(im.pixels[:],np.float32).reshape(H*3,W*3,4)[::-1,:,0];bpy.data.images.remove(im);os.remove(R.filepath)
        a=a.reshape(H,3,W,3).mean((1,3))*2.2
        def blur(x,s):
            r=int(s*3)+1;k=np.exp(-np.arange(-r,r+1)**2/(2*s*s));k/=k.sum();x=np.apply_along_axis(lambda q:np.convolve(q,k,'same'),0,x);return np.apply_along_axis(lambda q:np.convolve(q,k,'same'),1,x)
        a=a+blur(a,2.2)*.35  # the lens
        yy,xx=np.mgrid[0:H,0:W];e=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy))/7.;a*=np.clip(e,0,1)
        sheet[f//B['r']*H:(f//B['r']+1)*H,f%B['r']*W:(f%B['r']+1)*W]=(np.sqrt(np.clip(a,0,1))*255+.5).astype(np.uint8)
    meta[kind]={'n':n,'w':W,'h':H,'x':0,'y':1304+y,'r':B['r'],'s':[1]*n,'z':[0]*n,'p':[[1,0,y,min(2048,B['r']*W),rows*H]]};planes.append(sheet);y+=rows*H
im=Image.fromarray(np.vstack(planes));im.save(f'{OUT}/sparks.png');b=io.BytesIO();im.convert('RGB').save(b,'WEBP',quality=62,method=6);open(f'{OUT}/sparks.webp','wb').write(b.getvalue());open(OUT+'/12a4-spark-data.js','w').write('// Sparks of fists and blades (tools/fx-blender/sparks.py, rendered with Blender Cycles): two more flip-books, laid under the first ones in the same texture\nObject.assign(FXB,%s);\nconst FXS_IMG="%s";\n'%(json.dumps(meta,separators=(',',':')),base64.b64encode(b.getvalue()).decode()));print('OK',im.size,len(b.getvalue()))
