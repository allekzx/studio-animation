import numpy as np,json,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
rg=np.random.default_rng(2);SR=48000;TL=json.load(open('tl.json'));N=int(TL['dur']*SR);e=TL['ev'];L={l['id']:l for l in TL['lines']}
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
sfx=np.zeros((N+SR*4,2));mus=np.zeros((N+SR*4,2))
def put(b,x,t,g=1,p=0):
    i=int(t*SR);
    if i<0 or i>=N:return
    x=x[:len(b)-i];b[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2)*1.414;b[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)*1.414
def pop(s=1):
    t=T(.16);f=(260+900*np.exp(-t*3)*np.minimum(1,t/.03))/s;x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*26)*np.minimum(1,t/.002);n=bp(rg.standard_normal(len(t)),700/s,4000)*np.exp(-t*60)*.5;return x+n
def flap(n=6):
    x=np.zeros(int(.07*n*SR)+SR//5)
    for i in range(n):t=T(.07);y=bp(rg.standard_normal(len(t)),250,1800)*np.sin(np.pi*t/.07)**2;j=int(i*.07*SR);x[j:j+len(y)]+=y*(1-i/n*.6)
    return x
def honk(d=.3,f0=430,s=1.):
    t=T(d);f=f0*(1+.28*np.minimum(1,t/(.25*d))-.34*np.maximum(0,(t-.45*d)/d))*(1+.018*np.sin(2*np.pi*31*t));ph=np.cumsum(f)/SR;src=2*(ph%1)-1;src=src+.5*np.sign(np.sin(2*np.pi*ph));src+=.25*rg.standard_normal(len(t))
    y=bp(src,850*s,1500*s)*1.5+bp(src,2100*s,3100*s)*.8+bp(src,300*s,700*s)*.45;return np.tanh(1.4*y)*np.minimum(1,t/.018)*np.minimum(1,(d-t)/.07)
def thud():t=T(1.1);return np.sin(2*np.pi*np.cumsum(38+75*np.exp(-t*16))/SR)*np.exp(-t*4.2)+lp(rg.standard_normal(len(t)),260)*np.exp(-t*7)*1.6
def creak():
    t=T(.75);f=70+75*np.sin(t*4)+30*np.sin(t*11);ph=np.cumsum(f)/SR;pul=np.diff(np.floor(ph),prepend=0);r=np.exp(-T(.03)*180)*np.sin(2*np.pi*950*T(.03))+np.exp(-T(.03)*150)*.6*np.sin(2*np.pi*1720*T(.03));return fftconvolve(pul,r)[:len(t)]*np.sin(np.pi*t/.75)**.5
def ring():
    x=np.zeros(int(1.3*SR))
    for i,(f,a) in enumerate(((1047,0),(1319,.12),(1568,.24),(2093,.36),(1047,.62),(1319,.74),(1568,.86),(2093,.98))):t=T(.3);y=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*30))*np.exp(-t*13);j=int(a*SR);x[j:j+len(y)]+=y
    return x
def whoosh(d=.35):t=T(d);return bp(rg.standard_normal(len(t)),400,2600)*np.sin(np.pi*t/d)**2
X=lambda i:{'M':-.18,'L':.18}[i]
put(sfx,pop(),e['pop1'],.6,-.15);put(sfx,flap(9),e['pop1']+.1,.5,-.15);put(sfx,honk(.42),e['pop1']+.74,.3,-.15)
for k,n in enumerate(('p1','p2','p2b','p3','p4','p5')):put(sfx,pop(1+.12*(k%3)),e[n],.6,-.3+.05*k);put(sfx,flap(4),e[n]+.06,.3,-.3);put(sfx,honk(.24,395+37*(k*3%5)),e[n]+.24,.2,-.35+.06*k)
put(sfx,honk(.3,400),L['l4']['end']+.72,.3,-.1);put(sfx,ring(),e['ring'],.2,.25);put(sfx,ring(),e['ring']+1.45,.2,.25)
put(sfx,pop(2.2),e['giant'],.8);put(sfx,thud(),e['giant'],.95);put(sfx,flap(10),e['giant']+.1,.6);put(sfx,honk(1.0,150,.62),e['giant']+1.1,.62)
put(sfx,whoosh(.6),e['turn']+.1,.16,.2);put(sfx,creak(),e['open']-.05,.22,.25)
for k in range(5):put(sfx,honk(.2,380+rg.uniform(0,120)),e['open']+1.6+k*.33+rg.uniform(-.05,.05),.1,rg.uniform(-.5,.7))
put(sfx,pop(),e['last'],.65,.15);put(sfx,flap(8),e['last']+.1,.5,.15);put(sfx,honk(.38,440),e['last']+.8,.32,.15)
for t in (.45,1.6,8.9,11.9,16.2,37.3,57.2):put(sfx,honk(.16,rg.uniform(380,470)),t,.055,rg.uniform(-.7,-.2))
# musique : pizzicati + tuba + balais, silences comiques
def pluck(m,d=.5,b=.5):
    f=440*2**((m-69)/12);p=int(SR/f);n=int(d*SR);x=np.zeros(n);buf=lp(rg.uniform(-1,1,p),2600+f*3);buf-=buf.mean()
    y=np.zeros(n+p);y[:p]=buf
    from scipy.signal import lfilter
    ex=np.zeros(n);ex[:p]=buf[:n];a=np.zeros(p+2);a[0]=1;a[p]=-.4965;a[p+1]=-.4965;x=lfilter([1],a,ex);return x*np.minimum(1,(d-T(d)[:n])/.05)/(abs(x).max()+1e-6)
