# feet and knees that dip into the road (dump.json, every 2nd frame): the hips are raised by as much, smoothly
import json,numpy as np
d=json.load(open('d.json'));D=json.load(open('dump.json'))
for k,s in(('A',1.5),('E',1.35)):
    G={n:np.array(v).reshape(-1,3) for n,v in D[k]['G'].items() if len(v)};L=[]
    for t,W in D[k]['FR']:
        y=1e9
        for n,m in W.items():
            if m and n in G:m=np.array(m).reshape(4,4).T;y=min(y,(G[n]@m[1,:3]).min()+m[1,3])
        L.append((round(float(t)*60),y))
    g=L[0][1];n=len(d[k]);dip=np.maximum(0,g-.03-np.interp(range(n),[i for i,_ in L],[y for _,y in L]))/s
    mx=np.array([dip[max(0,i-5):i+6].max() for i in range(n)]);kr=np.hanning(13);kr/=kr.sum();up=np.maximum(np.convolve(np.pad(mx,6,'edge'),kr,'valid'),0)
    for i in range(n):d[k][i][4]+=float(up[i])
    print(k,'raised at most',round(up.max(),3),'at',up.argmax()/60)
json.dump(d,open('d.json','w'),separators=(',',':'))
