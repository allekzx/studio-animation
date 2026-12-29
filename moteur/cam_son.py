# Son de l'extrait : interphone, hall qui resonne, ascenseur, bourdon, cassette
import numpy as np,json,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
SR=48000;TL=json.load(open('cam_tl.json'));e=TL['ev'];N=int(TL['N']/30*SR);rg=np.random.default_rng(3);T=lambda d:np.arange(int(d*SR))/SR;tt=np.arange(N)/SR;L={l['id']:l for l in TL['lines']}
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x);lp=lambda x,a,o=2:sosfilt(butter(o,a,'low',fs=SR,output='sos'),x);ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1));no=lambda n:rg.standard_normal(n)
B=np.zeros(N+SR*4)
def put(x,t,g=1.):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:len(B)-i];B[i:i+len(x)]+=x*g
v,_=sf.read('cam_voix.wav');v=resample_poly(v,2,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];ir=no(int(1.1*SR))*np.exp(-T(1.1)*5.2);ir=lp(ir,3800);ir/=np.sqrt((ir**2).sum())
inter=np.tanh(bp(v,330,3600,3)*5)*.24;m=ss((e['hall']-tt)/.03);sec=bp(v,180,5200);loin=fftconvolve(sec,ir)[:N];hallv=sec*1.3+loin*.2;V=inter*m+hallv*(1-m)
# coups a la porte
def coup():t=T(.35);return np.sin(2*np.pi*np.cumsum(88+90*np.exp(-t*40))/SR)*np.exp(-t*17)+lp(no(len(t)),900)*np.exp(-t*45)*.9
for k,q in enumerate((.06,.24,.43,.62)):put(np.tanh(coup()*2.2),q,.34+.05*k)
# ascenseur : clochette, portes, descente
def ding(f):t=T(1.6);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*3)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*7))*np.exp(-t*3.2)
put(fftconvolve(ding(1046),ir)[:SR*2]*.35+np.pad(ding(1046),(0,SR*2-len(ding(1046))))*.6,e['hall']+.12,.13)
d=1.75;t=T(d);put((bp(no(len(t)),140,900)*.8+np.sin(2*np.pi*74*t)*.5+np.sin(2*np.pi*151*t)*.25)*np.sin(np.pi*np.clip(t/d,0,1))**.4*(1+.25*np.sin(t*41)),e["ferme"],.055);t=T(.7);put((np.sin(2*np.pi*np.cumsum(52+80*np.exp(-t*26))/SR)*np.exp(-t*9)+lp(no(len(t)),600)*np.exp(-t*26)*.9),e['ferme']+1.68,.6)
t0=e['ferme']+1.95;d=e['cabine']-t0+.02;t=T(d);f=118*np.exp(-t*.42);put((np.sin(2*np.pi*np.cumsum(f)/SR)+.5*np.sin(2*np.pi*np.cumsum(f*2.01)/SR)+bp(no(len(t)),90,420)*.9)*ss(t/.4),t0,.15)
for k in range(8):put(bp(no(int(.03*SR)),1500,5200)*np.exp(-T(.03)*170),t0+1.75*((k+.5)/8)**(1/1.35),.3)
def grince(d,a,b):t=T(d);f=np.linspace(a,b,len(t))+16*np.sin(t*19);p=np.cumsum(f)/SR;pu=np.diff(np.floor(p),prepend=0);r=T(.03);return fftconvolve(pu,np.exp(-r*150)*np.sin(2*np.pi*760*r))[:len(t)]*np.sin(np.pi*t/d)
put(grince(1.1,38,21),t0+.35,.14);put(grince(1.5,24,46),e['cabine']+.7,.10)
# bourdon qui monte, coupe net au bug
dr=sum(np.sin(2*np.pi*f*tt+p)*a for f,a,p in((41.2,1,0),(43.7,.8,1),(61.7,.45,2),(87.3,.25,.5),(92.5,.2,3)));env=.018+.055*ss((tt-e['ferme'])/3.2);bug=(tt>e['ferme']+3.15)*(tt<e['ferme']+3.62);B[:N]+=lp(dr,320)*env*(1-bug)*(1-.35*(tt>e['cabine']))
# cassette : souffle, 50 Hz, gresillement a chaque coupe et pendant le bug
B[:N]+=bp(no(N),900,9000)*.0065+(np.sin(2*np.pi*50*tt)+.5*np.sin(2*np.pi*150*tt))*.006
for q,d in((e['hall']-.07,.16),(e['cabine']-.07,.16),(e['ferme']+3.15,.47)):t=T(d);put(bp(no(len(t)),700,9000)*(np.sin(t*2*np.pi*31)>-.3)+.6*np.sign(np.sin(2*np.pi*987*t))*(np.sin(t*60)>.55),q,.085)
# cabine : neon qui bat, puis noir, et trois coups, en dessous
k=tt-e['cabine'];ne=(k>0)*(k<2.35)*(np.sin(k*31)*np.sin(k*13.3)<.55);B[:N]+=bp(np.sign(np.sin(2*np.pi*100*tt)),1800,7000)*ne*.02
for q in(1.35,1.62,1.89):put(lp(coup(),260)+fftconvolve(lp(coup(),260),ir)[:int(.35*SR)]*.6,e['cabine']+q,.5)
A=V*1.15+B[:N];A=np.tanh(A*1.25)*.86;wow=.0006*np.sin(2*np.pi*.7*tt)+.00025*np.sin(2*np.pi*5.3*tt);A=np.interp(tt+wow,tt,A);A[-int(.1*SR):]=0;sf.write('cam_mix.wav',np.stack([A,A],1),SR)
