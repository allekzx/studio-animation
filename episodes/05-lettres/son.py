# film complet 05 : reprend le son de l'extrait jusqu'à 15,47 s, puis papiers, pas, planches, porte et thème tendre
src=open('x5_son.py').read();open('/tmp/_x5.py','w').write(src.split("F=L['g0']")[0].replace("tx5.json","tf5.json").replace("'x5.wav'","'f5.wav'"));exec(open('/tmp/_x5.py').read())
DEB=15.4668;STOP=e['stop'];pi2=2*np.pi
def papier(d,g,t0):t=T(d);put(bp(no(len(t)),2200,9500)*(rg.random(len(t)//600+1).repeat(600)[:len(t)]**2)*np.sin(np.pi*t/d),t0,g)
def glisse(a,b,d,g,t0):t=T(d);f=a*(b/a)**(t/d);put((np.sin(pi2*np.cumsum(f)/SR)+.2*np.sin(2*pi2*np.cumsum(f)/SR))*np.sin(np.pi*np.clip(t/d,0,1))**.6,t0,g)
def souffle(d,g,t0,a=500,b=3500):t=T(d);put(bp(no(len(t)),a,b)*np.sin(np.pi*t/d)**2,t0,g)
def pas(t0,g=.12):t=T(.14);put(bp(no(len(t)),900,5200)*(rg.random(len(t)//240+1).repeat(240)[:len(t)])*np.exp(-t*24)*1.4+np.sin(pi2*105*t)*np.exp(-t*45)*.5,t0,g)
def coup(f0=95):t=T(.32);return np.tanh((np.sin(pi2*np.cumsum(f0+110*np.exp(-t*42))/SR)*np.exp(-t*16)+bp(no(len(t)),500,2600)*np.exp(-t*60)*.7)*2)
def porte(t0,g=.22):t=T(.4);put(bp(no(len(t)),250,2000)*np.sin(np.pi*t/.4)**2,t0,g);put(lp(coup(),600),t0+.36,g*1.2)
note=lambda m:440*2**((m-69)/12)
def pizz(m,g,t0):t=T(.45);f=note(m);put(sum(np.sin(pi2*f*h*t)*np.exp(-t*(9+4*h))/h**1.1 for h in(1,2,3,4))*(1-np.exp(-t*900)),t0,g,M)
def cel(m,g,t0,d=1.6):t=T(d);f=note(m);put((np.sin(pi2*f*t)+.35*np.sin(4*pi2*f*t)*np.exp(-t*9)+.12*np.sin(2*pi2*f*t))*np.exp(-t*3.4)*(1-np.exp(-t*700)),t0,g,M)
def nappe(ms,d,g,t0):   # cordes douces
    t=T(d);x=0
    for m in ms:
        for c in(-.05,.0,.06):f=note(m+c);x=x+sum(np.sin(pi2*f*h*t+rg.random()*6+.12*np.sin(pi2*5.1*t))/h**1.6 for h in(1,2,3,4,5))
    put(lp(x,2200)*np.minimum(1,t/.45)*np.minimum(1,(d-t)/.55)/len(ms)/3,t0,g,M)
AC=[(48,55,64,67),(47,55,62,67),(45,52,60,64),(41,53,60,65),(48,55,64,67),(45,52,60,64),(41,53,57,65),(43,55,59,62)]
TH=[(76,0,1.5),(79,1.5,.5),(74,2,1.5),(71,3.5,.5),(72,4,1),(76,5,1),(69,6,1.5),(72,7.5,.5),(76,8,1.5),(84,9.5,.5),(83,10,1),(79,11,1),(81,12,1),(77,13,1),(79,14,2)]
def theme(t0,t1,bt,g,cordes=0.,basse=0.,oct_=0,deb=0):
    for m,b,l in TH:
        q=t0+(b-deb)*bt
        if b>=deb and q<t1-.15:cel(m+oct_,g,q)
    for i,a in enumerate(AC):
        q=t0+(i*2-deb)*bt
        if q<t0-.01 or q>=t1-.2:continue
        if cordes:nappe(a[1:],min(2*bt+.5,t1-q+.4),cordes,q)
        if basse:pizz(a[0],basse,q);pizz(a[1]+0,basse*.6,q+bt);pizz(a[2],basse*.5,q+bt*1.5)
# --- les réactions
papier(.35,.12,DEB+.15);papier(.25,.09,e['dame']+2.1)
for k,m in enumerate((60,64,67,72,64,67,72,76)):pizz(m,.085,e['dame']+.05+k*.31)
cel(76,.05,e['dame']+.05);cel(79,.05,e['dame']+1.3);cel(84,.05,e['dame']+2.2)
s=L['k0']['start'];glisse(300,980,.22,.13,s-.05);papier(.3,.13,s)
for k,m in enumerate((55,55,60,64,67,72,76)):pizz(m,.12,e['jeune']+.05+(k*.28 if k<2 else .62+(k-2)*.09))
for k in range(3):pas(s+.45+k*.38,.10)
# --- la ville : les fenêtres s'allument
v0=e['ville']
for k in range(12):q=v0+.25+k*.155;cel((72,76,79,84,88,91)[k%6]+(0 if k<6 else -5),.040,q);k%2 or papier(.14,.045,q)
nappe((48,60,64,67),2.9,.075,v0-.1)
# --- la nuit d'avant
n0=e['veille'];theme(n0+.15,e['planche']-.1,.52,.045,cordes=.030)
for k in range(5):pas(n0+.62+k*.25,.15)
p=e['planche'];o=e['ouvre2']
for k in range(3):t=T(.14);put(bp(no(len(t)),180,900)*np.sign(np.sin(pi2*70*t))*np.sin(np.pi*t/.14),p+.18+k*.2,.10+.03*k)
c=p+.86;t=T(.5);cr=sum(np.pad(bp(no(1400),500,6500)*np.exp(-np.arange(1400)/260),(int(d*SR),len(t)-1400-int(d*SR))) for d in(0,.018,.05,.07,.13));put(np.tanh(cr*2.2),c,.34);put(coup(120),c,.42);put(coup(70),c+.42,.20);souffle(.35,.10,c+.1)
porte(o-.10,.12)
for k,m in enumerate((72,76,79,84,88)):cel(m,.055,o+.08+k*.07)
theme(o+.35,e['allez']-.05,.53,.050,cordes=.055)
a=e['allez'];sa=L['j4']['start']
for k in range(9):q=sa+.12+k*.17;souffle(.24,.10,q,900,5200);papier(.16,.08,q+.03);pizz((60,64,67,72,76,79,84,88,91)[k],.10,q)
# --- la tournée : pas dans la neige et thème sautillant
t1=e['tour1'];theme(t1,e['reste']-.05,.265,.060,basse=.13)
for k in range(12):q=t1+.05+k*.25;(q<e['reste']-.1) and pas(q,.13)
papier(.25,.13,t1+.75);souffle(.3,.10,t1+.80);glisse(500,1250,.2,.05,e['tour2']+.55)
for k in range(4):souffle(.35,.08,e['tour2']+.45+k*.3,900,5000)
# --- la lettre qui reste : presque rien
r=e['reste'];put(lp(coup(),500),r+.02,.12);cel(76,.050,r+.35,2.4);cel(74,.045,r+1.35,2.4);cel(72,.045,r+2.6,2.4);nappe((45,57,60),5.2,.038,r+.9);cel(69,.04,r+4.1,2.4);papier(.3,.08,r+1.05)
# --- elle part, elle revient
q=e['part'];papier(.2,.08,q+.05);porte(q+.12,.10)
for k in range(3):pas(q+.48+k*.17,.12-.03*k)
glisse(330,620,.18,.08,q+1.18)
for k in range(3):pas(q+1.25+k*.13,.10+.02*k)
porte(q+1.42,.09)
# --- devant la porte
c0=e['porte']
for k in range(4):pas(c0+.02+k*.24,.14-.015*k)
papier(.25,.10,c0+1.35);nappe((41,53,57),3.0,.040,c0+.1)
for k in(0,1):x=T(.2);put(np.tanh((np.sin(pi2*(210)*x)*np.exp(-x*34)+bp(no(len(x)),700,2600)*np.exp(-x*70)*.8)*2),c0+2.04+k*.24,.34)
for k in range(2):pas(e['toque']+.2+k*.2,.10)
m=e['maman'];t=T(.30);put(bp(no(len(t)),300,2400)*np.sin(np.pi*t/.3)**2,m+.03,.16)
cel(72,.045,L['m0']['end']+.1,2.4);cel(76,.045,L['j8']['start']-.22,2.4);nappe((45,57,60,64),L['j8']['end']-L['m0']['end']+.5,.045,L['m0']['end'])
# --- l'étreinte : le thème s'ouvre enfin
C=e['calin'];put(lp(coup(),380),C+.36,.16);souffle(.4,.06,C+.1,300,1800)
nappe((36,48),4.7,.07,C+.3);theme(C+.34,e['fin1']+.1,.56,.070,cordes=.115)
f=e['freres'];souffle(.25,.06,f+.05);put(lp(coup(),420),f+.38,.18);pas(f+.05,.12)
# --- une dernière lettre tombe dans la boîte
z=e['fin1'];h=z+.85+.26;glisse(1500,620,.30,.05,h-.30);papier(.22,.14,h-.05);put(lp(coup(130),900),h,.20)
for k,mm in enumerate((72,76,79,84,88)):cel(mm,.070,h+.04+k*.08,2.2)
nappe((36,48,55,64),STOP-h+.2,.09,h+.05)
W=lp(bp(no(N),160,900),700)*(.5+.5*np.sin(tt*.8)**2)*.018
en=np.sqrt(np.maximum(lp(V**2,6),0));du=1-.42*np.clip(en/.10,0,1)
M[:N]*=np.interp(tt,[C-.2,C+.8,STOP-3.2,STOP-2.4],[1.15,2.1,2.1,1.5])
r_=np.clip(np.minimum((tt-18.75)/.06,(20.3-tt)/.1),0,1);V=V*(1+.45*r_);B[:N]*=1-.6*r_;M[:N]*=1-.5*r_
for u_,v_ in((33.05,34.95),(54.2,54.3)):
    q_=np.clip(np.minimum((tt-u_)/.08,(v_-tt)/.12),0,1);B[:N]*=1-.55*q_;M[:N]*=1-.45*q_
A=V*1.25+B[:N]*.95+W+(M[:N]+fftconvolve(M[:N],ir)[:N]*.35)*du*1.2;A=np.tanh(A*1.15)*.88
x,_=sf.read('xmix5.wav');x=x[:,0];i=int(DEB*SR);j=int(.03*SR);A[:i]=x[:i];w=np.linspace(0,1,j);A[i:i+j]=x[i:i+j]*(1-w)+A[i:i+j]*w
A=A[:int(STOP*SR)];k=int(.35*SR);A[-k:]*=np.linspace(1,0,k)**1.3;sf.write('fmix5.wav',np.stack([A,A],1),SR)
for a_,b_ in((0,15),(15,23),(23,33),(33,39),(39,47),(47,54),(54,62)):print(a_,b_,'rms %.3f crete %.2f'%(np.sqrt((A[a_*SR:b_*SR]**2).mean()),abs(A[a_*SR:b_*SR]).max()))
