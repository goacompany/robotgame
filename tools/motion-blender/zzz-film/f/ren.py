# three browsers, a third of the film each (each runs its clock from the start so that sparks and dust are the same)
import json,os,sys
W=[int(x) for x in sys.argv[1:]] or [0,1,2]
H=os.path.dirname(os.path.abspath(__file__));T=json.load(open(H+'/film.json'))['T'];n=len(T);os.system('mkdir -p %s/fr'%H);I=lambda k:next(i for i,t in enumerate(T) if t>=k/60-1e-6);c=[0,I(294),I(588),n]
for k,b in enumerate(('box','box2','box3')):
    if k not in W:continue
    f='%s/%s/%d'%(H,b,k);json.dump(dict(json=H+'/db.json',t=T[:c[k+1]],**{'from':c[k]},w=1920,h=1080,dir=H+'/fr',k0=0,o=dict(fx=1,film=1)),open(f+'.t','w'));os.rename(f+'.t',f+'.job')
print(n,c)
