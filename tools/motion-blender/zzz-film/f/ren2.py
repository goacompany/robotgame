# ren2.py box a b : film frames a..b again
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__));T=json.load(open(H+'/film.json'))['T'];B,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);f='%s/%s/r%d'%(H,B,a)
json.dump(dict(json=H+'/db.json',t=T[:b],**{'from':a},w=1920,h=1080,dir=H+'/fr',k0=0,o=dict(fx=1,film=1)),open(f+'.t','w'));os.rename(f+'.t',f+'.job')
