# 04 — bande-son : interphone, hall, ascenseur, bourdon, cassette
import numpy as np,json,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
SR=48000;TL=json.load(open('tl8.json'));e=TL['ev'];N=int(TL['N']/30*SR);rg=np.random.default_rng(3);T=lambda d:np.arange(int(d*SR))/SR;tt=np.arange(N)/SR;L={l['id']:l for l in TL['lines']}
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x);lp=lambda x,a,o=2:sosfilt(butter(o,a,'low',fs=SR,output='sos'),x);ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1));no=lambda n:rg.standard_normal(n)
B=np.zeros(N+SR*4)
def put(x,t,g=1.):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,len(B)-i)];B[i:i+len(x)]+=x*g
win=lambda a,b,f=.05:ss((tt-a)/f+.5)*(1-ss((tt-b)/f+.5))
v,_=sf.read('v8.wav');v=resample_poly(v,2,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];ir=no(int(1.2*SR))*np.exp(-T(1.2)*4.8);ir=lp(ir,3600);ir/=np.sqrt((ir**2).sum());petit=no(int(.25*SR))*np.exp(-T(.25)*22);petit/=np.sqrt((petit**2).sum())
seg=lambda *k:sum(v*win(L[i]['start']-.05,L[i]['end']+.12) for i in k)
x=seg('a1','a2','l4');inter=np.tanh(bp(x,300,3700,3)*4.6)*.25
x=seg('l0','a6');dedans=bp(x,110,7000)*.95+fftconvolve(x,petit)[:N]*.18
x=seg('a3','l1','a4','a5','l2');hall=bp(x,170,5600)*1.25+fftconvolve(x,ir)[:N]*.20
x=seg('l3');pres=bp(x,140,7600)*2.1+fftconvolve(x,ir)[:N]*.12
V=inter+dedans*1.15+hall*1.1+pres
def coup():t=T(.35);return np.tanh((np.sin(2*np.pi*np.cumsum(88+90*np.exp(-t*40))/SR)*np.exp(-t*17)+lp(no(len(t)),900)*np.exp(-t*45)*.9)*2.2)
for t0 in(0,e['porte']):
    for k,q in enumerate((.05,.23,.42,.61)):put(coup(),t0+q,.34+.05*k)
def ding(f,g,t0):t=T(1.8);d=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*3)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*7))*np.exp(-t*3.1);put(d*.6+fftconvolve(d,ir)[:len(d)]*.35,t0,g)
def portes(t0,d,g,choc=1):
    t=T(d);put((bp(no(len(t)),140,900)*.8+np.sin(2*np.pi*74*t)*.5+np.sin(2*np.pi*151*t)*.25)*np.sin(np.pi*np.clip(t/d,0,1))**.4*(1+.25*np.sin(t*41)),t0,g);t=T(.7);put((np.sin(2*np.pi*np.cumsum(52+80*np.exp(-t*26))/SR)*np.exp(-t*9)+lp(no(len(t)),600)*np.exp(-t*26)*.9),t0+d-.07,.6*choc)
def moteur(t0,d,f0,f1,g):t=T(d);f=f0*(f1/f0)**(t/d);put((np.sin(2*np.pi*np.cumsum(f)/SR)+.5*np.sin(2*np.pi*np.cumsum(f*2.01)/SR)+bp(no(len(t)),90,420)*.9)*ss(t/.35)*ss((d-t)/.25),t0,g)
def grince(d,a,b):t=T(d);f=np.linspace(a,b,len(t))+16*np.sin(t*19);p=np.cumsum(f)/SR;pu=np.diff(np.floor(p),prepend=0);r=T(.03);return fftconvolve(pu,np.exp(-r*150)*np.sin(2*np.pi*760*r))[:len(t)]*np.sin(np.pi*t/d)
def pas(g):t=T(.2);return (np.sin(2*np.pi*np.cumsum(80+70*np.exp(-t*60))/SR)*np.exp(-t*32)+bp(no(len(t)),900,3800)*np.exp(-t*75)*.35)*g
def suite(a,b,w,g):
    k=np.ceil(a*w/np.pi)
    while k*np.pi/w<b:p=pas(g*rg.uniform(.8,1.1));put(p+0,k*np.pi/w,1);put(fftconvolve(p,ir)[:int(.8*SR)],k*np.pi/w,.35);k+=1
