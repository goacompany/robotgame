# tune.py port seconds seed out.json : random search over the V(...) values for the fewest crossings
import sys,os,json,random,subprocess,time,urllib.request
port,sec,seed,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4];random.seed(seed);S='/tmp/claude-0/s/348376429559/scratchpad/';T='/home/user/robotgame/tools/transform-blender/';W=f'{S}v413/tn{port}_'
post=lambda j:urllib.request.urlopen(urllib.request.Request('http://localhost:'+port,j.encode()),timeout=600).read().decode()
eng=open('/home/user/robotgame/src/19a3-transform-clips.js').read().replace('let TFCX=(','TFCX=(',1);env=dict(os.environ,TFOUT=W+'a.json',TFBEST=W+'b.json',TFJS=W+'d.js',TFSPAN=W+'s.json')
U=[i/100 for i in range(3,96)]
def run(b):
    json.dump(b,open(W+'b.json','w'));subprocess.run([S+'v/bin/python',T+'chugo.py'],env=env,capture_output=True);subprocess.run(['python3',T+'mkjs.py'],env=env,capture_output=True)
    r=post('(()=>{'+open(W+'d.js').read()+eng+'\n;return "ok"})()');assert r=='ok',r
    r=post('(()=>{const r=COLL(%s);return JSON.stringify([...r.R].map(([k,v])=>[k,v.length]))})()'%U);L=json.loads(r)
    w=lambda k:.5 if '|*' in k or '*' in k else 1
    pen=sum((( (b[k][i] if isinstance(b[k],list) else b[k])-(d[i] if isinstance(d,list) else d))/sp)**2 for k in b for d,sp in [SP[k]] for i in range(len(d) if isinstance(d,list) else 1)) if b else 0
    return sum(n*w(k) for k,n in L)+.25*pen,L
SP={};post(open(S+'v413/cinst.js').read().replace('(()=>{','(()=>{window.ME="speed";window.CLIP="A";',1))
B=json.load(open(T+'chugo-best.json')) if os.path.exists(T+'chugo-best.json') else {}
b0=B;B={};c,L=run({});SP=json.load(open(W+'s.json'));B={k:([min(y+SP[k][1],max(y-SP[k][1],x)) for x,y in zip(v,SP[k][0])] if isinstance(v,list) else v) for k,v in b0.items() if k in SP};c,L=run(B);print('start',c,flush=True);t0=time.time();n=0;sc=1
while time.time()-t0<sec:
    b=dict(B)
    for k in random.sample(list(SP),random.choice([1,1,2,3])):
        d,sp=SP[k];cur=b.get(k,d);f=lambda x,d0:min(d0+sp,max(d0-sp,x+random.gauss(0,sp*.5)))
        b[k]=[round(f(x,y),3) if random.random()<.7 else x for x,y in zip(cur,d)] if isinstance(d,list) else round(f(cur,d),3)
    try:c2,L2=run(b)
    except Exception as e:print(e);continue
    n+=1
    if c2<c:c,B,L=c2,b,L2;json.dump(B,open(out,'w'))
print(n,'tries, cost',round(c,1));print(sorted(L,key=lambda x:-x[1]));print(json.dumps(B))
