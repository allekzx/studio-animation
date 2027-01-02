# habitacle sous la pluie, moteur, clignement du GPS, grave qui monte ; la voix du GPS sort d'un petit haut-parleur
import numpy as np,json,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000;TX=json.load(open('tx6.json'));D=TX['D'];N=int(D*SR);tt=np.arange(N)/SR;rg=np.random.default_rng(2);L=TX['lines'];t2,tq,tv,tr=[L[i]['a'] for i in(2,3,4,5)]
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x);lp=lambda x,a,o=2:sosfilt(butter(o,a,'low',fs=SR,output='sos'),x);no=lambda n:rg.standard_normal(n);T=lambda d:np.arange(int(d*SR))/SR
def lire(f):a,s=sf.read(f);a=resample_poly(a,160,147);return np.pad(a,(0,max(0,N-len(a))))[:N]
H,G=lire('x6h.wav'),lire('x6g.wav');ir=no(int(.10*SR))*np.exp(-T(.10)*60);ir/=np.sqrt((ir**2).sum())
H=bp(H,80,9000)+fftconvolve(H,ir)[:N]*.14;G=bp(G,260,6200,2);G=np.tanh(G*2.0)*.55;G=G+fftconvolve(G,ir)[:N]*.18
B=np.zeros(N+SR*3)
def put(x,t,g):i=int(t*SR);x=x[:len(B)-i];B[i:i+len(x)]+=x*g
t=0
while t<D:   # gouttes sur la tôle et le pare-brise
    d=T(.035);f=rg.uniform(500,3200);put(no(len(d))*np.exp(-d*rg.uniform(120,320))*.5+np.sin(2*np.pi*f*d)*np.exp(-d*170)*.5,t,rg.uniform(.004,.03));t+=rg.exponential(.011)
pl=bp(no(N),300,5200)*.020+lp(no(N),240)*.030
mo=lp(sum(np.sin(2*np.pi*np.cumsum(f*(1+.012*np.sin(tt*.7)))/SR)*a for f,a in((46,.5),(92,.35),(138,.18),(23,.3))),260)*.030
for k in range(3):   # voitures / lampadaires qui passent
    d=T(1.3);put(bp(no(len(d)),180,900)*np.sin(np.pi*d/1.3)**3,.3+k*2.5+1.0,.035)
def ding(t,f,g):d=T(.7);put((np.sin(2*np.pi*f*d)+.3*np.sin(2*np.pi*2*f*d))*np.exp(-d*9),t,g)
ding(t2,784,.07);ding(t2+.13,587,.07);ding(tr-.14,587,.05)
gr=np.sin(2*np.pi*np.cumsum(np.interp(tt,[0,t2,D],[41,41,36]))/SR)*np.interp(tt,[0,t2,tq,tr,tr+1.5,D],[0,.03,.06,.09,.16,.24])+bp(no(N),60,160)*np.interp(tt,[0,tr,D],[0,.02,.07])
ca=np.zeros(N)
for m in(0,1,6.9):ca+=np.sin(2*np.pi*(233*2**(m/12))*tt+2*np.sin(tt*3.1+m))*np.interp(tt,[0,tr+.4,tr+1.6,D],[0,0,.012,.026])
# respiration de Hugo : inspiration avant la question, souffle court à la fin
def souffle(t,d,g,a,b):q=T(d);put(bp(no(len(q)),a,b)*np.sin(np.pi*q/d)**1.5,t,g)
souffle(tq-.55,.42,.045,900,4200);souffle(tv+.1,.5,.018,500,2500)
for k,(a,g) in enumerate(((1.15,.05),(1.75,.035),(2.25,.055),(2.85,.04))):souffle(tr+a,.42,g,(900,500)[k%2],(4500,2600)[k%2])
ba=np.zeros(N);
am=np.interp(tt,[0,t2,tr+.9,D],[1,.9,.55,.35]);A=H*1.35+G*1.1+(pl+B[:N]*.9+mo)*am+B[:N]*.1+gr+ca;A=np.tanh(A*1.25)*.9;A[-int(.02*SR):]*=np.linspace(1,0,int(.02*SR));sf.write('xmix6.wav',np.stack([A,A],1),SR)
