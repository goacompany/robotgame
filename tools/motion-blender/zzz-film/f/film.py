# film clock: stops on contact, slow where something is worth seeing; -> film.json {T, marks}
import json
d=json.load(open('d.json'));M=d['M'];c=lambda k:k/60;a,b,g,h,j,z=[M['p%d'%i] for i in range(1,7)]
hold=[(a['cut'],.05),(a['cut2'],.04),(a['kick']+2,.09),(b['par1'],.11),(b['par2'],.1),(b['kick'],.09),(g['slam']+1,.05),(g['kick']-1,.09)]+[(s,.025) for s in h['shots']]+[(h['cut']+4,.09),(j['sweep'],.05),(j['axe']+1,.1),(z['cut'],.12)]
slow=[(a['kick']-12,a['kick']-1,.55),(b['par1']+1,b['par1']+9,.45),(b['par2']-9,b['par2'],.6),(g['slam']-17,g['slam']-2,.36),(h['cut']-7,h['cut']+12,.33),(j['axe']-15,j['axe']-5,.38),(z['cut']+2,z['cut']+34,.42)]
def rate(t):
    r=1
    for x,y,v in slow:
        x,y=c(x),c(y)
        if x-.03<t<y+.05:r=min(r,1-(1-v)*max(0,min((t-x+.03)/.04,(y+.05-t)/.08,1)))
    return r
T=[0]*10;t=0;done=set();end=d['T']
while t<end-1e-4:
    t2=min(end,t+rate(t)/60)
    for k,q in hold:
        if k not in done and t2>=c(k):
            done.add(k);t2=max(t2,c(k)+.002);T+=[t2]*(1+round(q*60));break
    else:T.append(t2)
    t=t2
T+=[end]*24;C=d.get('cutat');T=[(C-1/60 if C-1/60<t<C-1e-6 else t) for t in T] if C else T;json.dump(dict(T=T),open('film.json','w'));print(len(T),len(T)/60)
