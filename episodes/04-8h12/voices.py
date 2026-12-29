# 04 — 8 h 12 : voix et minutage. Albin = voix 9, Lina = voix 2
import numpy as np,json,re,soundfile as sf
from st import say
from jeu import jeu
from audition import score
from vtest import asr
from scipy.signal import resample_poly
SR=24000
A=lambda i,tx,sp,g,j={},n=6,d=None:('v',i,'Z',tx,sp,g,j,n,d);B=lambda i,tx,sp,g,j={},n=6,d=None:('v',i,'L',tx,sp,g,j,n,d)
SC=[('+',.72),A('a1',"<breath> Demain, à huit heures douze... ne prenez pas l'ascenseur !",1.0,1.15,dict(peur=.9,souffle=.35,cri=.4),8),('+',.45),
B('l0',"Euh... on se connaît ?",1.0,.9),('+',.35),A('a2',"Je vous en supplie !",.98,1.2,dict(peur=.8,cri=.5,souffle=.3)),('+',.95),
('e','matin'),('+',2.1),('e','face'),('+',.15),A('a3',"Bonjour ! Vous êtes nouvelle ?",1.0,1.),('+',.4),
B('l1',"Mais... vous pleuriez devant chez moi, hier soir.",.98,1.,dict(souffle=.15)),('+',.45),A('a4',"<laugh> Moi ? Je ne vous ai jamais vue !",1.0,1.),('+',.95),
('e','ding'),('+',.35),('e','ouvre'),('+',2.6),A('a5',"Vous montez ?",.95,1.),('+',.55),B('l2',"Non... Attendez ! Sortez de là !",1.08,1.2,dict(peur=.6,cri=.5,souffle=.2),8),('+',-.75),
('e','ferme'),('+',4.3),('e','cabine'),('+',5.9),('e','seule'),('+',1.0),B('l3',"<breath> Il n'y a pas de sous-sol, ici.",.92,.8,dict(peur=.9,chuchote=.3,souffle=.3),8),('+',1.3),
('e','remonte'),('+',2.3),('e','rouvre'),('+',3.3),('e','nuit'),('+',4.3),('e','porte'),('+',.72),
B('l4',"<breath> Demain, à huit heures douze... ne prenez pas l'ascenseur !",1.03,1.15,dict(peur=1.,souffle=.35,cri=.45),8),('+',.5),A('a6',"Euh... on se connaît ?",.98,.9),('+',1.0),('e','ding2'),('+',3.4),('e','fin')]
nz=lambda q:re.sub(r'\b8\s*h(eures?)?\s*12\b','huit heures douze',q.lower());wd=lambda q:set(''.join(c if c.isalnum() else ' ' for c in nz(q)).split())
def prise(i,w,tx,sp,g,j,n):
    best=None;cl=re.sub('<.*?> ?','',tx)
    for k in range(n):
        a,sr=say(tx,9 if w=='Z' else 2,sp*(1+.018*(k-n//2)));m=score(a,sr)
        if m[0]==0:continue
        tr=asr(resample_poly(a,160,441).astype(np.float32),16000);ok=len(wd(cl)&wd(tr))/len(wd(cl));q=min(m[1],14)+26*ok
        if best is None or q>best[0]:best=(q,a,sr,tr,m,ok)
    a=jeu(best[1],best[2],**j);a=resample_poly(a,80,147);ix=np.where(abs(a)>.003)[0];a=a[max(0,ix[0]-300):ix[-1]+1500];a=a/np.sqrt((a[abs(a)>.02]**2).mean())*.14*g;print(i,round(len(a)/SR,2),'compris %.0f%%'%(best[5]*100),'|',cl,'|',best[3],flush=True);return cl,a
t=0;L=[];E={};buf=[]
for s in SC:
    if s[0]=='+':t+=s[1]
    elif s[0]=='e':E[s[1]]=round(float(t),3)
    else:
        _,i,w,tx,sp,g,j,n,d=s;cl,a=prise(i,w,tx,sp,g,j,n);L.append(dict(id=i,who=w,text=cl,start=round(t,3),end=round(t+len(a)/SR,3)));buf.append((t,a,w));t+=len(a)/SR
N=int(np.ceil(t*30/2)*2);W=np.zeros(int(N/30*SR)+SR);M={k:np.zeros_like(W) for k in 'ZL'}
for u,a,w in buf:j=int(u*SR);W[j:j+len(a)]+=a;M[w][j:j+len(a)]+=a
sf.write('v8.wav',W[:int(N/30*SR)],SR)
def env(m):
    e=[]
    for f in range(N):
        c=int(f/30*SR);w=m[max(0,c-500):c+700];r=np.sqrt((w**2).mean())/.17;s=abs(np.fft.rfft(w*np.hanning(len(w))));q=np.fft.rfftfreq(len(w),1/SR);e.append([round(float(min(1,r)),3),round(float(np.clip(((s*q).sum()/(s.sum()+1e-6)-900)/1600,0,1)),3)])
    return e
json.dump(dict(N=N,ev=E,lines=L,EN={k:env(m) for k,m in M.items()}),open('tl8.json','w'),ensure_ascii=False);print(N/30,E)
