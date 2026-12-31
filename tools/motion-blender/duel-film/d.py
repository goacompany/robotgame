import sys,json,os,time
H=os.path.dirname(os.path.abspath(__file__));B=H+'/box'
def run(j,t=110):
    f=B+'/%d.job'%int(time.time()*1000);open(f+'.t','w').write(json.dumps(j));os.rename(f+'.t',f);t0=time.time()
    while not os.path.exists(f+'.done'):
        time.sleep(.15)
        if time.time()-t0>t: print('TIMEOUT');return
    print(open(f+'.done').read()[:2500]);os.remove(f+'.done')
if sys.argv[1]=='js': run(dict(clips=sys.argv[2]))
else:
    a,b,n=[float(x) for x in sys.argv[2].split('/')];n=int(n);o=json.loads(sys.argv[3]) if len(sys.argv)>3 else {}
    run(dict(json=H+'/d.json',out=H+'/'+sys.argv[1],t=[a+(b-a)*i/(n-1) for i in range(n)] if n>1 else [a],w=o.pop('w',400),h=o.pop('h',300),cols=o.pop('cols',5),o=o))
