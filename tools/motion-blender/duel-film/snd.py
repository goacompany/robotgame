import numpy as np,json,wave
R=44100;f=json.load(open('film.json'));T=np.array(f['T']);N=int(len(T)/60*R);o=np.zeros(N+R*2);g=np.random.default_rng(3)
def add(t,x,v=1):i=max(0,int(t*R));x=x[:len(o)-i];o[i:i+len(x)]+=x*v
def tt(d):return np.arange(int(d*R))/R
def noise(d,lo,hi):
    n=int(d*R);X=np.fft.rfft(g.standard_normal(n));q=np.fft.rfftfreq(n,1/R);X*=np.exp(-(np.log(np.maximum(q,1)/np.sqrt(lo*hi))/np.log(hi/lo)*2)**2);x=np.fft.irfft(X,n);return x/abs(x).max()
def clang(b,d=.9):
    t=tt(d);x=sum(np.sin(2*np.pi*b*r*t+g.uniform(0,6))*np.exp(-t*(5+3*i))/(1+i*.4) for i,r in enumerate((1,1.51,2.27,2.93,3.87,5.12,6.4)))
    return x*.28+noise(d,1500,9000)*np.exp(-t*38)*.8+np.sin(2*np.pi*(62*t+9*(1-np.exp(-t*20))/3))*np.exp(-t*11)*.8
def thud(d=1.1):t=tt(d);return np.sin(2*np.pi*(42*t+3*(1-np.exp(-t*18))))*np.exp(-t*6)+noise(d,60,500)*np.exp(-t*7)*.9
def whoosh(d,lo=250,hi=1600):t=tt(d);return noise(d,lo,hi)*np.sin(np.pi*t/d)**2
def scrape(d):t=tt(d);return noise(d,1800,6000)*(.6+.4*np.sin(2*np.pi*37*t))*np.minimum(1,np.minimum(t/.03,(d-t)/.08))
F=lambda s:float(np.argmax(T>=s-1e-6))/60
for s,b,v in((.567,310,.9),(1.367,210,.9),(2.633,280,.9),(3.233,360,.7),(3.617,270,.9),(4.133,330,.9),(4.367,190,1.2)):add(F(s),clang(b),v)
add(F(1.40),thud(.6),.9);add(F(4.367),thud(),1.0);add(F(5.2),thud(1.3),1.4);add(F(5.2),clang(150,.7),.5);add(F(5.37),thud(.9),.9)
for s,d,v in((.36,.3,.5),(.95,.24,.5),(1.2,.2,.45),(2.45,.28,.5),(3.48,.22,.5),(3.85,.4,.55),(4.25,.3,.55),(4.5,.45,.3)):add(F(s),whoosh(d),v)
add(F(.6),scrape(F(.74)-F(.6)),.22);add(F(1.38),scrape(.12),.4);add(F(1.6),scrape(F(1.8)-F(1.6)),.34);add(F(2.7),scrape(F(3.18)-F(2.7)),.16);add(F(4.33),scrape(F(4.48)-F(4.33)),.42);add(F(5.24),scrape(F(5.8)-F(5.24)),.22)
d=json.load(open('d.json'))
for k in('stepA','stepE'):
    for q in d[k]:
        if q[0]<6.4 and not(k=='stepE' and q[0]>4.6):add(F(q[0]),thud(.45),.7 if q[3] else .4)
t=np.arange(len(o))/R;o+=noise(len(o)/R,40,160)*.05
o=np.tanh(o*.8);o=o[:N];o[-R//4:]*=np.linspace(1,0,R//4);w=wave.open('s.wav','wb');w.setparams((1,2,R,0,'NONE',''));w.writeframes((o/abs(o).max()*.9*32767).astype('<i2').tobytes())
