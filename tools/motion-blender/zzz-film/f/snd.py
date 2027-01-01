# sound of the film, made here from noise and sines; every sound sits on its contact
import numpy as np,json,wave
R=44100;f=json.load(open('film.json'));T=np.array(f['T']);d=json.load(open('db.json'));M=d['M'];N=int(len(T)/60*R);o=np.zeros((N+R*3,2));g=np.random.default_rng(5)
def add(t,x,v=1,pan=0):i=max(0,int(t*R));x=x[:len(o)-i];o[i:i+len(x),0]+=x*v*(1-max(0,pan)*.5);o[i:i+len(x),1]+=x*v*(1+min(0,pan)*.5)
tt=lambda s:np.arange(int(s*R))/R
def noise(s,lo,hi):
    n=int(s*R);X=np.fft.rfft(g.standard_normal(n));q=np.fft.rfftfreq(n,1/R);X*=np.exp(-(np.log(np.maximum(q,1)/np.sqrt(lo*hi))/np.log(hi/lo)*2)**2);x=np.fft.irfft(X,n);return x/abs(x).max()
def clang(b,s=1.1,br=.8):
    t=tt(s);x=sum(np.sin(2*np.pi*b*r*t+g.uniform(0,6))*np.exp(-t*(4.5+2.6*i))/(1+i*.4) for i,r in enumerate((1,1.51,2.27,2.93,3.87,5.12,6.4)));return x*.28+noise(s,1500,9000)*np.exp(-t*38)*br+np.sin(2*np.pi*(62*t+9*(1-np.exp(-t*20))/3))*np.exp(-t*11)*.8
def thud(s=1.1,b=42):t=tt(s);return np.sin(2*np.pi*(b*t+3*(1-np.exp(-t*18))))*np.exp(-t*6)+noise(s,60,500)*np.exp(-t*7)*.9
def crunch(s=.5):t=tt(s);return noise(s,300,2600)*np.exp(-t*13)*(.6+.4*np.sign(np.sin(2*np.pi*(31+9*t)*t)))+thud(s,55)*.8
def whoosh(s,lo=220,hi=1500):t=tt(s);return noise(s,lo,hi)*np.sin(np.pi*t/s)**2
def scrape(s):t=tt(s);return noise(s,1500,5200)*(.6+.4*np.sin(2*np.pi*37*t))*np.minimum(1,np.minimum(t/.03,(s-t)/.1))
def ping(a,b):t=tt(.5);return (np.sin(2*np.pi*a*t)+.5*np.sin(2*np.pi*b*t))*np.exp(-t*9)*np.minimum(1,t/.004)
def shot():t=tt(.5);return noise(.5,200,5000)*np.exp(-t*24)+np.sin(2*np.pi*(70*t+5*(1-np.exp(-t*30))))*np.exp(-t*13)*1.1
F=lambda k:float(np.argmax(T>=k/60-1e-6))/60
a,b,c,h,j,z=[M['p%d'%i] for i in range(1,7)];S=h['shots']
for k,p,v in((a['cut'],300,.8),(a['cut2'],250,.7),(b['par1'],205,1.25),(b['par2'],240,1.1),(h['cut']+4,330,.85),(z['cut'],180,1.2)):add(F(k),clang(p,1.5 if v>1 else 1.),v)
for k,v in((a['kick']+1,1.1),(b['kick'],1.2),(c['kick']-1,1.1),(j['sweep'],.9),(j['axe']+1,1.2)):add(F(k),crunch(),v);add(F(k),clang(130,.5,.3),.35)
for k,v,s in((c['slam'],1.5,1.5),(j['axe']+4,1.9,1.8),(z['cut']+48,1.0,1.1),(a['kick']+20,.8,.8),(h['cut']+14,.8,.8)):add(F(k),thud(s,38),v);add(F(k),noise(.9,300,2500)*np.exp(-tt(.9)*6),v*.3)
for k in S:add(F(k-5),shot(),.8,-.6);add(F(k),clang(420,.5,.9),.55,.5)
add(F(b['par1']-17),ping(1900,2850),.22);add(F(b['par2']-13),ping(1900,2850),.18);add(F(c['slam']-27),ping(620,930),.4)
for k,s,v in((a['cut']-12,.28,.55),(a['cut2']-14,.3,.5),(a['kick']-14,.34,.6),(b['par1']-10,.2,.45),(b['par1']-2,.22,.4),(b['par2']-14,.3,.5),(b['kick']-12,.26,.5),(c['slam']-20,.5,.6),(c['slam']-4,.16,.5),(c['kick']-15,.3,.6),(h['cut']-20,.6,.6),(h['cut']-2,.5,.6),(j['sweep']-20,.4,.55),(j['axe']-22,.5,.45),(j['axe']-5,.14,.6),(z['cut']-14,.4,.7)):add(F(k),whoosh(s),v)
sc=lambda x,y,v:add(F(x),scrape(max(.15,F(y)-F(x))),v)
sc(b['kick']+3,b['kick']+38,.3);sc(h['cut']-12,h['cut']+14,.26);sc(z['cut'],z['cut']+7,.5);sc(z['cut']+2,z['cut']+28,.16);sc(z['cut']+48,z['cut']+70,.2)
for k in('stepA','stepE'):
    for q in d[k]:add(F(q[0]*60),thud(.45,50),.6 if q[3] else .34)
n=len(o);o+=noise(n/R,40,160)[:n,None]*.045
L=int(.031*R);e=o.copy()
for m,v in((L,.18),(int(.067*R),.12),(int(.113*R),.07)):e[m:]+=o[:-m,::-1]*v
o=np.tanh(e*.75)[:N];o[-R//3:]*=np.linspace(1,0,R//3)[:,None];w=wave.open('s.wav','wb');w.setparams((2,2,R,0,'NONE',''));w.writeframes((o/abs(o).max()*.9*32767).astype('<i2').tobytes());print(N/R)
