import json,os,time
B=os.environ.get('BX','box');f=B+'/%d.job'%int(time.time()*1000);open(f+'.t','w').write(json.dumps(dict(clips="window.__D="+open("d.json").read()+";"+open("setup.js").read()+";window.__rg="+(__import__("sys").argv[1] if len(__import__("sys").argv)>1 else "null")+";"+open("dump.js").read())));os.rename(f+'.t',f)
while not os.path.exists(f+'.done'):time.sleep(.2)
s=open(f+'.done').read();os.remove(f+'.done')
if not s.startswith('clips in {'):print(s[:500]);raise SystemExit
open(__import__('sys').argv[2] if len(__import__('sys').argv)>2 else 'dump.json','w').write(s[9:]);print(len(s))
