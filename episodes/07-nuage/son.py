# bruitages et musique du nuage : pluie, tonnerre, gouttes, tuba et pizzicati. Voix : nv_<id>.wav si présents
import numpy as np,json,os,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000;TL=json.load(open('tx7.json'));e=TL['ev'];N=int(TL['N']/30*SR);rg=np.random.default_rng(3);T=lambda d:np.arange(int(d*SR))/SR;tt=np.arange(N)/SR;L={l['id']:l for l in TL['lines']}
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x);lp=lambda x,a,o=2:sosfilt(butter(o,a,'low',fs=SR,output='sos'),x);no=lambda n:rg.standard_normal(n)
B=np.zeros(N+SR*6);M=B.copy();V=B.copy()
def put(x,t,g=1.,D=B):i=int(max(0,t)*SR);x=x[:max(0,len(D)-i)];D[i:i+len(x)]+=x*g
ir=no(int(.45*SR))*np.exp(-T(.45)*12);ir=lp(ir,4500);ir/=np.sqrt((ir**2).sum())
for i,l in L.items():
    if os.path.exists(f'nv_{i}.wav'):a,s=sf.read(f'nv_{i}.wav');put(resample_poly(a,SR,s),l['start'],1,V)
# pluie : fond + gouttes distinctes, l'intensité suit le nuage
I=np.interp(tt,[0,e['averse']-.05,e['averse']+.15,e['double'],e['double']+.5,N/SR],[.30,.30,.72,.72,1.,1.]);R=bp(no(N),900,7500)*.030*I+lp(no(N),500)*.035*np.clip(I-.5,0,1);B[:N]+=R
t=0
while t<N/SR:
    k=np.interp(t,tt[::4800],I[::4800]);f=rg.uniform(900,2600);d=T(.05);put(np.sin(2*np.pi*(f*d+f*5*d*d))*np.exp(-d*95)*(1-np.exp(-d*3000)),t,rg.uniform(.012,.05)*(1.25-.5*k));t+=rg.exponential(.060/k)
def gonfle(a,b,d,t0,g):q=T(d);f=a*(b/a)**(q/d)+18*np.sin(q*55);put((np.sin(2*np.pi*np.cumsum(f)/SR)+.4*np.sin(4*np.pi*np.cumsum(f)/SR))*np.sin(np.pi*np.clip(q/d,0,1))**.7,t0,g)
gonfle(260,150,.20,e['averse']-.10,.14);gonfle(120,330,.42,e['double']-.10,.20);gonfle(330,210,.25,e['double']+.34,.10)
q=T(3.);to=lp(no(len(q)),190,3)*(np.exp(-q*1.6)+.6*np.exp(-((q-.55)/.22)**2)+.4*np.exp(-((q-1.15)/.3)**2));cr=bp(no(len(q)),700,8000)*np.exp(-q*22);put(np.tanh(to*9)*.50+cr*.55,e['eclair'],.9);put(np.tanh(lp(no(int(1.2*SR)),150,3)*8)*np.exp(-T(1.2)*3),e['double']+.05,.28)
note=lambda m:440*2**((m-69)/12)
def tuba(m,d,t0,g):q=T(d);f=note(m)*(1+.004*np.sin(q*34));ph=2*np.pi*np.cumsum(f)/SR;put(lp(np.tanh(1.8*sum(np.sin(h*ph)/h for h in(1,2,3,4,5))),700)*(1-np.exp(-q*55))*np.clip((d-q)/.06,0,1)*np.exp(-q*1.2),t0,g,M)
def pizz(m,t0,g):q=T(.4);f=note(m);put(sum(np.sin(2*np.pi*f*h*q)*np.exp(-q*(10+4*h))/h**1.1 for h in(1,2,3,4))*(1-np.exp(-q*900)),t0,g,M)
bt=.27;k=0;t=.12;ba=[36,43,36,43,41,36,43,38];ac=[(55,60),(55,59),(55,60),(53,59),(57,60),(55,60),(53,59),(54,60)]
while t<e['double']-.35:
    j=(k//2)%8
    if k%2==0:tuba(ba[j],.24,t,.15)
    else:[pizz(m,t,.085) for m in ac[j]]
    if k%8==6:[pizz(m,t+i*.09,.06) for i,m in enumerate((67,66,67))]
    t+=bt;k+=1
for i,m in enumerate((48,47,46,45,44,43)):tuba(m,.15,e['double']+.15+i*.15,.13)
t=L['o2']['end']+.10
while t<e['eclair']-.05:pizz(48+int((t*9)%2),t,.10);t+=.085
tuba(31,.9,e['eclair']+.85,.20);pizz(72,e['eclair']+1.5,.10)
v=V[:N];v=bp(v,90,11500)+fftconvolve(v,ir)[:N]*.07;en=np.sqrt(np.maximum(lp(v**2,6),0));du=1-.50*np.clip(en/.10,0,1);A=v*1.3+B[:N]*(1-.25*np.clip(en/.1,0,1))+(M[:N]+fftconvolve(M[:N],ir)[:N]*.2)*du*1.2;A=np.tanh(A*1.2)*.9;A[-int(.08*SR):]*=np.linspace(1,0,int(.08*SR));sf.write('xmix7.wav',np.stack([A,A],1),SR);print('mix',N/SR)
