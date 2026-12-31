import json,os,time,math,sys
FPS=60
# film clock -> scene clock: short stops on contact, the last two cuts slower
ev=[(.567,.05),(1.367,.04),(2.633,.07),(3.233,.04),(3.617,.05),(4.133,.05),(4.367,.06)]
def rate(t):
    if 4.26<t<4.86:
        u=min((t-4.26)/.06,(4.86-t)/.2,1);return 1-.62*max(0,u)
    return 1
T=[];t=0;hold=0;done=set();marks={}
T+= [0]*12
while t<6.499:
    t2=min(6.5,t+rate(t)/FPS)
    for a,h in ev:
        if a not in done and t2>=a:
            done.add(a);marks[a]=len(T)/FPS;T.append(t2);T+=[t2]*int(round(h*FPS));break
    else:T.append(t2)
    if t<5.2<=t2:marks[5.2]=len(T)/FPS
    t=t2
T+=[6.5]*20
json.dump(dict(T=T,marks=marks),open('film.json','w'));print(len(T),marks)
H=os.getcwd()
json.dump(dict(json=H+'/d.json',t=T,w=1280,h=720,dir=H+'/fr',k0=0,o=dict(fx=1)),open('box/film.t','w'));os.system('rm -rf fr');os.rename('box/film.t','box/film.job')
