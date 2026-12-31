# 05 — voix de la suite (l'extrait de 15,4 s ouvre le film). Jeanne 0, Maman 3, Dame 4, Jeune 7
import numpy as np,json,re,soundfile as sf
from st import say
from jeu import jeu
from audition import score
from vtest import asr
from scipy.signal import resample_poly
SR=24000;VX=dict(J=0,M=3,D=4,K=7);DEB=15.4667
V=lambda w,i,tx,sp,g,j={},n=7:('v',i,w,tx,sp,g,j,n)
P=lambda d:('+',d);X=lambda n:('e',n)
SC=[X('dame'),P(.75),V('D','d0',"Il me demande pardon...",.92,.95,dict(peur=.35)),P(.65),X('jeune'),P(.65),V('K','k0',"Quoi ?! Elle m'aimait ?!",1.04,1.15,dict(cri=.3)),P(.55),X('ville'),P(2.7),
X('veille'),P(2.5),V('J','j1',"Oh... Il y a quelqu'un ?",1.0,1.),P(.35),X('planche'),P(1.45),X('ouvre2'),P(1.1),V('J','j2',"Les lettres qu'on écrit...",.95,.95,dict(souffle=.2)),P(.30),V('J','j3',"et qu'on n'ose pas envoyer.",.93,.9,dict(souffle=.25)),P(.55),
X('allez'),P(.30),V('J','j4',"Allez ! Ce soir, vous partez !",1.05,1.15),P(.45),X('tour1'),P(1.5),X('tour2'),P(1.7),
X('reste'),P(1.35),V('J','j5',"Pour maman...",.90,.85,dict(peur=.35,souffle=.25)),P(.50),V('J','j6',"C'est mon écriture.",.92,.85,dict(peur=.4,souffle=.2)),P(.55),V('J','j7',"Non. Pas celle-là.",.95,.95,dict(peur=.3)),P(.25),X('part'),P(2.0),
X('porte'),P(2.35),X('toque'),P(.95),X('maman'),P(.75),V('M','m0',"Jeanne ?",.95,1.),P(.85),V('J','j8',"J'ai... du courrier pour toi.",.90,.95,dict(peur=.6,souffle=.2),9),P(.55),X('calin'),P(2.5),X('freres'),P(1.9),X('fin1'),P(3.6),X('stop')]
wd=lambda q:set(''.join(c if c.isalnum() else ' ' for c in q.lower()).split())
t=DEB;L=[];E={};buf=[]
for s in SC:
    if s[0]=='+':t+=s[1]
    elif s[0]=='e':t=round(t*15)/15+1e-4;E[s[1]]=round(float(t),4)
    else:
        _,i,w,tx,sp,g,j,n=s;best=None;cl=tx
        for k in range(n):
            a,sr=say(tx,VX[w],sp*(1+.018*(k-n//2)));m=score(a,sr);tr=asr(resample_poly(a,160,441).astype(np.float32),16000);ok=len(wd(cl)&wd(tr))/len(wd(cl));q=min(m[1],14)+26*ok
            if best is None or q>best[0]:best=(q,a,sr,tr,ok)
        a=jeu(best[1],best[2],**j);a=resample_poly(a,80,147);ix=np.where(abs(a)>.003)[0];a=a[max(0,ix[0]-300):ix[-1]+1500];a=a/np.sqrt((a[abs(a)>.02]**2).mean())*.14*g;print(i,round(len(a)/SR,2),'%.0f%%'%(best[4]*100),cl,'|',best[3],flush=True)
        L.append(dict(id=i,who=w,text=cl,start=round(t,3),end=round(t+len(a)/SR,3)));buf.append((t,a,w));t+=len(a)/SR
A=json.load(open('tx5.json'));N=int(np.ceil(E['stop']*30/2)*2);W=np.zeros(int(N/30*SR)+SR);ax,_=sf.read('x5.wav');n0=int(DEB*SR);W[:n0]=ax[:n0];M={k:np.zeros_like(W) for k in VX}
for u,a,w in buf:j=int(u*SR);W[j:j+len(a)]+=a;M[w][j:j+len(a)]+=a
sf.write('f5.wav',W[:int(N/30*SR)],SR)
def env(m):
    e=[]
    for f in range(N):c=int(f/30*SR);w=m[max(0,c-500):c+700];e.append(round(float(min(1,np.sqrt((w**2).mean())/.17)),3))
    return e
EN={k:env(m) for k,m in M.items()}
json.dump(dict(N=N,ev={**{k:v for k,v in A['ev'].items() if k!='fin'},**E},lines=A['lines']+L,EN=EN),open('tf5.json','w'),ensure_ascii=False);print(N/30,E)