suite(e['matin']+.25,e['matin']+2.05,8.6,.13);suite(e['ouvre']+1.05,e['ouvre']+2.35,7.4,.16);suite(e['ferme']+.05,e['ferme']+.75,13,.2);suite(e['nuit']+2.95,e['nuit']+4.1,13,.26)
ding(1046,.12,e['ding']);portes(e['ouvre'],1.5,.05,.5);portes(e['ferme'],1.7,.055)
t0=e['ferme']+1.9;moteur(t0,e['cabine']-t0,122,70,.15)
for k in range(8):put(bp(no(int(.03*SR)),1500,5200)*np.exp(-T(.03)*170),t0+1.9*((k+.5)/8),.26)
put(grince(1.1,38,21),t0+.35,.13)
c0=e['cabine'];cd=e['seule']-c0;moteur(c0,cd-.9,70,31,.20);put(grince(1.6,30,17),c0+1.3,.15);put(grince(1.3,24,44),c0+3.3,.13)
k=tt-c0;ne=(k>0)*(k<cd-.95)*((k<2.3)|(np.sin(k*31)*np.sin(k*13.3)<.5));B[:N]+=bp(np.sign(np.sin(2*np.pi*100*tt)),1800,7000)*ne*.015
t=T(1.0);put(np.sin(2*np.pi*np.cumsum(40+60*np.exp(-t*20))/SR)*np.exp(-t*4.5),c0+cd-.95,.8)
for q in(.62,.42,.22):put(lp(coup(),240)+fftconvolve(lp(coup(),240),ir)[:int(.35*SR)]*.7,e['seule']-q,.62)
moteur(e['remonte']-.6,2.9,44,118,.13)
for k in range(8):put(bp(no(int(.03*SR)),1500,5200)*np.exp(-T(.03)*170),e['remonte']+.2+1.9*((k+.5)/8),.26)
ding(1046,.12,e['remonte']+2.2);portes(e['rouvre'],1.6,.055,.5)
# la nuit tombe d'un coup : néons, claquement, souffle à l'envers
nu=e['nuit'];t=T(1.6);put(bp(no(len(t)),200,2600)*(t/1.6)**3,nu-1.62,.32);t=T(1.1);z=(np.sin(t*61)*np.sin(t*23)<.1);put(bp(no(len(t)),1500,8000)*z*.6+np.sign(np.sin(2*np.pi*100*t))*z*.2,nu-.55,.10);t=T(1.8);put(np.sin(2*np.pi*np.cumsum(34+75*np.exp(-t*14))/SR)*np.exp(-t*2.6),nu-.02,.85)
for k in range(46):q=nu+.8+k*.093+(k//4)*.12;t=T(.05);put(np.sin(2*np.pi*4300*t)*np.sin(np.pi*t/.05)*(1 if q<e['porte'] else 0),q,.010)
ding(988,.13,e['ding2']);portes(e['ding2']+.35,1.7,.05,.6)
# bourdon et battement
dr=sum(np.sin(2*np.pi*f*tt+p)*a for f,a,p in((41.2,1,0),(43.7,.8,1),(61.7,.45,2),(87.3,.25,.5),(92.5,.2,3)));I=np.interp(tt,[0,.5,e['matin']-.05,e['matin'],e['ding'],e['ferme'],e['cabine'],e['seule']-.95,e['seule']-.9,L['l3']['end'],e['rouvre'],nu-.02,nu,e['porte'],e['ding2']+.3,e['fin']-.2],[.03,.045,.05,.004,.008,.02,.07,.10,.02,.02,.035,.085,.05,.05,.06,.14]);b0,b1=e['ferme']+3.3,e['ferme']+3.66;bug=(tt>b0)*(tt<b1);B[:N]+=lp(dr,320)*I*(1-bug)
t=T(.42);hb=np.sin(2*np.pi*np.cumsum(42+26*np.exp(-t*30))/SR)*np.exp(-t*13)
for a,b,p in((c0+1.6,e['seule']-1,.78),(e['rouvre']+1.2,nu-.1,.8),(L['l4']['end']+.1,e['fin']-.3,.66)):
    q=a
    while q<b:put(hb,q,.42);put(hb,q+.2,.26);q+=p
hi=sum(np.sin(2*np.pi*f*(1+.003*np.sin(2*np.pi*.6*tt+f))*tt)*g for f,g in((1244,.5),(1318,.5),(1865,.25)));B[:N]+=hi*.012*(ss((tt-e['ding2']-.6)/2.2)*(tt>e['ding2'])+ss((tt-e['rouvre']-1)/2)*(tt<nu)*.7)
# cassette
B[:N]+=bp(no(N),900,9000)*.006+(np.sin(2*np.pi*50*tt)+.5*np.sin(2*np.pi*150*tt))*.005
C=[e['matin'],e['face'],e['ding']+.9,e['cabine'],e['seule'],e['remonte'],nu-1.1,e['porte']];json.dump(C,open('coupes8.json','w'))
for q,d in[(c-.07,.15) for c in C]+[(b0,.36),(nu-.05,.4)]:t=T(d);put(bp(no(len(t)),700,9000)*(np.sin(t*2*np.pi*31)>-.3)+.6*np.sign(np.sin(2*np.pi*987*t))*(np.sin(t*60)>.55),q,.07)
A=V*1.2+B[:N];A=np.tanh(A*1.25)*.86;wow=.0005*np.sin(2*np.pi*.7*tt)+.0002*np.sin(2*np.pi*5.3*tt);A=np.interp(tt+wow,tt,A);A[-int(.12*SR):]=0;W=fftconvolve(B[:N],ir)[:N]*.0;sf.write('mix8.wav',np.stack([A,A],1),SR)
