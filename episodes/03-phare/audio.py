# Bande-son du Phare : mer, pluie, orage, lentille qui ronronne, pas dans l'escalier, radio, nappes
import numpy as np,json,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
rg=np.random.default_rng(3);SR=48000;TL=json.load(open('tl.json'));N=int(TL['dur']*SR);e=TL['ev'];L={l['id']:l for l in TL['lines']};TOUR=TL['tour']
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
def hp(x,a,o=2):return sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
sfx=np.zeros((N+SR*6,2));mus=np.zeros((N+SR*6,2));amb=np.zeros((N+SR*6,2))
def put(b,x,t,g=1,p=0):
    i=int(t*SR)
    if i>=N:return
    if i<0:x=x[-i:];i=0
    x=x[:len(b)-i];b[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2)*1.414;b[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)*1.414
ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
tt=np.arange(N+SR*6)/SR
def window(a,b,f=.08):return ss((tt-a)/f+.5)*(1-ss((tt-b)/f+.5))
X0=e['flash']+.72;X1=L['n1']['start']-.55                                     # plan extérieur
ext=window(X0,X1);esc=np.maximum(window(-1,X0),window(e['esc'],e['escfin']))
# mer et pluie
for c in(0,1):
    n=rg.standard_normal(len(tt));sea=lp(n,520)*(.55+.45*np.sin(2*np.pi*tt*.13+c)**2)*2.2;rain=bp(rg.standard_normal(len(tt)),1800,7500)
    amb[:,c]+=sea*(.012+.075*ext)+rain*(.0035+.028*ext)*(1-.6*esc)+lp(rg.standard_normal(len(tt)),130)*.05*esc
for k in range(900):t=rg.uniform(0,TL['dur']);d=T(.02);put(amb,np.sin(2*np.pi*rg.uniform(1800,4200)*d)*np.exp(-d*260),t,.006*(1-.7*np.interp(t,tt[::4800],esc[::4800])),rg.uniform(-.8,.8))
# ronron de la lentille, souffle à chaque passage ; tout s'arrête quand la lampe s'éteint
off=1-ss((tt-e['noir'])/.5)+ss((tt-e['retour'])/.4);hum=(np.sin(2*np.pi*50*tt)+.6*np.sin(2*np.pi*100*tt)+.25*np.sin(2*np.pi*151*tt))*.011*off*(1-ext)*(1-.6*esc);amb+=hum[:,None]
def whoosh(d,a,b,pw=2):t=T(d);return bp(rg.standard_normal(len(t)),a,b)*np.sin(np.pi*t/d)**pw
k0=int(np.floor((X1-e['pas1'])/TOUR))
for k in range(k0,40):
    t=e['pas1']+k*TOUR
    if (t<e['noir'] or t>e['retour']) and t>X1:put(sfx,whoosh(.95,180,900),t-.5,.16);put(sfx,whoosh(.5,900,3200),t-.25,.03)
# pas mouillés : un par tour, de plus en plus proches
def step(near):
    t=T(.55);x=np.sin(2*np.pi*np.cumsum(46+60*np.exp(-t*30))/SR)*np.exp(-t*13)*1.1+lp(rg.standard_normal(len(t)),420)*np.exp(-t*22)*1.3
    sq=bp(rg.standard_normal(len(t)),700,2600)*np.exp(-((t-.12)/.05)**2)*.5*near;dr=hp(bp(rg.standard_normal(len(t)),300,1200),200)*np.exp(-((t-.3)/.09)**2)*.25*near;return x+sq+dr
kk=0
for k in range(0,12):
    t=e['pas1']+k*TOUR
    if t>e['porte']-.3:break
    near=min(1,.35+.085*k);put(sfx,step(near),t,.5*near+.1,.35);put(sfx,step(near)*.7,t+.42,.34*near,.35)
def thud(f=36,d=1.6):t=T(d);return np.sin(2*np.pi*np.cumsum(f+70*np.exp(-t*18))/SR)*np.exp(-t*3.2)+lp(rg.standard_normal(len(t)),240)*np.exp(-t*7)*1.4
def riser(d,a=200,b=3000):t=T(d);x=rg.standard_normal(len(t));return bp(x,a,b)*(t/d)**3
# ouverture : aspiration, impact, dissonance
put(sfx,riser(.95),0,.5);put(sfx,thud(34,2.2),e['flash'],1.0)
def stab(d,fs):
    t=T(d);x=sum(np.tanh(1.6*np.sin(2*np.pi*f*t*(1+.004*np.sin(2*np.pi*5.5*t+i))))*(.8**i) for i,f in enumerate(fs));return x*np.minimum(1,t/.006)*np.exp(-t*2.6)
for k,q in enumerate((.05,.3,.54,.75,.93,1.1,1.26)):put(sfx,step(1),q,.42+.1*k,-.3+.05*k)
# éclair et tonnerre
def thunder(d=4.2):
    t=T(d);x=lp(rg.standard_normal(len(t)),190)*2.6+bp(rg.standard_normal(len(t)),200,900)*np.exp(-t*7);a=np.exp(-t*1.1)*(.6+.4*np.interp(t,np.linspace(0,d,26),rg.uniform(.2,1.4,26)));return x*a*np.minimum(1,t/.02)
