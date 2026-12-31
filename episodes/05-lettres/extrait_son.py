# extrait 05 : coups, porte, papier, vent, petite musique de boîte et pizzicati
import numpy as np,json,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
SR=48000;TL=json.load(open('tx5.json'));e=TL['ev'];N=int(TL['N']/30*SR);rg=np.random.default_rng(3);T=lambda d:np.arange(int(d*SR))/SR;tt=np.arange(N)/SR;L={l['id']:l for l in TL['lines']}
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x);lp=lambda x,a,o=2:sosfilt(butter(o,a,'low',fs=SR,output='sos'),x);ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1));no=lambda n:rg.standard_normal(n)
B=np.zeros(N+SR*4);M=np.zeros(N+SR*4)
def put(x,t,g=1.,D=B):
    i=int(max(0,t)*SR);x=x[:max(0,len(D)-i)];D[i:i+len(x)]+=x*g
v,_=sf.read('x5.wav');v=resample_poly(v,2,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];ir=no(int(.5*SR))*np.exp(-T(.5)*11);ir=lp(ir,4200);ir/=np.sqrt((ir**2).sum())
V=bp(v,95,11000)*1.0+fftconvolve(v,ir)[:N]*.10
def coup():t=T(.32);return np.tanh((np.sin(2*np.pi*np.cumsum(95+110*np.exp(-t*42))/SR)*np.exp(-t*16)+bp(no(len(t)),500,2600)*np.exp(-t*60)*.7)*2)
F=L['g0']['end']
for k,c in enumerate((.10,.27,.44,F+.08,F+.24)):put(coup(),c,.46+.04*(k%3))
o=e['ouvre'];t=T(.30);put(bp(no(len(t)),300,2400)*np.sin(np.pi*t/.3)**2,o-.03,.20);t=T(.25);f=np.linspace(520,900,len(t))+30*np.sin(t*90);pu=np.diff(np.floor(np.cumsum(f/9)/SR),prepend=0);put(fftconvolve(pu,np.exp(-T(.02)*200)*np.sin(2*np.pi*900*T(.02)))[:len(t)]*np.sin(np.pi*t/.25),o,.10);put(lp(coup(),700),o+.27,.35)
def papier(d,g,t0):t=T(d);put(bp(no(len(t)),2200,9500)*(rg.random(len(t)//600+1).repeat(600)[:len(t)]**2)*np.sin(np.pi*t/d),t0,g)
papier(.28,.16,L['g1']['start']-.12);papier(.40,.15,e['lit']+.05);papier(.35,.12,e['deux']+.05);papier(.3,.10,L['e2']['start']+.4)
def glisse(a,b,d,g,t0):t=T(d);f=a*(b/a)**(t/d);put((np.sin(2*np.pi*np.cumsum(f)/SR)+.2*np.sin(4*np.pi*np.cumsum(f)/SR))*np.sin(np.pi*np.clip(t/d,0,1))**.6,t0,g)
glisse(300,760,.16,.13,o+.10);glisse(420,300,.18,.07,e['lit']+.12);glisse(360,620,.14,.09,e['tourne']);t0=e['jeanne'];glisse(380,1150,.17,.13,t0+.33);go=L['j0']['end']+.42;glisse(520,300,.16,.10,go-.22);glisse(500,1700,.45,.10,go)
def pas(g):t=T(.12);return (bp(no(len(t)),700,4200)*np.exp(-t*38)+np.sin(2*np.pi*120*t)*np.exp(-t*50)*.5)*g
for k in range(7):put(pas(.20-.018*k),go+.04+k*.095)
# musique : pizzicati en do majeur, célesta, contrebasse ; elle s'arrête quand la porte s'ouvre puis reprend sur la pointe des pieds
note=lambda m:440*2**((m-69)/12)
def pizz(m,g,t0):t=T(.45);f=note(m);put(sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(9+4*h))/h**1.1 for h in(1,2,3,4))*(1-np.exp(-t*900)),t0,g,M)
def cel(m,g,t0):t=T(1.1);f=note(m);put((np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*4*f*t)*np.exp(-t*9))*np.exp(-t*4.5),t0,g,M)
bt=.29
for k,m in enumerate((48,55,51,55,48,55,51,56,47)):pizz(m,.15,.62+k*bt*.88)
q=e['lit']+.05;k=0
while q<e['tourne']-.1:
    pizz([48,55,52,55,45,52,48,52,41,48,45,48,43,50,47,50][k%16],.105,q)
    if k%2==0:cel([72,76,79,76,69,72,76,72,65,69,72,69,67,71,74,71][k%16]+12*(k%8==4),.036,q)
    q+=bt;k+=1
for k,m in enumerate((55,56,57)):pizz(m,.15,e['tourne']+.10+k*.18)
for k,(m,d) in enumerate(((72,.0),(76,.12),(79,.24),(84,.36))):cel(m,.075,t0+.36+d)
for k,m in enumerate((60,64,67,72,76,79,84)):pizz(m,.11,go+.05+k*.085)
cel(96,.07,go+.72);cel(84,.06,go+.72)
W=lp(bp(no(N),160,900),700)*(.5+.5*np.sin(tt*.8)**2)*.020*np.interp(tt,[0,o,o+.3,e['jeanne']-.02,e['jeanne'],N/SR],[1,1,.6,.6,1,1])
en=np.sqrt(np.maximum(lp(V**2,6),0));du=1-.45*np.clip(en/.10,0,1);A=V*1.25+B[:N]+W+(M[:N]+fftconvolve(M[:N],ir)[:N]*.25)*du*1.15;A=np.tanh(A*1.15)*.88;A[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR));sf.write('xmix5.wav',np.stack([A,A],1),SR)
