import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
sr=48000;T=36.6;N=int(sr*T);rng=np.random.default_rng(3);L=np.zeros(N);R=np.zeros(N);wet=np.zeros((2,N))
hz=lambda m:440*2**((m-69)/12)
def add(s,t,g=1,pan=0,w=.0):
    i=int(t*sr);s=s[:max(N-i,0)];a,b=g*np.cos((pan+1)*np.pi/4)*1.2,g*np.sin((pan+1)*np.pi/4)*1.2
    L[i:i+len(s)]+=s*a;R[i:i+len(s)]+=s*b;wet[0,i:i+len(s)]+=s*a*w;wet[1,i:i+len(s)]+=s*b*w
def filt(x,f,k='low',o=2):return sosfilt(butter(o,f,k,fs=sr,output='sos'),x)
def ep(m,d,v=1):
    t=np.arange(int(sr*(d+.9)))/sr;f=hz(m);mod=np.sin(2*np.pi*f*t)*1.5*np.exp(-t*3.2)*v+np.sin(2*np.pi*f*14*t)*.10*np.exp(-t*22)
    e=np.minimum(t/.004,1)*np.exp(-t*.95)*np.where(t>d,np.exp(-(t-d)*7),1);return (np.sin(2*np.pi*f*t+mod)+.25*np.sin(4*np.pi*f*t)*np.exp(-t*3))*e*v
def pluck(m,v=1):
    t=np.arange(int(sr*1.1))/sr;f=hz(m);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2*f*t)*np.exp(-t*9)+.18*np.sin(2*np.pi*4.01*f*t)*np.exp(-t*20))*np.exp(-t*4.6)*np.minimum(t/.003,1)*v
CH=[[53,60,64,67,69],[52,59,62,67,71],[50,57,60,64,65],[48,55,59,62,64]]
def kick():
    t=np.arange(int(sr*.32))/sr;return np.sin(2*np.pi*(46*t+ (118/34)*(1-np.exp(-t*34))))*np.exp(-t*11)+filt(rng.normal(size=len(t)),2500,'high')*np.exp(-t*240)*.12
def hat(d=.05):
    t=np.arange(int(sr*.2))/sr;return filt(rng.normal(size=len(t)),7500,'high',4)*np.exp(-t/d*1.5)
def clap():
    t=np.arange(int(sr*.35))/sr;e=sum(np.where(t>o,np.exp(-(t-o)*90),0) for o in(0,.011,.022))*.5+np.where(t>.028,np.exp(-(t-.028)*17),0);return sosfilt(butter(2,[900,5200],'band',fs=sr,output='sos'),rng.normal(size=len(t)))*e
kicks=[]
def whoosh(t,d=.5,g=.05):
    n=int(sr*d);q=np.arange(n)/n;x=filt(filt(rng.normal(size=n),900,'high'),6500);add(x*np.sin(np.pi*q)**2*q,t-d*.8,g*2.2,0,.4)
def pop(t,m=79,g=.10):
    k=np.arange(int(sr*.12))/sr;add(np.sin(2*np.pi*(hz(m)*k+ (hz(m)*.35/60)*(1-np.exp(-k*60))))*np.exp(-k*38),t,g,0,.35)
for b in range(18):
    t0=b*2.0;c=CH[b%4]
    if b==17:c=CH[3]
    if t0<34:
        full=8<=t0<34;dark=4<=t0<8
        for o,d in(((0,.8),(.75,.35),(1.25,.6)) if full else ((0,1.8),)):
            for q,n_ in enumerate(c):add(ep(n_-(12 if dark and q==0 else 0),d,.8),t0+o+q*.006,.062 if full else .046,(q-2)*.28,.5)
    else:
        for q,n_ in enumerate([48,55,59,64,67,74]):add(ep(n_,2.2,1),34+q*.045,.075,(q-2.5)*.25,.8)
    if t0<4:
        for q in range(4):
            add(hat(.03),t0+q*.5,.05,.2);add(hat(.03),t0+q*.5+.25,.03,-.2)
            if q%2==0:kicks.append(t0+q*.5);add(kick(),t0+q*.5,.3)
    if 8<=t0<34:
        for q in range(4):
            kicks.append(t0+q*.5);add(kick(),t0+q*.5,.44);add(hat(.05),t0+q*.5+.25,.075,.2,.05)
            for z in(0,.125,.375):add(hat(.025),t0+q*.5+z,.022*rng.uniform(.6,1.2),-.35)
            if q%2:add(clap(),t0+q*.5,.13,0,.35)
        r=c[0]-12 if c[0]>50 else c[0]
        for o,d,m in((0,.42,r),(.75,.2,r),(1.0,.4,r),(1.625,.3,r+7)):
            t=np.arange(int(sr*(d+.08)))/sr;f=hz(m-12 if m>47 else m);s=np.tanh(1.8*(np.sin(2*np.pi*f*t)+.22*np.sin(4*np.pi*f*t)))*np.minimum(t/.008,1)*np.where(t>d,np.exp(-(t-d)*60),1);add(s,t0+o,.17)
P=[(0,76),(.75,79),(1.5,72),(2.25,74),(3,71),(3.75,74),(4.5,77),(5.25,76),(6,72),(6.75,71),(7.25,74)]
for base in(8,16,24):
    for t,m in P:add(pluck(m+(0 if base!=24 else (5 if m<74 else 0))),base+t,.08,.3,.7);add(pluck(m),base+t+.375,.024,-.5,.6)
for t,m in((32,76),(32.75,79),(33.5,83),(34,84)):add(pluck(m),t,.085,.3,.7)
for t in(4,14,20,26,30):whoosh(t)
for t,m in((1.9,74),(5.1,62),*[(14.5+i*.5,72+[0,2,4,7,9,12][i]) for i in range(6)],(20.5,72),(22,76),(23.5,79),(31.3,84)):pop(t,m)
n=int(sr*2);t=np.arange(n)/sr;x=rng.normal(size=n);add(filt(x,3500,'high')*(t/2)**3*np.where(t<1.97,1,0),6,.07,0,.3)
t=np.arange(int(sr*1.8))/sr
for hit in(8,30):add(np.sin(2*np.pi*(38*t+3*(1-np.exp(-t*18))))*np.exp(-t*3.2),hit,.40);add(filt(rng.normal(size=len(t)),4500,'high')*np.exp(-t*2.6),hit,.05,0,.6)
# reverb
ln=int(sr*1.9);tt=np.arange(ln)/sr
for i,ch in enumerate((L,R)):
    ir=filt(rng.normal(size=ln),5200)*np.exp(-tt*3.4);ir[:int(.012*sr)]=0;ir/=np.sqrt((ir**2).sum());ch+=fftconvolve(filt(wet[i],220,'high'),ir)[:N]*.55
# sidechain
sc=np.ones(N)
for k in kicks:
    i=int(k*sr);d=int(.26*sr);sc[i:i+d]=np.minimum(sc[i:i+d],.62+.38*(np.arange(d)/d)**.7)
m=np.stack([L*sc,R*sc],1);tt=np.arange(N)/sr;m*=np.clip((36.0-tt)/1.2,0,1)[:,None]**1.2
m=np.tanh(m/np.abs(m).max()*1.9);m*=.72/np.abs(m).max();wavfile.write('music.wav',sr,(m[:int(36*sr)]*32767).astype('int16'))