B=L['r1']['start']+1.25;put(sfx,hp(rg.standard_normal(int(.09*SR)),1500)*np.exp(-T(.09)*40),B,.35,.3);put(sfx,thunder(),B+.05,.62,.1);put(sfx,thunder(3.5)*.6,e['esc']+4.,.22,-.4);put(sfx,thunder(4)*.7,e['noir']+2.7,.3,-.4)
# craie/papier : gestes de Nora (tissu)
def cloth(d=.35):return whoosh(d,500,3800,1.3)
for t in(L['n1']['start']-.15,e['pas1']+.25,e['levier']-.6,e['noir']+1.55):put(sfx,cloth(),t,.06,-.1)
# radio : déclic et souffle autour de chaque réplique
for l in TL['lines']:
    if l['who']=='R' and l['start']<e['noir']:
        d=l['end']-l['start']+.3;t=T(d);h=bp(rg.standard_normal(len(t)),500,3000)*(.6+.4*(rg.random(len(t)//2400+1).repeat(2400)[:len(t)]))*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.02);put(sfx,h,l['start']-.15,.045,.3)
        for q in(l['start']-.16,l['end']+.14):c=T(.03);put(sfx,bp(rg.standard_normal(len(c)),800,4000)*np.exp(-c*200),q,.35,.3)
# poignée : grincement, déclics métalliques
def creak(d,f0,f1):t=T(d);f=np.linspace(f0,f1,len(t))+18*np.sin(t*17);ph=np.cumsum(f)/SR;pul=np.diff(np.floor(ph),prepend=0);r=T(.03);h=np.exp(-r*170)*np.sin(2*np.pi*880*r)+.6*np.exp(-r*140)*np.sin(2*np.pi*1560*r);return fftconvolve(pul,h)[:len(t)]*np.sin(np.pi*t/d)**.6
def clank(f=1900,d=.16):t=T(d);return sum(np.sin(2*np.pi*f*q*t)*np.exp(-t*(34+12*i))/(1+i) for i,q in enumerate((1,1.47,2.09,2.63)))
put(sfx,creak(.5,55,110),e['porte'],.3,.3);put(sfx,clank(1500),e['porte']+.42,.22,.3);put(sfx,clank(2100),e['porte']+.8,.16,.3);put(sfx,creak(.35,70,130),e['porte']+.98,.3,.3);put(sfx,clank(1300,.22),e['porte']+1.25,.28,.3)
# levier + extinction
put(sfx,clank(900,.12),e['levier']+.02,.16,-.25);put(sfx,creak(.75,40,70),e['levier']+.08,.13,-.25);put(sfx,clank(640,.3),e['noir']-.02,.5,-.25);put(sfx,thud(44,1.1),e['noir'],.6)
t=T(1.9);put(sfx,np.sin(2*np.pi*np.cumsum(100*np.exp(-t*1.5)+18)/SR)*np.exp(-t*1.7),e['noir'],.3)
# coeur dans le noir
def heart():t=T(.4);return np.sin(2*np.pi*np.cumsum(42+26*np.exp(-t*30))/SR)*np.exp(-t*14)
t=e['noir']+1.2;p=1.02
while t<e['retour']-1.1:
    g=.3 if t<e['yeux'] else .5;put(sfx,heart(),t,g);put(sfx,heart(),t+.24,g*.7);t+=p;p=max(.62,p*.955)
# goutte juste derrière elle, puis allumage des yeux
for q in(1.9,3.4,L['n4']['end']-e['noir']+1.2):
    d=T(.12);put(sfx,np.sin(2*np.pi*np.cumsum(900+900*d/.12)/SR)*np.exp(-d*38),e['noir']+q,.14,.2)
# la porte s'ouvre toute seule, longuement ; courant d'air ; un pas dans la pièce ; souffle tout près
put(sfx,clank(1300,.22),e['yeux']-.25,.2,.4);put(sfx,creak(1.35,48,84),e['yeux'],.34,.4);put(sfx,creak(1.0,84,58),e['yeux']+1.45,.26,.4);put(sfx,whoosh(3.2,120,700),e['yeux']+.3,.3,.3)
put(sfx,step(1),e['yeux']+1.5,.5,.35);put(sfx,step(1),e['yeux']+2.35,.75,.15)
put(sfx,whoosh(.9,700,5200,1.4),L['r6']['start']-.75,.2,.1);put(sfx,thud(30,2.4),L['r6']['end']+.05,.7);put(sfx,whoosh(1.2,600,4200,1.6),L['r6']['end']+.2,.13,.1)
# noir total : un seul bruit bref, puis le levier remonte et la lampe repart dans une pièce vide
put(sfx,cloth(.4),e['retour']-.85,.3);put(sfx,thud(52,.7),e['retour']-.7,.5);put(sfx,clank(640,.3),e['retour']-.06,.55,-.25);put(sfx,clank(2300,.5),e['retour']+.02,.08)
d=T(1.4);put(sfx,np.sin(2*np.pi*np.cumsum(30+70*(1-np.exp(-d*3)))/SR)*np.exp(-d*1.6),e['retour'],.2)
for q in(1.1,2.2):d=T(.12);put(sfx,np.sin(2*np.pi*np.cumsum(900+900*d/.12)/SR)*np.exp(-d*38),e['retour']+q,.16,.3)
put(sfx,riser(1.0),TL['dur']-1.02,.42)                                        # reboucle sur l'aspiration du début
# ---- nappes : drone grave, cordes frottées, montée jusqu'au levier
def drone(t0,t1,ns,g,br=900,trem=0):
    d=t1-t0;t=T(d);x=np.zeros(len(t))
    for i,m in enumerate(ns):
        f=440*2**((m-69)/12)
        for dt in(-.0035,0,.0041):x+=2*((f*(1+dt)*t+rg.random())%1)-1
    x=lp(x/len(ns),br)*np.minimum(1,t/1.2)*np.minimum(1,(d-t)/.6)
    if trem:x*=.6+.4*np.sin(2*np.pi*trem*t)
    put(mus,x,t0,g,-.2);put(mus,np.roll(x,900),t0,g,.2)
drone(X0,L['n2']['start'],(33,40,45),.05,380);drone(L['n2']['start']-.6,e['pas1']+.2,(33,40,46),.055,420)
drone(e['pas1'],e['esc']+.2,(33,34,45),.06,500);drone(e['esc'],e['escfin'],(28,34,40),.075,420,1/TOUR*2);drone(e['escfin']-.3,e['porte']-.2,(33,39,45,46),.065,650)
drone(e['porte']-.4,e['noir'],(33,34,45,46,57,58),.075,1500,7);drone(e['yeux']-.2,e['retour']-.9,(26,33,38,39),.085,480)
def music_box(t0,ns,d,g):
    for i,n in enumerate(ns):
        if n:t=T(2.2);f=440*2**((n-69)/12);put(mus,(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*np.exp(-t*2.4),t0+i*d,g,.25*(-1)**i)
music_box(L['r1']['end']+.2,(81,80,77,0,76),.42,.03);music_box(L['n2']['end']+.2,(81,80,77),.42,.026);music_box(e['noir']+2.0,(81,0,80,0,77),.6,.024);music_box(e['carton']+.3,(81,80,77,76,0,69),.5,.036);music_box(e['retour']+.7,(81,80,77,0),.55,.03)
for k in range(1,3):put(sfx,thud(34,1.4),e['pas1']+TOUR*(np.ceil((e['esc']-e['pas1'])/TOUR)+k),.3*k)
# ---- voix : Nora proche ; radio filtrée ; la créature dans la pièce
def room(x,w,d,dec,cut=5200):
    t=T(d);o=x.copy()
    for c in(0,1):ir=lp(rg.standard_normal(len(t))*np.exp(-t*dec),cut);ir/=np.sqrt((ir**2).sum());o[:,c]+=w*fftconvolve(x[:,c],ir)[:len(x)]
    return o
v,_=sf.read('voice.wav');v=resample_poly(v,2,1);vn=np.zeros_like(sfx);vc=np.zeros_like(sfx)
for l in TL['lines']:
    a=max(0,int(l['start']*SR)-400);s=v[a:int(l['end']*SR)+400].copy();s*=np.minimum(1,np.minimum(np.arange(len(s)),np.arange(len(s))[::-1])/300);s=hp(s,85)
    if l['who']=='N':s=s+.35*bp(s,2300,5200);vn[a:a+len(s)]+=s[:,None]*np.array([1.03,.97])
    elif l['start']<e['noir']:s=bp(np.tanh(s*4)/3.2,330,3600,3)*1.5+s*.22;vn[a:a+len(s)]+=s[:,None]*np.array([.86,1.1])*1.08
    else:
        low=np.interp(np.arange(len(s)),np.arange(len(s)),s);t=np.arange(len(s))/SR;s=s*1.05+.35*bp(s,2300,5000)+.4*lp(np.tanh(s*5)/4*np.sin(2*np.pi*52*t),500);vc[a:a+len(s)]+=s[:,None]
env=lp(abs(vn+vc).mean(1),6);dk=np.clip(env/.04,0,1)
mix=room(vn,.1,.4,13)*2.1+room(vc,.34,1.5,3.6,3800)*2.2+room(sfx,.3,1.3,4.5)*(1-.3*dk)[:,None]+amb*(1-.35*dk)[:,None]+room(mus,.25,1.2,4)*(1-.4*dk)[:,None]*1.5
mix=mix[:N];mix=np.tanh(mix*1.05);mix[-int(.02*SR):]*=np.linspace(1,0,int(.02*SR))[:,None];sf.write('mix.wav',mix,SR);print(abs(mix).max(),len(mix)/SR)
for n,b in(('voix',(vn+vc)*2.1),('sfx',sfx),('amb',amb),('mus',mus*1.5)):print(n,round(20*np.log10(np.sqrt((b[abs(b)>1e-4]**2).mean())),1))
