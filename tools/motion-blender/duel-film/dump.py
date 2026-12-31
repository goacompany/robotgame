import json,os,time
B='box';f=B+'/%d.job'%int(time.time()*1000);open(f+'.t','w').write(json.dumps(dict(clips="window.__rg="+(__import__("sys").argv[1] if len(__import__("sys").argv)>1 else "null")+";"+open("dump.js").read())));os.rename(f+'.t',f)
while not os.path.exists(f+'.done'):time.sleep(.2)
s=open(f+'.done').read();os.remove(f+'.done')
if not s.startswith('clips in {'):print(s[:500]);raise SystemExit
open('dump.json','w').write(s[9:]);print(len(s))
