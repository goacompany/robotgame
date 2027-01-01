# fx.py out.jpg cols w h  k1 k2 ... : film frames (by scene frame number) with effects, run through the film clock up to each
import json,sys,os,time
H=os.path.dirname(os.path.abspath(__file__));o,c,w,h=sys.argv[1],*map(int,sys.argv[2:5]);T=json.load(open(H+'/film.json'))['T'];K=[float(x) for x in sys.argv[5:]]
L=[]
for k in K:i=next(i for i,t in enumerate(T) if t>=k/60-1e-6);L.append(i)
f=H+'/'+os.environ.get('BX','box')+'/%d.job'%int(time.time()*1000);json.dump(dict(json=H+'/db.json',out=H+'/'+o,t=T[:L[-1]+1],only=L,w=w,h=h,cols=c,o=dict(fx=1 if 'NOFX' not in os.environ else 0,film=1,own=int('OWN' in os.environ),**(dict(look=json.loads(os.environ['LOOK'])) if 'LOOK' in os.environ else {}))),open(f+'.t','w'));os.rename(f+'.t',f)
while not os.path.exists(f+'.done'):time.sleep(.2)
print(open(f+'.done').read()[:600]);os.remove(f+'.done')
