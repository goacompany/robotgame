import json,os,time
H=os.path.dirname(os.path.abspath(__file__))
def joints(d=None):
    d=d or H+'/d.json';f=H+'/'+os.environ.get('BX','box')+'/%d.job'%int(time.time()*1000);s="window.__D="+open(d).read()+";"+open(H+'/setup.js').read()+";"+open(H+'/jn.js').read();open(f+'.t','w').write(json.dumps(dict(clips=s)));os.rename(f+'.t',f)
    while not os.path.exists(f+'.done'):time.sleep(.1)
    r=open(f+'.done').read();os.remove(f+'.done')
    if not r.startswith('clips in {'):raise SystemExit(r[:600])
    return json.loads(r[9:])