def tuba(m,d=.3):t=T(d);f=440*2**((m-69)/12);ph=2*np.pi*f*t;x=np.sin(ph)+.5*np.sin(2*ph)+.28*np.sin(3*ph)+.12*np.sin(4*ph);return np.tanh(x*1.2)*np.minimum(1,t/.02)*np.exp(-t*4.5)*np.minimum(1,(d-t)/.04)
def brush(d=.09):t=T(d);return bp(rg.standard_normal(len(t)),3500,9500)*np.exp(-t*45)
B=60/112;prog=[(48,(60,63,67)),(43,(59,62,67)),(48,(60,63,67)),(41,(60,65,68)),(48,(60,63,67)),(44,(60,63,68)),(43,(59,62,65)),(48,(60,63,67))]
mel=[(0,72),(.5,75),(1,74),(1.5,72),(2.5,71),(3,72),(4,67),(5.5,68),(6,67),(7,63),(8,72),(8.5,75),(9,79),(10,77),(10.5,75),(11,74),(12,75),(12.5,74),(13,72),(13.5,71),(14,72)]
def seg(t0,t1,m=True,full=True,off=0):
    k=0
    while t0+k*B/2<t1-.02:
        t=t0+k*B/2;b=(k/2+off)%16;root,ch=prog[int(b//2)%8]
        if k%2==0:
            if (b%2)<1:put(mus,tuba(root-12 if root>45 else root),t,.17,-.1)
            else:
                for q in ch:put(mus,pluck(q,.28),t,.05,.25)
            if full:put(mus,brush(),t+(0 if b%2>=1 else 0),.05 if b%2>=1 else .022,.1)
        k+=1
    if m:
        for r in range(8):
            for b,n in mel:
                t=t0+(b+r*16-off)*B
                if t0-.01<=t<t1-.05:put(mus,pluck(n,.45),t,.11,.12);put(mus,pluck(n+12,.3),t,.028,-.3)
seg(0,L['l1']['start']-.1,False,False);seg(e['pop1']+1.9,L['m4']['start']-.05);
for k,n in enumerate((72,71,70,69)):put(mus,pluck(n-12,.9),L['m4']['end']+.12+k*.16,.09)
seg(L['l4']['end']+1.05,e['ring']-.1,False);seg(L['l5']['end']+.15,e['p3'],True,off=8)
def tremolo(t0,t1,ns,g):
    t=t0
    while t<t1:
        for n in ns:put(mus,pluck(n,.16),t,g*(.4+.6*(t-t0)/(t1-t0)),rg.uniform(-.4,.4))
        t+=.075
tremolo(e['ring']+.35,L['m5']['start']-.1,(60,63,66),.04)
seg(L['m6']['start'],L['l9']['start']-.15,False,False)
for i,n in enumerate((60,64,67,72,76)):put(mus,pluck(n,1.1),e['hope']+.55+i*.16,.1)
for i,n in enumerate((55,54,53,48)):put(mus,tuba(n-12,.55),L['m6b']['end']+.2+i*.3,.2)
seg(e['turn'],e['open']-.3,False,False);tremolo(e['open']+.45,e['rev']-.1,(48,54,57,63),.045);put(mus,tuba(36,1.),e['open']+.42,.28)
seg(e['rev']+.3,L['m7']['start']-.1,False,False);
for i,n in enumerate((67,72)):put(mus,pluck(n,.5),L['m8']['end']+.08+i*.13,.1)
seg(e['last']+.95,TL['dur']-.02,False,True)
# mix
def room(x,w=.1,d=.35):
    t=T(d);o=x.copy()
    for c in(0,1):ir=lp(rg.standard_normal(len(t))*np.exp(-t*15),5200);ir/=np.sqrt((ir**2).sum());o[:,c]+=w*fftconvolve(x[:,c],ir)[:len(x)]
    return o
v,sr=sf.read('voice.wav');v=resample_poly(v,2,1);vv=np.zeros_like(sfx)
for l in TL['lines']:
    a,b=int(l['start']*SR)-400,int(l['end']*SR)+400;a=max(a,0);s=v[a:b].copy();s*=np.minimum(1,np.minimum(np.arange(len(s)),np.arange(len(s))[::-1])/300);s=sosfilt(butter(2,85,'high',fs=SR,output='sos'),s);s=s+.35*bp(s,2300,5200);p=X(l['who']);vv[a:a+len(s),0]+=s*(1-p*.6);vv[a:a+len(s),1]+=s*(1+p*.6)
env=lp(abs(vv).mean(1),6);duck=1-.5*np.clip(env/.04,0,1)
mix=room(vv,.09)*2.1+room(sfx,.12)*(1-.25*np.clip(env/.04,0,1))[:,None]+room(mus,.14)*duck[:,None]*2.3
mix=mix[:N];mix=np.tanh(mix*1.05);mix[-int(.03*SR):]*=np.linspace(1,0,int(.03*SR))[:,None];sf.write('mix.wav',mix,SR);print(abs(mix).max(),len(mix)/SR)
for n,b in(('voix',vv*2.1),('sfx',sfx),('mus',mus)):print(n,round(20*np.log10(np.sqrt((b[abs(b)>1e-3]**2).mean())),1))
