# 05 — extrait test : Gaston = voix 5, Émile = voix 8, Jeanne = voix 0
import numpy as np,json,re,soundfile as sf
from st import say
from jeu import jeu
from audition import score
from vtest import asr
from scipy.signal import resample_poly
SR=24000;VX=dict(G=5,E=8,J=0)
V=lambda w,i,tx,sp,g,j={},n=7:('v',i,w,tx,sp,g,j,n)
SC=[('+',.62),V('G','g0',"Émile ! Ouvre cette porte !",1.06,1.25,dict(cri=.55)),('+',.42),('e','ouvre'),('+',.72),V('G','g1',"C'est toi qui m'as écrit ça ?!",1.04,1.15,dict(cri=.35)),('+',.30),('e','lit'),('+',.62),
V('E','e1',"Oui, c'est moi. Il y a vingt ans.",.96,1.05,dict(peur=.12)),('+',.28),('e','deux'),('+',.12),V('E','e2',"Mais je ne l'ai jamais postée !",1.03,1.1,dict(cri=.15)),('+',.45),V('G','g2',"Mais alors... qui l'a envoyée ?",.98,1.),('+',.25),('e','tourne'),('+',.75),('e','jeanne'),('+',.85),V('J','j0',"Oups !",1.0,1.1),('+',1.75),('e','fin')]
wd=lambda q:set(''.join(c if c.isalnum() else ' ' for c in q.lower().replace('20','vingt')).split())
t=0;L=[];E={};buf=[]
for s in SC:
    if s[0]=='+':t+=s[1]
    elif s[0]=='e':E[s[1]]=round(float(t),3)
    else:
        _,i,w,tx,sp,g,j,n=s;best=None;cl=re.sub('<.*?> ?','',tx)
        for k in range(n):
            a,sr=say(tx,VX[w],sp*(1+.018*(k-n//2)));m=score(a,sr);tr=asr(resample_poly(a,160,441).astype(np.float32),16000);ok=len(wd(cl)&wd(tr))/len(wd(cl));q=min(m[1],15)+26*ok
            if best is None or q>best[0]:best=(q,a,sr,tr,ok)
        a=jeu(best[1],best[2],**j);a=resample_poly(a,80,147);ix=np.where(abs(a)>.003)[0];a=a[max(0,ix[0]-300):ix[-1]+1500];a=a/np.sqrt((a[abs(a)>.02]**2).mean())*.14*g;print(i,round(len(a)/SR,2),'%.0f%%'%(best[4]*100),cl,'|',best[3],flush=True)
        L.append(dict(id=i,who=w,text=cl,start=round(t,3),end=round(t+len(a)/SR,3)));buf.append((t,a,w));t+=len(a)/SR
N=int(np.ceil(t*30/2)*2);W=np.zeros(int(N/30*SR)+SR);M={k:np.zeros_like(W) for k in VX}
for u,a,w in buf:j=int(u*SR);W[j:j+len(a)]+=a;M[w][j:j+len(a)]+=a
sf.write('x5.wav',W[:int(N/30*SR)],SR)
def env(m):
    e=[]
    for f in range(N):c=int(f/30*SR);w=m[max(0,c-500):c+700];e.append(round(float(min(1,np.sqrt((w**2).mean())/.17)),3))
    return e
json.dump(dict(N=N,ev=E,lines=L,EN={k:env(m) for k,m in M.items()}),open('tx5.json','w'),ensure_ascii=False);print(N/30,E)
